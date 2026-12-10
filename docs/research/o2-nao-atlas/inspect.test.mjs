import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import test from "node:test";

const cli = fileURLToPath(new URL("./inspect.mjs", import.meta.url));
const run = (...args) => spawnSync(process.execPath, [cli, ...args], { encoding: "utf8" });
const read = (...args) => {
  const result = run(...args);
  assert.equal(result.status, 0, result.stderr);
  return JSON.parse(result.stdout);
};

test("the selected frame changes the delivery level and retains the original measurement", () => {
  const base = read("--revision", "ab_nao_frame_v1.0", "--object", "bring_object");
  const latest = read("--object", "bring_object");
  assert.equal(base.ab_level, 1);
  assert.equal(latest.ab_level, 2);
  assert.deepEqual(latest.pinned_measurement, base.pinned_measurement);
  assert.equal(latest.level_changes[0].revision, "ab_nao_frame_v1.1");
  assert.equal(run("--revision", "missing").status, 1);
});

test("the three additional placement records have measured text and no paired graph residual", () => {
  const revision = "ab_nao_frame_v1.2+placement-proposal";
  const list = read("--revision", revision).objects;
  assert.equal(list.length, 50);
  assert.deepEqual(list.map(o => o.ab_level), list.map(o => o.ab_level).sort((a, b) => a - b));
  const record = read("--revision", revision, "--object", "verify_object_held");
  assert.equal(record.ab_level, 0);
  assert.equal(record.graph_residual, null);
  assert.equal(record.placement_proposal.aligned.length, 3);
  assert.equal(run("--object", "verify_object_held").status, 1);
});

test("a portable export keeps its owner identities and rejects a NAO revision", () => {
  const file = fileURLToPath(new URL("./fpv-archive-preview/frame.json", import.meta.url));
  const frame = read("--catalog", file);
  const object = read("--catalog", file, "--object", frame.objects[0].object_id);
  assert.equal(object.object.frame_id, frame.frame_id);
  assert.equal(object.object.registry_version, frame.registry_version);
  assert.equal(run("--catalog", file, "--revision", "ab_nao_frame_v1.0").status, 1);
  assert.equal(run("--catalog", file, "--object", "__proto__").status, 1);
});
