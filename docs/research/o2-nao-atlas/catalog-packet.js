// Shared by the offline catalog viewer and the Node terminal inspector.
function validateCatalog(packet) {
  if (packet?.schema !== "uah.o2.catalog/v1" || typeof packet.frame_id !== "string" ||
      !packet.frame_id.trim() || !/^sha256:[0-9a-f]{64}$/.test(packet.registry_version) ||
      !packet.objects || typeof packet.objects !== "object" || Array.isArray(packet.objects)) {
    throw new Error("Expected an exported O2 catalog.");
  }
  const known = id => typeof id === "string" && Object.hasOwn(packet.objects, id);
  const strings = field => Array.isArray(field) && field.every(s => typeof s === "string");
  for (const [id, object] of Object.entries(packet.objects)) {
    if (!id || object?.object_id !== id || object.frame_id !== packet.frame_id ||
        object.registry_version !== packet.registry_version || !Number.isInteger(object.ab_level) ||
        typeof object.runtime_callable !== "boolean" ||
        ![object.expected_effects, object.observable_success, object.parent_object_ids].every(strings) ||
        !object.parent_object_ids.every(known) || !Array.isArray(object.decomposes_to) ||
        !object.decomposes_to.every(edge => edge?.relation === "decomposes_to" &&
          typeof edge.object_id === "string" && edge.status === (known(edge.object_id) ? "declared" : "unresolved"))) {
      throw new Error("Invalid catalog object or reference.");
    }
  }
  const incoming = new Map(Object.keys(packet.objects).map(id => [id, new Set()]));
  for (const [parent, object] of Object.entries(packet.objects)) {
    for (const edge of object.decomposes_to) {
      if (known(edge.object_id)) incoming.get(edge.object_id).add(parent);
    }
  }
  for (const [id, object] of Object.entries(packet.objects)) {
    const expected = incoming.get(id);
    if (object.parent_object_ids.length !== expected.size ||
        [...expected].some(parent => !object.parent_object_ids.includes(parent))) {
      throw new Error("Inconsistent catalog parent references.");
    }
  }
  return packet;
}

if (typeof module !== "undefined") module.exports = validateCatalog;
