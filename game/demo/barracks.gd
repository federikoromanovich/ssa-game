extends Node3D
## A short walk down the aisle. Dimensions and walking speed are in metres.

enum Shape { BLOCK, PIPE, ROUND, LIT, FOLIAGE, SHADE }
const STEEL := 0x263645
const ENAMEL := 0xc3dacd
const LINEN := 0xe9e9d8
const PAINT := 0x3b888b
const PLASTER := 0xeddcc4
const INK := 0x12283d
const GOLD := 0xffb837
const OAK := 0x955634
const ROOM_LENGTH := 16.0

@onready var _view: Camera3D = $View
@onready var _sun: DirectionalLight3D = $Sun

var _batches := {}
var _rng := RandomNumberGenerator.new()
var _pointer := Vector2.ZERO
var _speed := Vector2.ZERO
var _stride := 0.0
var _time := 0.0
var _pollen := MultiMeshInstance3D.new()


func _ready() -> void:
    _rng.seed = 477
    _light()
    _building()
    _end_wall()
    for i in 6:
        var z := 6.2 - i * 2.45
        for side in [-1, 1]:
            _bed(side, z, i)
            _nightstand(side, z - 0.88, i)
    _commit()
    _motes()
    _view.rotation = Vector3(-0.109, 0.086, 0.0)


func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseMotion:
        _pointer = (event.position / get_viewport().get_visible_rect().size * 2.0 - Vector2.ONE).clamp(
            -Vector2.ONE, Vector2.ONE
        )


func _process(delta: float) -> void:
    _time += delta
    _sun.light_energy = 3.06 + 0.32 * sin(_time * 0.91) + 0.17 * sin(_time * 1.36)
    _pollen.position = Vector3(sin(_time * 0.42) * 0.15, sin(_time * 0.61) * 0.08, cos(_time * 0.33) * 0.19)
    var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
    _speed = _speed.move_toward(direction * 2.4, 12.0 * delta)
    _stride += _speed.length() * delta * 4.5
    _view.position.x = clampf(_view.position.x + _speed.x * delta, -1.12, 1.12)
    _view.position.z = clampf(_view.position.z + _speed.y * delta, -5.85, 7.48)
    _view.position.y = 1.59 + 0.009 * _speed.length() * sin(_stride) + 0.003 * sin(_time * 2.4)
    var look := Vector3(-0.109 - _pointer.y * 0.28, 0.086 - _pointer.x * 0.65, 0.0)
    _view.rotation = _view.rotation.lerp(look, 1.0 - exp(-7.0 * delta))


func _light() -> void:
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color("#b4edff")
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("#8ab3ea")
    env.ambient_light_sky_contribution = 0.0
    env.ambient_light_energy = 0.60
    env.fog_enabled = true
    env.fog_light_color = Color("#bacdd4")
    env.fog_density = 0.0065
    env.fog_sun_scatter = 0.23
    _view.environment = env
    _sun.look_at(Vector3(1.0, -0.43, 0.6))
    for z in [4.1, -3.2]:
        var fill := OmniLight3D.new()
        fill.position = Vector3(1.64, 2.96, z)
        fill.omni_range = 5.2
        fill.light_color = Color("#ffe4b9")
        fill.light_energy = 1.77
        add_child(fill)
    for z in [4.1, -1.5, -6.1]:
        var bounce := OmniLight3D.new()
        bounce.position = Vector3(-2.87, 2.46, z)
        bounce.omni_range = 5.8
        bounce.light_color = Color("#fff1cc")
        bounce.light_energy = 2.4
        add_child(bounce)


func _motes() -> void:
    var particles := MultiMesh.new()
    particles.transform_format = MultiMesh.TRANSFORM_3D
    particles.instance_count = 155
    var particle := BoxMesh.new()
    var glow := StandardMaterial3D.new()
    glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
    glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
    glow.albedo_color = Color(1.0, 0.91, 0.62, 0.46)
    particle.material = glow
    particles.mesh = particle
    for i in particles.instance_count:
        var scale_factor := _rng.randf_range(0.002, 0.009)
        var point := Vector3(_rng.randf_range(-4, 0.4), _rng.randf_range(0.42, 2.8), _rng.randf_range(-7, 5))
        particles.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * scale_factor), point))
    _pollen.multimesh = particles
    _pollen.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(_pollen)


# Group all fixtures by primitive so repeated details need only a few draw calls.
func _part(at: Vector3, size: Vector3, rgb: int, shape := Shape.BLOCK, angle := Vector3.ZERO) -> void:
    if not _batches.has(shape):
        _batches[shape] = []
    var pose := Transform3D(Basis.from_euler(angle) * Basis.from_scale(size), at)
    _batches[shape].append([pose, Color.hex((rgb << 8) | 255).srgb_to_linear()])


func _commit() -> void:
    for shape in _batches:
        var surface := StandardMaterial3D.new()
        surface.vertex_color_use_as_albedo = true
        surface.roughness = 0.86
        var batch := MultiMesh.new()
        batch.transform_format = MultiMesh.TRANSFORM_3D
        batch.use_colors = true
        batch.instance_count = _batches[shape].size()
        var mesh: PrimitiveMesh
        if shape in [Shape.PIPE, Shape.FOLIAGE]:
            var pipe := CylinderMesh.new()
            pipe.height = 1.0
            pipe.radial_segments = 24 if shape == Shape.PIPE else 8
            if shape == Shape.FOLIAGE:
                pipe.top_radius = 0.0
            mesh = pipe
        elif shape == Shape.ROUND:
            var cushion := SphereMesh.new()
            cushion.radial_segments = 12
            cushion.rings = 6
            mesh = cushion
        else:
            mesh = BoxMesh.new()
        mesh.material = surface
        batch.mesh = mesh
        for i in batch.instance_count:
            batch.set_instance_transform(i, _batches[shape][i][0])
            batch.set_instance_color(i, _batches[shape][i][1])
        var group := MultiMeshInstance3D.new()
        group.multimesh = batch
        if shape in [Shape.LIT, Shape.FOLIAGE, Shape.SHADE]:
            group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            if shape == Shape.LIT:
                surface.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
            if shape == Shape.SHADE:
                surface.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
                surface.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
                surface.albedo_color.a = 0.32
        add_child(group)
    _batches.clear()


func _building() -> void:
    # Painted floorboards. Stagger the end joints for every other board.
    _part(Vector3(0, -0.07, 0), Vector3(9, 0.1, ROOM_LENGTH), 0x513022)
    for i in 50:
        for j in 6:
            var tone: int = [0xbb7950, 0xc88d5b, 0xb0724b, 0xd6985e, 0xbb8257][_rng.randi_range(0, 4)]
            _part(Vector3(-4.41 + 0.18 * i, -0.023, -8 + 3.2 * j + (i % 2) * 1.6),
                Vector3(0.177, 0.046, 3.19), tone)
    for x in [-1.32, 1.32]:
        _part(Vector3(x, 0.002, 0), Vector3(0.067, 0.004, ROOM_LENGTH), LINEN)
        _part(Vector3(x * 1.05, 0.002, 0), Vector3(0.018, 0.004, ROOM_LENGTH), LINEN)
    _part(Vector3(0, 3.83, 0), Vector3(9, 0.16, ROOM_LENGTH), PLASTER)
    for face in [-1, 1]:
        _part(Vector3(0, 1.89, face * 8), Vector3(9, 3.78, 0.18), PLASTER)
        _part(Vector3(0, 0.78, face * 7.91), Vector3(9, 1.56, 0.05), PAINT)
        _part(Vector3(0, 1.58, face * 7.90), Vector3(9, 0.065, 0.08), STEEL)
        _part(Vector3(0, 0.09, face * 7.87), Vector3(9, 0.18, 0.08), INK)
        _part(Vector3(face * 4.46, 0.51, 0), Vector3(0.2, 1.02, ROOM_LENGTH), PAINT)
        _part(Vector3(face * 4.46, 3.54, 0), Vector3(0.2, 0.5, ROOM_LENGTH), PLASTER)
    _part(Vector3(4.46, 2.14, 0), Vector3(0.2, 2.3, ROOM_LENGTH), PLASTER)
    _part(Vector3(4.35, 1.58, 0), Vector3(0.08, 0.065, ROOM_LENGTH), STEEL)
    for i in 5:
        var z := i * 3.2 - 6.4
        _window(z)
        _part(Vector3(0, 3.6, z - 1.45), Vector3(9, 0.34, 0.3), 0xdbcabf)
        for x in [-1, 1]:
            _part(Vector3(x, 3.64, z), Vector3(0.24, 0.2, 1.43), 0x777971)
            _part(Vector3(x, 3.53, z), Vector3(0.2, 0.04, 1.37), 0xfff6d2, Shape.LIT)
    for i in 22:
        _locker(7.5 - i * 0.705)
    for i in 48:
        var x := _rng.randf_range(-16.0, -8.0)
        var z := _rng.randf_range(-19.0, 8.0)
        var green: int = [0xa1d2bb, 0xb9c78e, 0x80b7a5, 0x7bb470][_rng.randi_range(0, 3)]
        var crown := _rng.randf_range(1.4, 3.75)
        for tier in 4:
            var span := 2.45 - tier * 0.44
            _part(Vector3(x, crown - 2.5 + tier * 0.6, z), Vector3(span, 1.76, span),
                green, Shape.FOLIAGE)
    for y in [2.77, 2.94]:
        _part(Vector3(4.16, y, 0), Vector3(0.09, 16, 0.09), ENAMEL, Shape.PIPE, Vector3(PI / 2, 0, 0))
        for i in 10:
            _part(Vector3(4.16, y, -7.5 + 1.6 * i), Vector3(0.125, 0.064, 0.125),
                STEEL, Shape.PIPE, Vector3(PI / 2, 0, 0))


func _window(z: float) -> void:
    _part(Vector3(-4.46, 2.15, z - 1.42), Vector3(0.27, 2.32, 0.44), PLASTER)
    _part(Vector3(-4.32, 1.01, z), Vector3(0.48, 0.1, 2.96), LINEN)
    for dz in [-1.21, -0.29, 0.63, 1.5]:
        _part(Vector3(-4.4, 2.18, z + dz), Vector3(0.15, 2.35, 0.081), ENAMEL)
    for y in [1.08, 2.71, 3.29]:
        _part(Vector3(-4.4, y, z + 0.12), Vector3(0.15, 0.085, 2.74), ENAMEL)
    for i in 16:
        _part(Vector3(-4.14, 0.53, z - 0.87 + i * 0.116), Vector3(0.2, 0.71, 0.082), ENAMEL)


func _locker(z: float) -> void:
    _part(Vector3(4, 1.11, z), Vector3(0.67, 2.21, 0.7), STEEL)
    _part(Vector3(3.66, 1.16, z), Vector3(0.057, 2.07, 0.677), 0x577783)
    _part(Vector3(3.627, 1.16, z - 0.31), Vector3(0.03, 2.07, 0.014), 0x7496a3)
    _part(Vector3(3.627, 1.16, z + 0.31), Vector3(0.03, 2.07, 0.014), INK)
    _part(Vector3(3.624, 1.51, z), Vector3(0.028, 0.112, 0.27), ENAMEL)
    _part(Vector3(3.61, 1.51, z), Vector3(0.028, 0.065, 0.21), OAK)
    for y in [1.75, 0.25]:
        for j in 4:
            _part(Vector3(3.621, y + j * 0.065, z), Vector3(0.032, 0.025, 0.39), INK)
    _part(Vector3(3.584, 1.05, z + 0.24), Vector3(0.076, 0.203, 0.052), INK)
    _part(Vector3(3.54, 1.13, z + 0.24), Vector3(0.035, 0.063, 0.048), GOLD)


func _bed(side: int, z: float, index: int) -> void:
    var x := side * 2.58
    var wool := 0x3e6965 if index % 3 != 1 else 0x456875
    _part(Vector3(x, 0.002, z), Vector3(2.08, 0.003, 1.01), INK, Shape.SHADE)
    _part(Vector3(x, 0.005, z), Vector3(1.89, 0.003, 0.78), INK, Shape.SHADE)
    _part(Vector3(x, 0.372, z), Vector3(2.02, 0.09, 0.94), STEEL)
    _part(Vector3(x, 0.476, z), Vector3(1.98, 0.133, 0.92), LINEN)
    _part(Vector3(x - side * 0.235, 0.54, z), Vector3(1.51, 0.114, 0.928), wool)
    for dx in [-0.86, -0.79, 0.15, 0.22]:
        _part(Vector3(x + side * dx, 0.542, z), Vector3(0.035, 0.116, 0.931), ENAMEL)
    _part(Vector3(x + side * 0.48, 0.55, z), Vector3(0.15, 0.128, 0.933), LINEN)
    _part(Vector3(x + side * 0.744, 0.593, z), Vector3(0.5, 0.19, 0.81), LINEN, Shape.ROUND)
    for dx in [-1, 1]:
        var end: float = x + dx * 1.006
        var h := 0.88 if side != dx else 1.06
        for dz in [-0.46, 0.46]:
            _part(Vector3(end, h * 0.5, z + dz), Vector3(0.048, h, 0.048), STEEL, Shape.PIPE)
            _part(Vector3(end, h, z + dz), Vector3.ONE * 0.053, ENAMEL, Shape.ROUND)
        for y in [h, 0.61]:
            _part(Vector3(end, y, z), Vector3(0.036, 0.92, 0.036), STEEL,
                Shape.PIPE, Vector3(PI / 2, 0, 0))
        for j in 5:
            _part(Vector3(end, 0.5 * (h + 0.61), z + 0.155 * (j - 2)),
                Vector3(0.018, h - 0.61, 0.018), STEEL, Shape.PIPE)
    # Inspection card, under-bed trunk, spare boots.
    var foot := x - side
    _part(Vector3(foot - side * 0.03, 0.75, z + 0.21), Vector3(0.025, 0.102, 0.24), LINEN)
    for i in 2:
        _part(Vector3(foot - side * 0.045, 0.765 - 0.03 * i, z + 0.21),
            Vector3(0.01, 0.012, 0.185 - 0.05 * i), INK)
    _part(Vector3(x, 0.147, z), Vector3(0.83, 0.284, 0.68), 0x40513a)
    _part(Vector3(x, 0.251, z), Vector3(0.857, 0.061, 0.69), 0x293d32)
    for dz in [-0.132, 0.132]:
        _part(Vector3(foot + side * 0.2, 0.076, z + dz), Vector3(0.35, 0.15, 0.14), INK, Shape.ROUND)
        _part(Vector3(foot + side * 0.288, 0.138, z + dz), Vector3(0.172, 0.259, 0.148), STEEL, Shape.PIPE)


func _nightstand(side: int, z: float, index: int) -> void:
    var x := side * 2.24
    _part(Vector3(x, 0.37, z), Vector3(0.47, 0.74, 0.46), 0x714832)
    _part(Vector3(x, 0.756, z), Vector3(0.51, 0.045, 0.51), 0xc5814a)
    for j in 3:
        var y := 0.155 + 0.224 * j
        _part(Vector3(x - side * 0.238, y, z), Vector3(0.03, 0.207, 0.433), OAK)
        _part(Vector3(x - side * 0.264, y, z), Vector3(0.034, 0.027, 0.143), GOLD)
    if index % 2 == 0:
        _part(Vector3(x - 0.105, 0.84, z), Vector3(0.105, 0.12, 0.105), ENAMEL, Shape.PIPE)
        _part(Vector3(x - 0.105, 0.9, z), Vector3(0.084, 0.006, 0.084), INK, Shape.PIPE)
    else:
        _part(Vector3(x, 0.8, z), Vector3(0.19, 0.04, 0.27), LINEN)
        _part(Vector3(x, 0.825, z), Vector3(0.21, 0.012, 0.28), 0xa53c28)


func _end_wall() -> void:
    _part(Vector3(0, 1.19, -7.82), Vector3(2.05, 2.38, 0.15), STEEL)
    for side in [-1, 1]:
        _part(Vector3(side * 0.47, 1.14, -7.73), Vector3(0.92, 2.28, 0.08), 0x287378)
        _part(Vector3(side * 0.47, 1.68, -7.672), Vector3(0.73, 0.84, 0.04), STEEL)
        _part(Vector3(side * 0.47, 1.68, -7.64), Vector3(0.65, 0.76, 0.04), 0xffefcf, Shape.LIT)
        _part(Vector3(side * 0.11, 1.11, -7.59), Vector3(0.039, 0.306, 0.055), GOLD)
    # Wall clock, minute marks and two hands.
    for i in 2:
        var diameter := 0.64 - i * 0.064
        _part(Vector3(0, 2.94, -7.86 + i * 0.045), Vector3(diameter, 0.07, diameter),
            INK if i == 0 else LINEN, Shape.PIPE, Vector3(PI / 2, 0, 0))
    for i in 12:
        var a := i * PI / 6
        _part(Vector3(-0.23 * sin(a), 2.94 + 0.23 * cos(a), -7.766),
            Vector3(0.014, 0.051, 0.02), INK, Shape.BLOCK, Vector3(0, 0, a))
    for a in [1.05, -0.49]:
        _part(Vector3(-0.1 * sin(a), 2.94 + 0.1 * cos(a), -7.755),
            Vector3(0.022, 0.2, 0.018), INK, Shape.BLOCK, Vector3(0, 0, a))
    _part(Vector3(-2.38, 1.85, -7.79), Vector3(1.96, 1.27, 0.126), OAK)
    _part(Vector3(-2.38, 1.85, -7.70), Vector3(1.86, 1.17, 0.06), INK)
    for i in 4:
        for j in 2:
            var x := -3.015 + i * 0.423
            var y := 1.543 + j * 0.497
            _part(Vector3(x, y, -7.65), Vector3(0.314, 0.391, 0.02), LINEN)
            _part(Vector3(x, y + 0.11, -7.629), Vector3(0.252, 0.028, 0.02), PAINT)
            for k in 5:
                var width := _rng.randf_range(0.12, 0.25)
                _part(Vector3(x - (0.25 - width) / 2, y + 0.05 - k * 0.042, -7.629),
                    Vector3(width, 0.01, 0.02), STEEL)
    _part(Vector3(-2.38, 2.298, -7.632), Vector3(1.58, 0.089, 0.025), 0xcc482c)
    _part(Vector3(2.31, 1.67, -7.78), Vector3(1.71, 2.22, 0.126), INK)
    _part(Vector3(2.31, 1.67, -7.70), Vector3(1.62, 2.13, 0.06), 0x18446c)
    var number := Label3D.new()
    number.text = "03"
    number.font_size = 180
    number.pixel_size = 0.0058
    number.outline_size = 0
    number.position = Vector3(2.31, 1.96, -7.62)
    add_child(number)
    for i in [-1, 1]:
        _part(Vector3(2.31, 1.09 + i * 0.091, -7.646), Vector3(1.63, 0.08, 0.026), GOLD)
