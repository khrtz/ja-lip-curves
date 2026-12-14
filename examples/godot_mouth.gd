extends RefCounted

## Import generated JSON as a linear Animation. The importer looks up each
## curve channel in `mapping`, then binds it to a MeshInstance3D blend shape.
static func make_animation(json_text: String, mesh_path: NodePath, mapping: Dictionary) -> Animation:
	var parsed: Variant = JSON.parse_string(json_text)
	if not parsed is Dictionary or parsed.get("version") != 1:
		push_error("Expected ja-lip-curves version 1 JSON")
		return null
	var animation := Animation.new()
	animation.length = float(parsed["duration"])
	for channel: String in parsed["channels"]:
		if not mapping.has(channel):
			continue
		var track := animation.add_track(Animation.TYPE_BLEND_SHAPE)
		animation.track_set_path(track, NodePath("%s:%s" % [str(mesh_path), str(mapping[channel])]))
		animation.track_set_interpolation_type(track, Animation.INTERPOLATION_LINEAR)
		for frame: Dictionary in parsed["frames"]:
			animation.blend_shape_track_insert_key(track, float(frame["time"]), float(frame["weights"][channel]))
	return animation
