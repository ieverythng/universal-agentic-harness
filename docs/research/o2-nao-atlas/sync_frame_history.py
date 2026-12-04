"""Keep the offline Atlas history in sync with the owner-reviewed revision record."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGISTRY_PATH = "src/skill_common/skill_common/defaults/ab_registry.json"
BASE_SHA = "d281dca5f52c15859622edcffc94e807a489491a1227f46236eaba3ce7430460"
STUDY_SHA = "30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d"


def script_pattern(name):
    return re.compile(r'<script id="' + name + r'" type="application/json">(.*?)</script>', re.S)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_patches(registry, revisions):
    """Reconstruct each preview and check the level-only correction plus its explanatory metadata."""
    raw = registry.read_bytes()
    if digest(raw) != BASE_SHA:
        raise ValueError("expected the pinned Workbench owner registry")
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        target = work / REGISTRY_PATH
        target.parent.mkdir(parents=True)
        target.write_bytes(raw)
        for revision in revisions[1:]:
            expected = json.loads(target.read_bytes())
            objects = {obj["object_id"]: obj for obj in expected["objects"]}
            for change in revision["changes"]:
                patch = HERE / change["patch"]
                previous = json.loads(target.read_bytes())
                subprocess.run(["patch", "--batch", "--forward", "--fuzz=0", "-i", str(patch), str(target)],
                               cwd=work, check=True, stdout=subprocess.PIPE)
                current = json.loads(target.read_bytes())
                current_objects = {obj["object_id"]: obj for obj in current["objects"]}
                key = change["object_id"]
                old = objects[key]
                new = current_objects[key]
                if old["ab_level"] != change["from_level"] or new["ab_level"] != change["to_level"]:
                    raise ValueError(f"owner level mismatch for {key}")
                old["ab_level"] = new["ab_level"]
                meta = new["metadata"]["decomposition"]
                for field in ("policy", "notes"):
                    old["metadata"]["decomposition"][field] = meta[field]
                if current != expected or current == previous:
                    raise ValueError(f"{key}: unexpected change outside level and decomposition metadata")
            if digest(target.read_bytes()) != revision["registry_sha256"]:
                raise ValueError(f"registry digest mismatch at {revision['id']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", action="store_true", help="check the offline HTML against frame-history.json")
    modes.add_argument("--write", action="store_true", help="synchronize the embedded record")
    parser.add_argument("--owner-registry", type=Path, help="also replay the patches against the original owner JSON")
    args = parser.parse_args()
    index = HERE / "index.html"
    html = index.read_text(encoding="utf-8")
    history = json.loads((HERE / "frame-history.json").read_text(encoding="utf-8"))
    study = script_pattern("study").findall(html)
    if len(study) != 1 or digest(study[0].encode()) != STUDY_SHA or history["study_sha256"] != STUDY_SHA:
        raise ValueError("frozen study digest mismatch")
    levels = {key: item["ab_level"] for key, item in json.loads(study[0])["catalog"].items()}
    revisions = history["revisions"]
    if not revisions or revisions[0]["registry_sha256"] != BASE_SHA:
        raise ValueError("expected the pinned registry at the root of the history")
    parent = None
    ids = set()
    for i, revision in enumerate(revisions):
        key = revision["id"]
        changes = revision["changes"]
        if (not isinstance(key, str) or not key or key in ids or revision["parent"] != parent
                or revision["status"] != ("preview" if i else "pinned")
                or not re.fullmatch("[a-f0-9]{64}", revision["registry_sha256"])
                or not isinstance(changes, list) or bool(changes) != bool(i)):
            raise ValueError(f"invalid frame revision {key}")
        seen = set()
        for change in changes:
            obj = change["object_id"]
            before, after = change["from_level"], change["to_level"]
            if (obj in seen or obj not in levels or type(before) is not int or type(after) is not int
                    or before != levels[obj] or before == after or not 0 <= after <= 3
                    or not isinstance(change["reason"], str) or not change["reason"].strip()
                    or not re.fullmatch(r"[A-Za-z0-9_-]+\.patch", change["patch"])
                    or not (HERE / change["patch"]).is_file()):
                raise ValueError(f"invalid change at {key}: {obj}")
            seen.add(obj)
            levels[obj] = after
        ids.add(key)
        parent = key
    if args.owner_registry:
        verify_patches(args.owner_registry, revisions)
    payload = json.dumps(history, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    pattern = script_pattern("frame-history")
    if len(pattern.findall(html)) != 1:
        raise ValueError("expected one frame-history script in the viewer")
    synced = pattern.sub(lambda _: '<script id="frame-history" type="application/json">' + payload + "</script>", html)
    if synced != html:
        if args.check:
            raise ValueError("embedded frame history differs; run --write")
        index.write_text(synced, encoding="utf-8")


if __name__ == "__main__":
    main()
