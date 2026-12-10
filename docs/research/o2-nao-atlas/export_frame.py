"""Export a human-readable frame and, optionally, its owner's O1 review document."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from ab_harness.lifecycle import LifecycleLedger
from ab_harness.observatory import render_observatory
from ab_harness.observatory_frame import describe_registry_frame
from ab_harness.registry import RegistrySnapshot


def export_frame(registry, frame_id, ledger, output):
    if not frame_id.strip():
        raise ValueError("Supply an environment-owner frame ID.")
    if output.exists():
        raise FileExistsError(f"Choose an unused output directory: {output}")
    # Read immutable copies. Opening a ledger through its normal owner can create
    # a sibling lock file; the export must never write alongside the source.
    with TemporaryDirectory() as temporary:
        source = Path(temporary) / "registry.json"
        source.write_bytes(registry.read_bytes())
        data = json.loads(source.read_bytes())
        if not isinstance(data, dict) or not isinstance(data.get("objects"), list):
            raise ValueError("Expected an objects array.")
        for item in data["objects"]:
            if (not isinstance(item, dict) or not isinstance(item.get("object_id"), str) or not item["object_id"].strip()
                    or type(item.get("ab_level")) is not int):
                raise ValueError("A declaration needs a nonempty object_id and an explicit integer ab_level.")
            for field in ("decomposes_to", "expected_effects", "observable_success"):
                values = item.get(field, [])
                if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                    raise ValueError(f"{field} must contain a list of strings.")
        snapshot = RegistrySnapshot.from_json_file(source)
        packet = {
            "schema": "uah.o2.catalog/v1",
            "frame_id": frame_id,
            "registry_version": snapshot.version,
            "objects": describe_registry_frame(snapshot, frame_id=frame_id),
        }
        report = None
        if ledger is not None:
            archive = Path(temporary) / "events.jsonl"
            archive.write_bytes(ledger.read_bytes())
            report = render_observatory(LifecycleLedger(archive))
    payload = json.dumps(packet, ensure_ascii=True, allow_nan=False)
    shell = Path(__file__).with_name("frames.html").read_text()
    html = shell.replace('id="frame-packet">null</script>',
                         'id="frame-packet">' + payload.replace("<", "\\u003c") + "</script>")
    if html == shell:
        raise ValueError("Frame template has no empty packet slot.")
    # Keep exported catalog pages self-contained when opened from disk.
    validator = Path(__file__).with_name("catalog-packet.js").read_text(encoding="utf-8")
    html = html.replace('<script src="catalog-packet.js"></script>', f'<script>{validator}</script>')
    html = html.replace('<nav id="study-links">', '<nav id="study-links" hidden>')
    if report is not None:
        html = html.replace('id="o1-report" hidden', 'id="o1-report"')
    output.mkdir()
    (output / "index.html").write_text(html, encoding="utf-8")
    (output / "frame.json").write_text(payload + "\n", encoding="utf-8")
    if report is not None:
        (output / "trace-report.html").write_text(report.html, encoding="utf-8")
        trace_packet = {
            "schema_version": report.projection.schema_version,
            "data_label": report.projection.data_label,
            "environment_runs": [asdict(run) for run in report.projection.environment_runs],
            "environment_contexts": [],
        }
        template = Path(__file__).with_name("traces.html").read_text()
        prefix, marker, rest = template.partition('<script id="trace-fixture" type="application/json">')
        _, close, suffix = rest.partition("</script>")
        if not marker or not close:
            raise ValueError("Missing trace data slot.")
        embedded = json.dumps(trace_packet, ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")
        (output / "traces.html").write_text(prefix + marker + embedded + close + suffix, encoding="utf-8")
        (output / "trace-view.js").write_bytes(Path(__file__).with_name("trace-view.js").read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", type=Path)
    parser.add_argument("--frame-id", required=True)
    parser.add_argument("--ledger", type=Path, help="optional owner-supplied completed UAH JSONL snapshot for separate inspection")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    export_frame(args.registry, args.frame_id, args.ledger, args.out)
