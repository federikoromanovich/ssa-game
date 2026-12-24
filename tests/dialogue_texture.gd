# Check the imported portraits against the PNG sources in the project directory.
extends SceneTree

const SIZE := Vector2i(1145, 1374)

func _initialize() -> void:
	var failures := 0
	for pose in ["natural", "mid", "speech"]:
		if not matches_source("res://ui/dialogue/sus_%s.png" % pose):
			printerr("Unexpected portrait import for ", pose)
			failures += 1
	print("Dialogue textures: ", failures, " failures")
	quit(failures)

func matches_source(path: String) -> bool:
	var original := Image.new()
	if original.load_png_from_buffer(FileAccess.get_file_as_bytes(path)) != OK:
		return false
	var texture := load(path) as Texture2D
	if not texture or texture.get_size() != Vector2(SIZE) or original.get_size() != SIZE:
		return false
	var imported := texture.get_image()
	if not imported or not imported.has_mipmaps():
		return false
	imported.clear_mipmaps()
	original.convert(Image.FORMAT_RGBA8)
	imported.convert(Image.FORMAT_RGBA8)
	var a := original.get_data()
	var b := imported.get_data()
	if a.size() != b.size():
		return false
	for i in range(0, a.size(), 4):
		var alpha := a[i + 3]
		if alpha != b[i + 3]:
			return false
		# Godot's Fix Alpha Border fills RGB in the nearly transparent fringe.
		if alpha >= 20 and (a[i] != b[i] or a[i + 1] != b[i + 1] or a[i + 2] != b[i + 2]):
			return false
	return true
