# Run with a graphics device: godot --path game --script "$PWD/tests/dialogue_face.gd"
extends SceneTree

const LEFT_EYE := Rect2i(154, 575, 105, 66)
const RIGHT_EYE := Rect2i(274, 570, 72, 74)
const MOUTH := Rect2i(176, 680, 169, 97)
const HAIR := Rect2i(130, 460, 90, 45)

var canvas := SubViewport.new()
var dialogue = preload("res://ui/dialogue/conversation.tscn").instantiate()
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func capture(elapsed: float, speech: float) -> Image:
	dialogue.elapsed = elapsed
	dialogue.line_time = speech
	await RenderingServer.frame_post_draw
	return canvas.get_texture().get_image()

func changed(a: Image, b: Image, area: Rect2i) -> int:
	var count := 0
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var delta := a.get_pixel(x, y) - b.get_pixel(x, y)
			if maxf(absf(delta.r), maxf(absf(delta.g), absf(delta.b))) > 0.1:
				count += 1
	return count

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", message)

func check_poses(area: Rect2i, first: Image, mid: Image, last: Image, minimum: int, feature: String) -> void:
	var start := changed(first, mid, area)
	var finish := changed(mid, last, area)
	var total := changed(first, last, area)
	print(feature, " changed pixels (first-mid, mid-last, first-last): ", [start, finish, total])
	check(start > minimum and finish > minimum and total > minimum, feature + " needs three distinct poses")

func check_opening(closed: Image, peak: Image) -> void:
	var onset := await capture(2.0, 0.055)
	check(changed(closed, onset, MOUTH) == 0, "Lips should start closed")
	var early := changed(closed, await capture(2.0, 0.12), MOUTH)
	var middle := changed(closed, await capture(2.0, 0.16), MOUTH)
	var late := changed(closed, await capture(2.0, 0.20), MOUTH)
	var full := changed(closed, peak, MOUTH)
	print("Lips changed from rest at 120, 160, 200, 240 ms: ", [early, middle, late, full])
	check(early > 40 and middle > early + 40 and late > middle + 40 and full > late + 40,
			"First syllable should open gradually through 240 ms")

func run() -> void:
	canvas.size = Vector2i(1600, 900)
	canvas.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(canvas)
	canvas.add_child(dialogue)
	if DisplayServer.get_name() == "headless":
		print("SKIP dialogue_face requires a real renderer")
		quit()
		return
	dialogue.set_process(false)
	dialogue.reduced = false
	# Rows are eyelid poses, columns are lip poses. Each axis is independent.
	var frames := []
	for elapsed in [2.0, 3.435, 3.48]:
		var row: Array[Image] = []
		for speech in [4.0, 0.14, 0.24]:
			row.append(await capture(elapsed, speech))
		frames.append(row)
	await check_opening(frames[0][0], frames[0][2])
	check_poses(MOUTH, frames[0][0], frames[0][1], frames[0][2], 150, "Lips")
	check_poses(LEFT_EYE, frames[0][2], frames[1][2], frames[2][2], 45, "Left eyelid")
	check_poses(RIGHT_EYE, frames[0][2], frames[1][2], frames[2][2], 45, "Right eyelid")
	for i in range(3):
		for j in range(3):
			var frame: Image = frames[i][j]
			var pose := " (eyes %d, lips %d)" % [i, j]
			if i != 0:
				check(changed(frames[0][j], frame, MOUTH) == 0, "Blink altered lips" + pose)
			if j != 0:
				for eye in [LEFT_EYE, RIGHT_EYE]:
					check(changed(frames[i][0], frame, eye) == 0, "Speech altered eyes" + pose)
			if i != 0 or j != 0:
				check(changed(frames[0][0], frame, HAIR) == 0, "Hair changed" + pose)
	print("Dialogue face: ", failures, " failures")
	quit(failures)
