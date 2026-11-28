extends SceneTree

const RADIUS := 0.28
const HEIGHT := 1.72
const SPEED := 1.65
const MAX_STEP := 0.20
const MIN_DRY_HEIGHT := -0.12
const WAYPOINT_TOLERANCE := 0.12
const SOLID_LAYER := 1
const REQUIRED_MESHES := [
	"M11_Mountain_Terrain",
	"M11_Pond_And_Boulders",
	"M10_Stairs_Paths_Fences",
	"M09_Bridge_M09_Pond_Bridge",
]
const SOLID_PREFIXES := [
	"M01_", "M02_", "M10_", "M13_", "M09_Bridge", "M09_Hokora", "M09_Well",
	"M09_Yukimi", "M06_Lantern", "M12_Goshinboku_Trunk",
	"M11_Mountain_Terrain", "M11_Pond_And_Boulders",
]
const ROUTE := [
	Vector2(-7.15, 9.15),
	Vector2(-5.55, 9.40),
	Vector2(-4.25, 10.45),
	Vector2(-2.80, 11.05),
	Vector2(-1.25, 11.20),
	Vector2(0.30, 11.25),
	Vector2(1.80, 11.32),
	Vector2(3.15, 11.42),
	Vector2(3.91, 11.46), # West bridge landing
	Vector2(4.14, 11.54),
	Vector2(6.80, 12.40), # Deck centerline, 18-degree orientation
	Vector2(9.46, 13.26),
	Vector2(9.69, 13.34), # East bridge landing
	Vector2(10.15, 13.35),
	Vector2(10.55, 12.15),
	Vector2(10.85, 10.85),
	Vector2(11.15, 9.55),
	Vector2(11.45, 8.35),
	Vector2(10.75, 7.73), # Standing area beside the well
]


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1 or not FileAccess.file_exists(args[0]):
		printerr("Usage: Godot --headless --path <validation> --script validate_rear_route.gd -- <full-precinct.glb>")
		quit(2)
		return

	var document := GLTFDocument.new()
	var state := GLTFState.new()
	var error := document.append_from_file(args[0], state)
	if error != OK:
		printerr("GLB import failed (%s): %s" % [error_string(error), args[0]])
		quit(2)
		return
	var imported := document.generate_scene(state)
	if imported == null:
		printerr("Imported GLB did not produce a scene.")
		quit(2)
		return

	var world := Node3D.new()
	root.add_child(world)
	world.add_child(imported)
	var collider_meshes: Dictionary = {}
	_add_colliders(imported, collider_meshes)
	for mesh_name in REQUIRED_MESHES:
		if not collider_meshes.has(mesh_name):
			printerr("Required collision source not present: " + mesh_name)
			quit(2)
			return
	print("Imported %s with %d static mesh colliders." % [args[0], collider_meshes.size()])
	print("Capsule: diameter %.2f m, height %.2f m, max step %.2f m." % [RADIUS * 2.0, HEIGHT, MAX_STEP])

	var body := _make_capsule()
	world.add_child(body)
	await physics_frame
	await physics_frame

	var backward := ROUTE.duplicate()
	backward.reverse()
	var forward_ok: bool = await _walk(body, ROUTE, "Hokora to well")
	var backward_ok: bool = await _walk(body, backward, "Well to Hokora")
	quit(0 if forward_ok and backward_ok else 1)


func _add_colliders(node: Node, collider_meshes: Dictionary) -> void:
	if node is MeshInstance3D and node.mesh != null and _is_solid(str(node.name)):
		var triangle_mesh: ConcavePolygonShape3D = node.mesh.create_trimesh_shape()
		if triangle_mesh != null:
			triangle_mesh.backface_collision = true
			var collider := StaticBody3D.new()
			collider.name = "ValidationCollision"
			collider.collision_layer = SOLID_LAYER
			collider.collision_mask = 0
			var shape := CollisionShape3D.new()
			shape.shape = triangle_mesh
			collider.add_child(shape)
			node.add_child(collider)
			collider_meshes[str(node.name)] = true

	for child in node.get_children():
		if child is not StaticBody3D:
			_add_colliders(child, collider_meshes)


func _is_solid(source_name: String) -> bool:
	if source_name.ends_with("GlowCore"):
		return false
	if source_name.begins_with("M12_") and source_name.ends_with("_Trunk"):
		return true
	for prefix in SOLID_PREFIXES:
		if source_name.begins_with(prefix):
			return true
	return false


func _make_capsule() -> CharacterBody3D:
	var body := CharacterBody3D.new()
	body.collision_layer = 0
	body.collision_mask = SOLID_LAYER
	body.floor_max_angle = deg_to_rad(43.0)
	body.floor_snap_length = MAX_STEP
	body.floor_constant_speed = true
	body.safe_margin = 0.002
	var capsule := CapsuleShape3D.new()
	capsule.height = HEIGHT
	capsule.radius = RADIUS
	var collision := CollisionShape3D.new()
	collision.shape = capsule
	collision.position.y = HEIGHT * 0.5
	body.add_child(collision)
	return body


func _walk(body: CharacterBody3D, points: Array, label: String) -> bool:
	var start := _at_ground(points[0])
	var initial_floor := PhysicsRayQueryParameters3D.create(
		start + Vector3.UP * 0.60, start - Vector3.UP * 0.60, SOLID_LAYER
	)
	var hit := body.get_world_3d().direct_space_state.intersect_ray(initial_floor)
	if hit.is_empty() or hit.position.y < MIN_DRY_HEIGHT:
		printerr("FAIL %s: no dry spawn surface at %s." % [label, _model_coords(start)])
		return false
	body.global_position = hit.position + Vector3.UP * 0.012
	body.velocity = Vector3.ZERO
	await physics_frame

	var delta := 1.0 / Engine.physics_ticks_per_second
	var floorless_steps := 0
	var low_point := body.global_position.y
	var assisted_steps := 0
	var last_blockers: Array[String] = []

	for waypoint_index in range(1, points.size()):
		var target := _at_ground(points[waypoint_index])
		var best := INF
		var stalled_steps := 0
		var reached := false
		for _tick in range(420):
			var direction := target - body.global_position
			direction.y = 0.0
			var remaining := direction.length()
			if remaining <= WAYPOINT_TOLERANCE:
				reached = true
				break
			if remaining < best - 0.018:
				best = remaining
				stalled_steps = 0
			else:
				stalled_steps += 1
			if stalled_steps > 42:
				break

			var planar := direction.normalized() * minf(SPEED * delta, remaining)
			if body.is_on_floor() and _try_step(body, planar):
				assisted_steps += 1
				body.velocity = Vector3.DOWN
			else:
				var vertical := -1.0 if body.is_on_floor() else body.velocity.y - 9.8 * delta
				body.velocity = Vector3(planar.x / delta, vertical, planar.z / delta)
			body.move_and_slide()
			last_blockers = _colliders_at_body(body)
			low_point = minf(low_point, body.global_position.y)
			floorless_steps = 0 if body.is_on_floor() else floorless_steps + 1
			if body.global_position.y < MIN_DRY_HEIGHT or floorless_steps > 12:
				printerr("FAIL %s: lost walkable floor at %s toward %s (contact: %s)." %
					[label, _model_coords(body.global_position), _model_coords(target), str(last_blockers)])
				return false
			await physics_frame

		if not reached:
			printerr("FAIL %s: blocked at %s toward waypoint %d %s (contact: %s)." %
				[label, _model_coords(body.global_position), waypoint_index,
				_model_coords(target), str(last_blockers)])
			return false

	print("PASS %s: %d waypoints, lowest floor %.3f m, %d checked step-ups." %
		[label, points.size(), low_point, assisted_steps])
	return true


func _try_step(body: CharacterBody3D, planar: Vector3) -> bool:
	var original := body.global_transform
	if not body.test_move(original, planar):
		return false

	var up := Vector3.UP * MAX_STEP
	var elevated := original.translated(up)
	if body.test_move(original, up) or body.test_move(elevated, planar):
		return false
	var ahead := elevated.translated(planar)
	var landing := KinematicCollision3D.new()
	if not body.test_move(ahead, Vector3.DOWN * (MAX_STEP + 0.03), landing):
		return false
	if landing.get_normal().dot(Vector3.UP) < cos(body.floor_max_angle):
		return false
	var destination := ahead.origin + landing.get_travel()
	var rise := destination.y - original.origin.y
	if rise < 0.014 or rise > MAX_STEP:
		return false
	body.global_position = destination
	return true


func _colliders_at_body(body: CharacterBody3D) -> Array[String]:
	var names: Array[String] = []
	for collision_index in body.get_slide_collision_count():
		var collider := body.get_slide_collision(collision_index).get_collider() as Node
		if collider != null and is_instance_valid(collider.get_parent()):
			var name := str(collider.get_parent().name)
			if not names.has(name):
				names.append(name)
	return names


func _at_ground(point: Vector2) -> Vector3:
	# Blender X/Y/Z-Up -> glTF/Godot X/Y-Up/-Z.
	return Vector3(point.x, 0.0, -point.y)


func _model_coords(point: Vector3) -> String:
	return "(X %.2f, Y %.2f, Z %.2f)" % [point.x, -point.z, point.y]
