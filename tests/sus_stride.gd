extends SceneTree
# Contact points on each sole in the model's original metric coordinates.
const Motion := preload("res://characters/sus/motion.gd")
const ANKLES := [Vector3(.130,.098,-.035),Vector3(-.130,.098,.036)]

func _initialize() -> void:
	var issues := 0
	for hz in [30,60,120]:
		var animator := Motion.new()
		var dt := 1./float(hz)
		var distance := 0.
		var speed := 1.55
		var previous := [Vector3.ZERO,Vector3.ZERO]
		var planted := [false,false]
		var contact := [0,0]
		var flight := 0
		var max_drift := 0.
		var lowest := 0.
		for tick in hz*7:
			var target := 4.35 if tick>=2*hz and tick<5*hz else 1.55
			speed = move_toward(speed,target,9.5*dt)
			distance += speed*dt
			animator.advance(dt,speed,0.)
			var airborne := true
			for i in 2:
				var foot: Transform3D = animator.pose["foot_l" if i==0 else "foot_r"]
				var center: Vector3 = foot*ANKLES[i]+Vector3.BACK*distance
				var heel := center + foot.basis*Vector3(0,-.098,-.083)
				var toe := center + foot.basis*Vector3(0,-.098,.166)
				var height := minf(heel.y,toe.y)
				lowest = minf(lowest,height)
				if height<.001:
					airborne = false
					contact[i]+=1
				var flat: bool = heel.y<.0001 and toe.y<.0001 and tick>hz
				if flat and planted[i]:
					max_drift = maxf(max_drift,center.distance_to(previous[i]))
				previous[i] = center
				planted[i] = flat
			if airborne and tick>hz*3 and tick<hz*5:
				flight += 1
		print(hz," Hz, contact ",contact,", flight ",flight,", min height ",lowest,", max drift ",max_drift)
		if contact.min()<hz or flight<hz*.15 or lowest<-.001 or max_drift>.005:
			issues+=1
	print("Stride failures = ",issues)
	quit(issues)
