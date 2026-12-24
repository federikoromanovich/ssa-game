extends Node3D

const CAPTURES := ["full.png", "soldier.png", "civilian.png", "angle.png", "back.png"]

@onready var camera: Camera3D = $Camera3D
@onready var full_transform := camera.transform
@onready var full_size := camera.size


func _ready() -> void:
	get_viewport().msaa_2d = Viewport.MSAA_DISABLED
	if "--capture-npc" in OS.get_cmdline_user_args():
		set_process(false)
		set_process_input(false)
		_capture()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		get_tree().quit()
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1: _frame(0)
			KEY_2: _frame(1)
			KEY_3: _frame(2)


func _process(delta: float) -> void:
	var turn := Input.get_axis("ui_left", "ui_right") * delta * 1.6
	$Soldier.rotate_y(turn)
	$Civilian.rotate_y(turn)


func _frame(view: int) -> void:
	camera.transform = full_transform
	camera.size = full_size
	if view != 0:
		camera.rotation = Vector3.ZERO
		camera.size = 0.415
		camera.position.x = $Soldier.position.x if view == 1 else $Civilian.position.x
		camera.position.y = 1.645 if view == 1 else 1.585


func _capture() -> void:
	var folder := ProjectSettings.globalize_path("res://").path_join("../art/npc").simplify_path()
	if DisplayServer.get_name() == "headless" or DirAccess.make_dir_recursive_absolute(folder) != OK:
		push_error("NPC capture requires a graphics display and a writable art/npc folder")
		get_tree().quit(1)
		return
	for view in CAPTURES.size():
		_frame(view if view < 3 else 0)
		if view >= 3:
			$Soldier.rotation.y = 0.79 if view == 3 else PI
			$Civilian.rotation.y = -0.79 if view == 3 else PI
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var path := folder.path_join(CAPTURES[view])
		var image := get_viewport().get_texture().get_image()
		if not image or image.save_png(path) != OK:
			push_error("Could not save " + path)
			get_tree().quit(1)
			return
		print(path)
	get_tree().quit()
