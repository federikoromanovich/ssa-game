extends SceneTree
## Capture the actual hall in Godot with the gameplay environment.
var views := [
	["court", Vector3(-2.72,1.655,4.24), Vector3(.02,1.36,-2.62), 62.0],
	["windows", Vector3(2.94,1.76,3.54), Vector3(-.72,1.97,-1.27), 66.0],
	["north", Vector3(1.65,1.51,-.89), Vector3(-.34,2.1,-4.88), 68.0],
	["reverse", Vector3(-2.88,1.73,-3.96), Vector3(.42,1.88,2.25), 67.0],
	["basket", Vector3(1.49,1.24,-1.87), Vector3(3.21,.47,-3.56), 49.0],
	["rim", Vector3(-1.11,2.55,-2.73), Vector3(-.07,3.29,-4.51), 53.0],
	["boards", Vector3(2.94,3.75,4.38), Vector3(0,1.16,-.67), 69.0],
	["kit", Vector3(-2.51,.91,1.32), Vector3(-3.48,.61,.71), 42.0],
	["board", Vector3(1.81,2.52,2.14), Vector3(3.96,3.29,3.04), 44.0],
]
var frame := 0
var destination: String
var view := Camera3D.new()


func _initialize():
	destination = OS.get_cmdline_user_args()[0]
	change_scene_to_file("res://locations/gym/hall.tscn")
	RenderingServer.frame_post_draw.connect(shot)


func shot():
	frame += 1
	if frame == 1:
		root.add_child(view)
		view.make_current()
	if frame == 1 or (frame >= 21 and frame % 4 == 1):
		var i := 0 if frame == 1 else int((frame - 17)/4.0)
		if i >= views.size():
			quit()
			return
		view.position = views[i][1]
		view.look_at(views[i][2])
		view.fov = views[i][3]
	if frame >= 20 and frame % 4 == 0:
		var i := int((frame-20)/4.0)
		var filename := destination.path_join(views[i][0]+".png")
		var result := root.get_texture().get_image().save_png(filename)
		if result != OK:
			printerr("Capture failed: ", filename, " ", result)
			quit(1)
			return
		print(filename, " calls ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				" primitives ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))

