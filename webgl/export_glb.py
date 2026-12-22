"""Export the scene that is open as a .glb, then pack every scene into one self-contained WebGL page.

    blender --background sato-backend.blend --python webgl/export_glb.py
    blender --background sato-harness.blend --python webgl/export_glb.py
    blender --background sato-harness-request.blend --python webgl/export_glb.py
    blender --background sato-group.blend --python webgl/export_glb.py [-- --page-only]

Run from the top of the repo, once for each .blend that changed. Writes a .glb named after the .blend, then index.html,
using viewer.html and fonts/ beside this file. The page needs all four .glb files.
--page-only rebuilds index.html from the last .glb files, for changes to viewer.html alone.
The .blend is changed in memory only, never saved. What the .glb gains over the .blend:
  - plain materials any viewer can read, with the three toon tones kept in each material's extras
  - a "Meeting lines" object: the lines where solids run into each other
  - "part" and "group" in each object's extras. A part is one solid and the lettering on it. A group is the parts that
    stand or lean on each other, such as a cartridge and its instrument. The page moves things by part and by group.
  - an empty called "Number 1" and so on at the middle of each number on the drawing. The page draws the numbers itself.
"""
import base64, gzip, math, os, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = ["sato-backend", "sato-harness", "sato-harness-request", "sato-group"]
glb_path = lambda name: os.path.join(HERE, "..", name + ".glb")
PAGE = os.path.join(HERE, "..", "index.html")
SOLID = [c for c in ("Nodes", "Vanes", "Agents", "Inside harness", "Inside the hosts", "Pipes", "Apps and outside services") if c in bpy.data.collections]
FLAT = ["Ink details", "Labels"]

def world_mesh(ob, deps):
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    v = [ob.matrix_world @ q.co for q in me.vertices]
    faces, tris = [tuple(p.vertices) for p in me.polygons], [tuple(t.vertices) for t in me.loop_triangles]
    ev.to_mesh_clear()
    return v, faces, tris

def new_object(name, v, e, f, mat, coll):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, e, f)
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.data.collections[coll].objects.link(ob)
    return ob

def meet(p, q):
    """The segment shared by two triangles, if any."""
    pts = []
    for s, t in ((p, q), (q, p)):
        for a, b in ((s[0], s[1]), (s[1], s[2]), (s[2], s[0])):
            d = b - a
            if d.length > 1e-7:
                h = intersect_ray_tri(*t, d, a, True)
                if h and 0 <= (h - a).dot(d) / d.length_squared <= 1:
                    pts.append(h)
    best = max(((a, b) for a in pts for b in pts), key=lambda s: (s[0] - s[1]).length, default=None)
    return best if best and (best[0] - best[1]).length > 2e-3 else None

def box_of(v):
    return tuple(Vector([g(q[k] for q in v) for k in range(3)]) for g in (min, max))

def sort_parts(solids, deps):
    """Number the parts and groups; see the top of this file."""
    near = lambda a, b, gap: all(a[0][k] < b[1][k] + gap and b[0][k] < a[1][k] + gap for k in range(3))
    root = list(range(len(solids)))
    def find(i):
        while root[i] != i:
            i = root[i]
        return i
    ground = lambda s: s[1].name.endswith(" plinth") or s[1].name == "%harness"      # floors would join everything
    for i, a in enumerate(solids):
        for j in range(i):
            b = solids[j]
            if (a[0] == "Pipes") == (b[0] == "Pipes") and not ground(a) and not ground(b) and near(a[2], b[2], 0.15):
                root[find(i)] = find(j)
    for i, (_, ob, _) in enumerate(solids):
        ob["part"], ob["group"] = i, find(i)
    n = len(solids)
    for c in FLAT:
        for ob in bpy.data.collections[c].objects:
            v = world_mesh(ob, deps)[0]
            if not v:
                continue
            lo, hi = box_of(v)
            on = [(math.prod(h - l for l, h in zip(*s[2])), i) for i, s in enumerate(solids)
                  if all(s[2][0][k] - 0.06 < lo[k] and hi[k] < s[2][1][k] + 0.06 for k in range(3))]
            if on:
                ob["part"] = min(on)[1]
                ob["group"] = solids[ob["part"]][1]["group"]
            else:                                              # lettering on the floor
                ob["part"] = ob["group"] = n
                n += 1

def export(glb):
    deps = bpy.context.evaluated_depsgraph_get()
    solids, sorted_ = [], []
    for c in SOLID:
        for ob in bpy.data.collections[c].objects:
            v, f, t = world_mesh(ob, deps)
            lo, hi = box_of(v)
            solids.append((lo, hi, v, f, t, BVHTree.FromPolygons(v, t)))
            sorted_.append((c, ob, (lo, hi)))
    sort_parts(sorted_, deps)

    # where solids run into each other
    mv = {}
    for i, (lo, hi, v, _, t, tree) in enumerate(solids):
        for lo2, hi2, v2, _, t2, tree2 in solids[i + 1:]:
            if all(lo[k] < hi2[k] and lo2[k] < hi[k] for k in range(3)):
                for a, b in tree.overlap(tree2):
                    s = meet([v[k] for k in t[a]], [v2[k] for k in t2[b]])
                    if s:
                        mv.setdefault(i, []).extend(s)
    for i, v in mv.items():
        ob = new_object("Meeting lines %d" % i, v, [(k, k + 1) for k in range(0, len(v), 2)], [], None, "Pipes")
        ob["part"], ob["group"] = sorted_[i][1]["part"], sorted_[i][1]["group"]

    # hard edges by angle alone: the drawing left one edge of each box soft, on the side it never showed
    for c in SOLID:
        for ob in bpy.data.collections[c].objects:
            if not ob.data.polygons:
                continue
            ob.data.shade_smooth()
            ob.data.set_sharp_from_angle(angle=math.radians(35))

    numbers = [ob for ob in bpy.data.objects if ob.name.startswith("Balloon rim ")]
    for ob in numbers:
        at = bpy.data.objects.new("Number " + ob.name.split()[-1], None)
        at.location = sum((ob.matrix_world @ v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        bpy.data.collections["Labels"].objects.link(at)

    def srgb(c):
        return "#" + "".join("%02X" % round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)) for v in c[:3])
    for m in bpy.data.materials:
        if m.is_grease_pencil or not m.node_tree:
            continue
        nodes = m.node_tree.nodes
        ramp = next((n for n in nodes if n.type == "VALTORGB"), None)
        em = next((n for n in nodes if n.type == "EMISSION"), None)
        if not em:
            continue
        tones = [tuple(e.color) for e in ramp.color_ramp.elements][::-1] if ramp else [tuple(em.inputs[0].default_value)]
        m["tones"] = " ".join(srgb(t) for t in tones)          # lit, mid, dark; or one flat ink
        nodes.clear()
        pr, out = nodes.new("ShaderNodeBsdfPrincipled"), nodes.new("ShaderNodeOutputMaterial")
        pr.inputs["Base Color"].default_value = tones[0]
        pr.inputs["Roughness"].default_value = 1.0
        m.node_tree.links.new(pr.outputs[0], out.inputs[0])

    bpy.ops.object.select_all(action="DESELECT")
    for c in SOLID + FLAT:
        for ob in bpy.data.collections[c].objects:
            ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, use_mesh_edges=True, export_extras=True,
                              export_apply=True, export_animations=False, export_texcoords=False, export_cameras=False,
                              export_lights=False, export_yup=True)
    print("EXPORT glb", os.path.getsize(glb), "solids", len(solids), "groups", len({s[1]["group"] for s in sorted_}), "meeting lines", sum(map(len, mv.values())) // 2)

def pack():
    b64 = lambda b: base64.b64encode(b).decode()
    page = open(os.path.join(HERE, "viewer.html"), encoding="utf-8").read()
    parts = {"{{font:%s}}" % f: b64(open(os.path.join(HERE, "fonts", f + ".woff2"), "rb").read()) for f in ("title", "text", "strong")}
    for name in SCENES:
        parts["{{glb:%s}}" % name] = b64(gzip.compress(open(glb_path(name), "rb").read(), 9, mtime=0))
    for tag, data in parts.items():
        assert page.count(tag) == 1, tag
        page = page.replace(tag, data)
    open(PAGE, "w", encoding="utf-8").write(page)
    print("EXPORT page", os.path.getsize(PAGE))

if "--page-only" not in sys.argv:
    export(glb_path(os.path.splitext(os.path.basename(bpy.data.filepath))[0]))
missing = [name for name in SCENES if not os.path.exists(glb_path(name))]
if missing:
    print("EXPORT page not built yet: export", " and ".join(name + ".blend" for name in missing), "too")
else:
    pack()
