# executed inside run.py ("look"): daylight views on concrete, to judge a model next to others
def look(tag, views, samples=48, w=1300, h=850):
    co = [o.matrix_world @ V(c) for o in objs for c in o.bound_box]; lo = V([min(c[i] for c in co) for i in range(3)]); hi = V([max(c[i] for c in co) for i in range(3)]); mid = (lo + hi) / 2; R = (hi - lo).length
    add = lambda o: (sc.collection.objects.link(o), o)[1]
    me = bpy.data.meshes.new("g"); me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); g = add(bpy.data.objects.new("g", me)); m = bpy.data.materials.new("g"); m.use_nodes = True; shade.X.nt = m.node_tree; P = shade.X(shade.X.new("ShaderNodeTexCoord").outputs["Object"]); bs = m.node_tree.nodes["Principled BSDF"]; shade.X.put(shade.scale(shade.rgb("#7d7b75"), shade.noise(P, 1.2, 9, .7) * 1.1 + .25), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .85; me.materials.append(m); g.location.z = lo.z if lo.z > -.2 else 0
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; sk = nt.nodes.new("ShaderNodeTexSky"); sk.sun_elevation = math.radians(42); sk.sun_rotation = math.radians(215); sk.sun_disc = False; nt.links.new(sk.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = .12
    l = bpy.data.lights.new("s", "SUN"); l.energy = 4.2; l.angle = .012; l.color = (1, .95, .87); s = add(bpy.data.objects.new("s", l)); s.rotation_euler = (math.radians(46), 0, math.radians(150))
    cam = add(bpy.data.objects.new("c", bpy.data.cameras.new("c"))); sc.camera = cam; cam.data.clip_end = 900; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = w, h; pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]; pts = pts[::max(1, len(pts) // 5000)]
    for i, (d, lens, fill, at) in enumerate(views):
        d = V(d).normalized(); cam.data.lens = lens; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update(); M = cam.matrix_world.to_3x3().transposed(); tan = 18 / lens; c = V(at) if at else mid.copy(); D = R * 2
        if at: D = fill / 2 / tan
        else:
            for _ in range(12): q = [M @ (p - (c + d * D)) for p in pts]; Xs = [p.x / -p.z / tan for p in q]; Ys = [p.y / -p.z / tan * w / h for p in q]; D *= max((max(Xs) - min(Xs)) / 2, (max(Ys) - min(Ys)) / 2) / fill; c += M.transposed() @ V(((max(Xs) + min(Xs)) / 2 * tan * D, (max(Ys) + min(Ys)) / 2 * tan * D * h / w, 0))
        cam.location = c + d * D; sc.render.filepath = f"{out}/{name}_{tag}{i}.png"; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
if "look" in sys.argv:
    F = [((-.75, 1, .42), 70, .93, None), ((.95, -.8, .5), 70, .93, None)]; F += [(v[0], 70, v[1], v[2]) for v in spec.get("close", [])]
    look("look", F); print("DONE", name, "tris", tris, round(time.time() - T0), "s"); sys.exit()
