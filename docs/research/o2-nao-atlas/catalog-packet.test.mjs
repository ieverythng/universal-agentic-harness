import assert from "node:assert/strict";
import { readFileSync, mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import { runInNewContext } from "node:vm";
import { test, after } from "node:test";

const root = process.env.ATLAS_ROOT ?? dirname(fileURLToPath(import.meta.url));
const context = {};
runInNewContext(readFileSync(join(root, "catalog-packet.js"), "utf8"), context);
const temporary = mkdtempSync(join(tmpdir(), "uah-catalog-"));
after(() => rmSync(temporary, { recursive: true, force: true }));
const packet = () => {
  const frame = { frame_id: "fixture-frame", registry_version: "sha256:" + "a".repeat(64) };
  const object = id => ({ ...frame, object_id: id, ab_level: 0, runtime_callable: false,
    expected_effects: [], observable_success: [], parent_object_ids: [], decomposes_to: [] });
  const parent = object("parent"), child = object("child"), unrelated = object("unrelated");
  parent.decomposes_to.push({ relation: "decomposes_to", object_id: "child", status: "declared" });
  child.parent_object_ids.push("parent");
  return { schema: "uah.o2.catalog/v1", ...frame, objects: { parent, child, unrelated } };
};
test("shipped standalone archive contains the current catalog intake", () => {
  const page = readFileSync(join(root, "fpv-archive-preview", "index.html"), "utf8");
  const validator = readFileSync(join(root, "catalog-packet.js"), "utf8");
  assert.ok(page.includes(`<script>${validator}</script>`));
});
const cases = [
  ["normal reversible relationship", p => p, true],
  ["legitimate unresolved edge", p => { p.objects.parent.decomposes_to.push({ relation: "decomposes_to", object_id: "absent", status: "unresolved" }); return p; }, true],
  ["forged missing inverse", p => { p.objects.child.parent_object_ids = []; return p; }, false],
  ["forged spurious inverse", p => { p.objects.child.parent_object_ids.push("unrelated"); return p; }, false],
];
for (const [name, mutate, valid] of cases) {
  test("shared browser-script validator: " + name, () => {
    const input = mutate(packet());
    if (valid) assert.equal(context.validateCatalog(input), input);
    else assert.throws(() => context.validateCatalog(input), /catalog/i);
  });
  test("public Node inspector: " + name, () => {
    const file = join(temporary, name.replaceAll(" ", "-") + ".json");
    writeFileSync(file, JSON.stringify(mutate(packet())));
    const result = spawnSync(process.execPath, [join(root, "inspect.mjs"), "--catalog", file, "--object", "child"], { encoding: "utf8" });
    assert.equal(result.status, valid ? 0 : 1, result.stderr);
  });
}
