"""Export sato-backend.blend as a .glb, then pack it into one self-contained WebGL page.

    blender --background sato-backend.blend --python webgl/export_glb.py [-- --page-only]

Run from the top of the repo. Writes sato-backend.glb and index.html there, using viewer.html and fonts/ beside this file.
--page-only rebuilds index.html from the last .glb, for changes to viewer.html alone.
The .blend is changed in memory only, never saved. What the .glb gains over the .blend:
  - plain materials any viewer can read, with the three toon tones kept in each material's extras
  - labels on the backs of boxes, so they read from both sides
  - a "Meeting lines" object: the lines where solids run into each other
"""
import base64, gzip, math, os, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri

HERE = os.path.dirname(os.path.abspath(__file__))
GLB, PAGE = (os.path.join(HERE, "..", f) for f in ("sato-backend.glb", "index.html"))
SOLID = ["Nodes", "Vanes", "Agents", "Pipes", "Apps and outside services"]
FLAT = ["Ink details", "Labels"]
scene = bpy.context.scene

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

def export():
    deps = bpy.context.evaluated_depsgraph_get()
    solids = []
    for c in SOLID:
        for ob in bpy.data.collections[c].objects:
            v, f, t = world_mesh(ob, deps)
            lo, hi = (Vector([g(q[k] for q in v) for k in range(3)]) for g in (min, max))
            solids.append((lo, hi, v, f, t, BVHTree.FromPolygons(v, t)))

    # where solids run into each other
    mv = []
    for i, (lo, hi, v, _, t, tree) in enumerate(solids):
        for lo2, hi2, v2, _, t2, tree2 in solids[i + 1:]:
            if all(lo[k] < hi2[k] and lo2[k] < hi[k] for k in range(3)):
                for a, b in tree.overlap(tree2):
                    s = meet([v[k] for k in t[a]], [v2[k] for k in t2[b]])
                    if s:
                        mv += s
    new_object("Meeting lines", mv, [(k, k + 1) for k in range(0, len(mv), 2)], [], None, "Pipes")

    # a label on the front of a box also goes on its back
    boxes, backs = [(s[0], s[1]) for s in solids if len(s[2]) == 8 and len(s[3]) == 6], 0
    for ob in list(bpy.data.collections["Labels"].objects):
        v, f, _ = world_mesh(ob, deps)
        if not v or max(q.y for q in v) - min(q.y for q in v) > 1e-4:
            continue
        x0, x1, z0, z1 = min(q.x for q in v), max(q.x for q in v), min(q.z for q in v), max(q.z for q in v)
        for lo, hi in boxes:
            if 0 < lo.y - v[0].y < 0.03 and lo.x <= x0 and x1 <= hi.x and lo.z <= z0 and z1 <= hi.z:
                new_object(ob.name + " (back)", [(lo.x + hi.x - q.x, lo.y + hi.y - q.y, q.z) for q in v], [], f, ob.material_slots[0].material, "Labels")
                backs += 1
                break

    # hard edges by angle alone: the drawing left one edge of each box soft, on the side it never showed
    for c in SOLID:
        for ob in bpy.data.collections[c].objects:
            ob.data.shade_smooth()
            ob.data.set_sharp_from_angle(angle=math.radians(35))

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
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", use_selection=True, use_mesh_edges=True, export_extras=True,
                              export_apply=True, export_animations=False, export_texcoords=False, export_cameras=False,
                              export_lights=False, export_yup=True)
    print("EXPORT glb", os.path.getsize(GLB), "solids", len(solids), "meeting lines", len(mv) // 2, "back labels", backs)

def pack():
    b64 = lambda b: base64.b64encode(b).decode()
    page = open(os.path.join(HERE, "viewer.html"), encoding="utf-8").read()
    parts = {"{{font:%s}}" % f: b64(open(os.path.join(HERE, "fonts", f + ".woff2"), "rb").read()) for f in ("title", "text", "strong")}
    parts["{{glb}}"] = b64(gzip.compress(open(GLB, "rb").read(), 9, mtime=0))
    for tag, data in parts.items():
        assert page.count(tag) == 1, tag
        page = page.replace(tag, data)
    open(PAGE, "w", encoding="utf-8").write(page)
    print("EXPORT page", os.path.getsize(PAGE))

if "--page-only" not in sys.argv:
    export()
if os.path.exists(os.path.join(HERE, "viewer.html")):
    pack()
