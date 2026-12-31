# executed inside run.py: renders the hangar card, a cut-out and the side silhouette. Final images are made by finish.py
from mathutils import Matrix
posed = []                                    # launchers are shown raised on the card and saved lowered for the game
for bone, (piv, ang) in spec.get("pose", {}).items():
    for o in objs:
        if o["bone"].endswith(bone): posed.append((o, o.matrix_world.copy())); o.matrix_world = Matrix.Translation(V(piv)) @ Matrix.Rotation(math.radians(ang), 4, "X") @ Matrix.Translation(-V(piv)) @ o.matrix_world
bpy.context.view_layer.update()
co = [o.matrix_world @ V(c) for o in objs for c in o.bound_box]; lo = V([min(c[i] for c in co) for i in range(3)]); hi = V([max(c[i] for c in co) for i in range(3)]); mid = (lo + hi) / 2; dim = hi - lo; R = max(dim.x * .8, dim.y, 5.5)
def add(o): sc.collection.objects.link(o); return o
def plain(n, col, rough=.6, noise=0, emit=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = lin(col); bs.inputs["Roughness"].default_value = rough
    if emit: bs.inputs["Emission Color"].default_value = lin(col); bs.inputs["Emission Strength"].default_value = emit
    if noise:
        g = node(nt, "ShaderNodeTexCoord"); z = node(nt, "ShaderNodeTexNoise", i_Detail=9, i_Roughness=.65); z.inputs["Scale"].default_value = noise; nt.links.new(g.outputs["Object"], z.inputs["Vector"]); r = node(nt, "ShaderNodeMix", data_type="RGBA"); r.inputs[6].default_value = tuple(c * .45 for c in lin(col)[:3]) + (1,); r.inputs[7].default_value = tuple(min(1, c * 1.7) for c in lin(col)[:3]) + (1,); nt.links.new(z.outputs[0], r.inputs[0]); nt.links.new(r.outputs[2], bs.inputs["Base Color"]); b2 = node(nt, "ShaderNodeBump"); b2.inputs["Strength"].default_value = .25; nt.links.new(z.outputs[0], b2.inputs["Height"]); nt.links.new(b2.outputs[0], bs.inputs["Normal"])
    return m
def cube(c, d, m): bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = d; o.data.materials.append(m); return o
def light(kind, loc, target, energy, col, size=1.0, angle=60):
    l = bpy.data.lights.new("l", kind); l.energy = energy; l.color = col; o = add(bpy.data.objects.new("l", l)); o.location = loc
    if kind == "AREA": l.size = size
    if kind == "SPOT": l.spot_size = math.radians(angle); l.spot_blend = .7; l.shadow_soft_size = size
    o.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler(); return o
cam = add(bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))); sc.camera = cam
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.03, .038, .06, 1); bg.inputs[1].default_value = 1
# hangar at night
floor = plain("floor", "#5d6068", .55, 1.1); wall = plain("wall", "#2a2f3b", .8, .6); trim = plain("trim", "#12151c", .7); lampm = plain("lamp", "#ffe7bd", .5, 0, 14); dimwin = plain("win", "#8fa6c8", .5, 0, .5); line = plain("line", "#8a6a2a", .7, 3)
az = math.radians(spec.get("az", 52)); back = V((math.sin(az), -math.cos(az), 0)); side = V((back.y, -back.x, 0))
S = []; k = R / 7
def place(u, w, h, d, m): o = cube(back * w + side * u + V((0, 0, h)), d, m); o.rotation_euler.z = math.atan2(side.y, side.x); S.append(o); return o
bpy.ops.mesh.primitive_plane_add(size=400); g = bpy.context.object; g.data.materials.append(floor); S.append(g)
W = 17 * k + 6
place(0, W, 6 * k, (70 * k, .6, 12 * k), wall)
for i in range(-9, 10): place(i * 3.4 * k, W - .5, 6 * k, (.35 * k, .5, 12 * k), trim)
for i in range(-6, 7): place(i * 5 * k, W - .55, 5.0 * k, (2.6 * k, .3, .9 * k), dimwin if i % 3 else trim)
for i in (-7, 6): place(i * 2.7 * k, W - .8, 1.9 * k, (3.6 * k, 1, 3.8 * k), trim)
for i in (-2, 1): place(i * 6 * k + 2 * k, W - 1.2, 8.6 * k, (.7 * k, .4, .3 * k), lampm)
for u, hh in ((-11, 1.0), (-13, 1.8), (9.5, .9), (12, 1.4)): place(u * k, W - 4 * k, hh * k / 2, (2 * k, 1.5 * k, hh * k), trim)
place(-3 * k, -1.5 * k, .006, (.16 * k, 60 * k, .01), line)
c0 = lin(spec["paint"]["colors"][0]); E_ = R * R * min(1, (.12 / (.2 * c0[0] + .7 * c0[1] + .1 * c0[2])) ** .6)
light("SPOT", tuple(mid - back * 3 * k + side * -5 * k + V((0, 0, 10 * k))), mid, 170 * E_, (1, .95, .86), .5 * k, 62); light("SPOT", tuple(mid + back * 6 * k + side * 6 * k + V((0, 0, 9 * k))), mid, 95 * E_, (.62, .74, 1), .4 * k, 60)
light("AREA", tuple(mid - back * 9 * k + side * 5 * k + V((0, 0, 4 * k))), mid, 30 * E_, (.75, .83, 1), 5 * k); light("AREA", tuple(mid - back * 7 * k - side * 9 * k + V((0, 0, 3 * k))), mid, 28 * E_, (1, .86, .7), 5 * k)
def aim(direction, lens, fill, ortho=False, shift=0):
    d = V(direction).normalized(); cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update(); M = cam.matrix_world.to_3x3().transposed(); asp = sc.render.resolution_x / sc.render.resolution_y
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]; pts = pts[::max(1, len(pts) // 6000)]
    if ortho:
        q = [M @ p for p in pts]; x0, x1 = min(p.x for p in q), max(p.x for p in q); y0, y1 = min(p.y for p in q), max(p.y for p in q); cam.data.type = "ORTHO"; cam.data.ortho_scale = max((x1 - x0) / fill[0], (y1 - y0) / fill[1] * asp); c = M.transposed() @ V(((x0 + x1) / 2, (y0 + y1) / 2, 0)); cam.location = c + d * 80; cam.data.clip_end = 500; return
    cam.data.type = "PERSP"; cam.data.lens = lens; tan = 18 / lens; c = mid.copy(); D = R * 3
    for _ in range(12):
        q = [M @ (p - (c + d * D)) for p in pts]; X = [p.x / -p.z / tan for p in q]; Y = [p.y / -p.z / tan * asp for p in q]; D *= max((max(X) - min(X)) / 2 / fill[0], (max(Y) - min(Y)) / 2 / fill[1]); c += M.transposed() @ V(((max(X) + min(X)) / 2 * tan * D, ((max(Y) + min(Y)) / 2 + shift) * tan * D / asp, 0))
    cam.location = c + d * D; cam.data.clip_end = 2000
def shot(path, w, h, samples, transparent):
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.film_transparent = transparent; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
def hide(v):
    for o in S: o.hide_render = v
def show_all():
    hide(True)
    for o, m in posed: o.matrix_world = m
    bpy.context.view_layer.update()
sc.render.resolution_x, sc.render.resolution_y = 816, 550; q = 48 if draft else 160
el = spec.get("el", 13); aim(-back + V((0, 0, math.tan(math.radians(el)))), 50, tuple(min(.9, f * k) for f, k in zip(spec.get("fill", (.66, .62)), (.84, .84))), shift=-.08); shot(f"{out}/{name}_full.png", 816, 550, q, False)
hide(True); shot(f"{out}/{name}_cut.png", 816, 550, q, True)
sc.render.resolution_x, sc.render.resolution_y = 832, 432; aim(spec.get("side", (1, 0, 0)), 50, (.74, .74), True); shot(f"{out}/{name}_side.png", 832, 432, 16, True)
if draft:
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .38, .42, 1); sc.render.resolution_x, sc.render.resolution_y = 800, 540
    for i, d in enumerate(((-.9, -1, .55), (.9, .9, .25), (0, .001, 1))): aim(d, 60, (.9, .9)); shot(f"{out}/{name}_v{i}.png", 800, 540, 24, True)
