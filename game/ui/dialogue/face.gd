extends Sprite2D

# Seconds from the start of each syllable and the target lip position.
# Open on the vowel, then release more quickly for the next consonant.
const SPEECH_DELAY := 0.055
const PART_TIME := 0.065
const OPEN_TIME := 0.185
const CLOSE_TIME := 0.110
const SYLLABLES := [
	Vector2(0.000, 2.0), Vector2(0.360, 1.0), Vector2(0.610, 2.0),
	Vector2(1.035, 1.0), Vector2(1.280, 2.0), Vector2(1.650, 1.0),
]
const CYCLE := 1.940
const ORIGIN := Vector2(-86,394)
@onready var talk := get_parent()

func _ready() -> void:
	centered = false
	texture = preload("sus_natural.png")
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	scale = Vector2.ONE * 0.503
	material = ShaderMaterial.new()
	material.shader = preload("face.gdshader")
	material.set_shader_parameter("mid",preload("sus_mid.png"))
	material.set_shader_parameter("expressive",preload("sus_speech.png"))
	hide()

func _process(_delta: float) -> void:
	visible = not talk.ended and not talk.journal and talk.elapsed >= 0.67
	if not visible:
		return
	var arrival := smoothstep(0.67,0.79,talk.elapsed)
	position = ORIGIN + Vector2(-121,32) * (1.0-arrival)
	self_modulate.a = arrival
	var phase := fposmod(talk.elapsed+0.38,3.8)
	var blink := 0
	if not talk.reduced and phase < 0.165:
		blink = 2 if phase >= 0.033 and phase < 0.107 else 1
	material.set_shader_parameter("eyelids",blink)
	material.set_shader_parameter("lips", _lip_position())

func _lip_position() -> float:
	var elapsed: float = talk.line_time - SPEECH_DELAY
	var remaining: float = minf(3.35, talk.line.length() * 0.06) - talk.line_time
	if talk.choosing or elapsed <= 0.0 or remaining <= 0.0:
		return 0.0
	if talk.reduced:
		return 1.0
	var time := fposmod(elapsed, CYCLE)
	for i in range(SYLLABLES.size() - 1, -1, -1):
		var beat: Vector2 = SYLLABLES[i]
		if time < beat.x:
			continue
		var next: float = SYLLABLES[i + 1].x if i + 1 < SYLLABLES.size() else CYCLE
		var age := time - beat.x
		var opening := smoothstep(0.0, PART_TIME, age)
		if beat.y > 1.0:
			opening += smoothstep(PART_TIME, OPEN_TIME, age)
		var closing := smoothstep(0.0, CLOSE_TIME, minf(next - time, remaining))
		return opening * closing
	return 0.0
