extends SceneTree

var failures := 0

func check(ok: bool, label: String) -> void:
    if not ok:
        failures += 1
        printerr("FAIL ", label)

func _initialize() -> void:
    for suit in ["army", "civil"]:
        var scene := load("res://characters/sus/sus_" + suit + ".glb") as PackedScene
        check(scene != null, suit + " resource")
        if scene == null:
            continue
        var model := scene.instantiate()
        var face := model.find_child("Head", true, false) as MeshInstance3D
        var frames := model.find_child("Frames", true, false) as MeshInstance3D
        check(face != null and frames != null, suit + " head and eyewear")
        if face != null and frames != null:
            var skin := face.mesh.surface_get_material(0) as BaseMaterial3D
            check(skin != null, suit + " skin material")
            if skin != null:
                check(skin.albedo_texture != null and skin.albedo_texture.get_size() == Vector2(4096, 4096), suit + " skin atlas")
                check(skin.roughness_texture != null and skin.roughness_texture.get_size() == Vector2(1024, 1024), suit + " roughness")
                check(skin.normal_texture != null and skin.normal_texture.get_size() == Vector2(2048, 2048), suit + " skin normal map")
                check(skin.vertex_color_use_as_albedo, suit + " contact shadows")
            check(frames.get_aabb().size.x > 0.13, suit + " frame extent")
        model.free()
    print("Sus 3.2 import, failures = ", failures)
    quit(failures)
