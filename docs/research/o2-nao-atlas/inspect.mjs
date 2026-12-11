// Read-only terminal view over the same published study and catalog exports as the Atlas.
import validateCatalog from "./catalog-packet.js";
import { readFile } from "node:fs/promises";
import { parseArgs } from "node:util";
import { createHash } from "node:crypto";

const usage = "node inspect.mjs [--object ID] [--revision FRAME_REVISION | --catalog frame.json]";
const readAsset = name => readFile(new URL(name, import.meta.url), "utf8");
const owns = (objects, id) => Object.hasOwn(objects, id);

async function exportedFrame(path) {
  const packet = validateCatalog(JSON.parse(await readFile(path, "utf8")));
  return {
    context: { frame_id: packet.frame_id, registry_version: packet.registry_version },
    entries: Object.values(packet.objects).map(object => ({ object_id: object.object_id, ab_level: object.ab_level })),
    inspect: id => owns(packet.objects, id) ? { object: packet.objects[id] } : undefined,
  };
}

async function atlasFrame(revisionId) {
  const [html, encodingJson] = await Promise.all([
    readAsset("./index.html"), readAsset("./revision-encodings.json"),
  ]);
  const match = /<script id="study" type="application\/json">([\s\S]*?)<\/script>/.exec(html);
  if (!match) throw new Error("Missing Atlas study packet");
  const historyPacket = /<script id="frame-history" type="application\/json">([\s\S]*?)<\/script>/.exec(html);
  if (!historyPacket) throw new Error("Missing frame history");
  const history = JSON.parse(historyPacket[1]);
  const encodings = JSON.parse(encodingJson);
  const digest = createHash("sha256").update(match[1]).digest("hex");
  const historyDigest = createHash("sha256").update(historyPacket[1]).digest("hex");
  if (history.study_sha256 !== digest || encodings.study_sha256 !== digest || encodings.history_sha256 !== historyDigest) {
    throw new Error("Mismatched study inputs");
  }
  const study = JSON.parse(match[1]);
  const revision = encodings.revisions.find(r => r.id === (revisionId ?? history.revisions.at(-1).id));
  if (!revision) throw new Error("Choose a revision from " + encodings.revisions.map(r => r.id).join(", "));
  const placement = revision.new_text_ids.length > 0;
  const index = placement ? history.revisions.length - 1 : history.revisions.findIndex(r => r.id === revision.id);
  if (index < 0 || (!placement && history.revisions[index].registry_sha256 !== revision.registry_sha256)) {
    throw new Error("Missing verified level history for this revision");
  }
  const changes = history.revisions.slice(0, index + 1).flatMap(r =>
    r.changes.map(change => ({ revision: r.id, ...change })));
  const levels = new Map(Object.values(study.catalog).map(o => [o.object_id, o.ab_level]));
  for (const change of changes) levels.set(change.object_id, change.to_level);
  const proposals = placement ? encodings.placement_proposals : [];
  for (const proposal of proposals) levels.set(proposal.id, 0);
  return {
    context: { frame_revision: revision.id, registry_sha256: revision.registry_sha256,
      encoder_checkpoint: encodings.model.revision, measured_original_count: revision.measured_original_texts },
    entries: Array.from(levels, ([object_id, ab_level]) => ({ object_id, ab_level })),
    inspect(id) {
      if (!levels.has(id)) return undefined;
      const proposal = proposals.find(item => item.id === id);
      if (proposal) return { ab_level: 0, placement_proposal: proposal, graph_residual: null };
      return { ab_level: levels.get(id), pinned_declaration: study.catalog[id],
        level_changes: changes.filter(change => change.object_id === id),
        pinned_measurement: study.nodes.find(point => point.id === id) ?? null };
    },
  };
}

async function main() {
  const { values } = parseArgs({ options: { catalog: { type: "string" }, object: { type: "string" },
    revision: { type: "string" }, help: { type: "boolean" } } });
  if (values.help) return console.log(usage);
  if (values.catalog !== undefined && values.revision !== undefined) throw new Error(usage);
  const frame = values.catalog === undefined ? await atlasFrame(values.revision) : await exportedFrame(values.catalog);
  const result = values.object === undefined
    ? { objects: frame.entries.sort((a, b) => a.ab_level - b.ab_level || a.object_id.localeCompare(b.object_id)) }
    : frame.inspect(values.object);
  if (!result) throw new Error("Unknown object in the selected frame");
  console.log(JSON.stringify({ ...frame.context, ...result }, null, 2));
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
