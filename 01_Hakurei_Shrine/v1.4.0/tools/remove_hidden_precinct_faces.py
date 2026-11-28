"""Remove redundant faces from the packed architectural modules before assembly."""

import argparse
from collections import Counter
import json
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

MODULES = (
    "M01_MainHall", "M02_Shamusho", "M03_Myojin_Torii", "M04_Chozuya",
    "M05_Ema_Rack", "M05_Noticeboard", "M09_Hokora", "M09_Stone_Well",
    "M09_Pond_Bridge", "M10_Stairs_Paths_Fences", "M13_Shrine_Connector_Honden",
)
ROOF_DECK = "05_Roof_Irimoya_Karahafu"
ROOF_ATTACHMENTS = {"05b_Continuous_Kawara", "05c_Roof_Trim_And_Rafters",
                    "09_Precision_Arch_Details", "11_Cedar_Roof_Joint_Closure"}
ENCLOSURE_MARGIN = 0.001
ROOF_MARGIN = 0.002


def connected_components(vertices):
    remaining = set(vertices)
    while remaining:
        seed = remaining.pop()
        island = [seed]
        for vert in island:
            for edge in vert.link_edges:
                neighbor = edge.other_vert(vert)
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    island.append(neighbor)
        yield island


def opaque_material(material):
    if material is None or not material.use_nodes:
        return False
    output = next((node for node in material.node_tree.nodes
                   if node.type == "OUTPUT_MATERIAL" and node.is_active_output), None)
    if output is None or not output.inputs["Surface"].is_linked:
        return False
    shader = output.inputs["Surface"].links[0].from_node
    if shader.type != "BSDF_PRINCIPLED":
        return False
    alpha = shader.inputs["Alpha"]
    transmission = shader.inputs["Transmission Weight"]
    return (not alpha.is_linked and alpha.default_value == 1.0
            and not transmission.is_linked and transmission.default_value == 0.0)


class Geometry:
    def __init__(self, obj):
        self.mesh = obj.data
        self.mesh.calc_loop_triangles()
        self.faces = self.mesh.polygons
        self.verts = np.empty(len(self.mesh.vertices) * 3, dtype=np.float32)
        self.mesh.vertices.foreach_get("co", self.verts)
        self.verts = self.verts.reshape(-1, 3).astype(np.float64)
        matrix = np.asarray(obj.matrix_world, dtype=np.float64)
        self.world = self.verts @ matrix[:3, :3].T + matrix[:3, 3]
        self.tris = np.empty(len(self.mesh.loop_triangles) * 3, dtype=np.int32)
        self.mesh.loop_triangles.foreach_get("vertices", self.tris)
        self.tris = self.tris.reshape(-1, 3)
        self.tri_poly = np.empty(len(self.tris), dtype=np.int32)
        self.mesh.loop_triangles.foreach_get("polygon_index", self.tri_poly)
        self.tri_counts = np.bincount(self.tri_poly, minlength=len(self.faces))
        v = self.verts[self.tris]
        triangles_cross = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        self.nonzero = np.any(triangles_cross != 0.0, axis=1)
        alive = np.bincount(self.tri_poly[self.nonzero], minlength=len(self.faces))
        self.degenerate = set(np.flatnonzero((alive == 0) & (self.tri_counts > 0)).tolist())
        self.corners = [tuple(p.vertices) for p in self.faces]
        self.bounds_low = np.asarray([self.world[list(p)].min(axis=0) for p in self.corners])
        self.bounds_high = np.asarray([self.world[list(p)].max(axis=0) for p in self.corners])
        self.opaque = np.asarray([opaque_material(m) for m in self.mesh.materials], dtype=bool)
        self.opaque_faces = np.asarray([self.opaque[p.material_index] if p.material_index < len(self.opaque) else False
                                       for p in self.faces], dtype=bool)
        data = np.empty(len(self.mesh.loops) * 3, dtype=np.float32)
        self.mesh.corner_normals.foreach_get("vector", data)
        self.corner_normals = data.reshape(-1, 3)

    def triangles(self, ids):
        return int(self.tri_counts[list(ids)].sum())


def duplicate_faces(geo):
    uv_sets = []
    for layer in geo.mesh.uv_layers:
        uv = np.empty(len(geo.mesh.loops) * 2, dtype=np.float32)
        layer.uv.foreach_get("vector", uv)
        uv_sets.append(uv.reshape(-1, 2))

    signatures = set()
    duplicate = set()
    for p in geo.faces:
        if not geo.opaque_faces[p.index] or p.index in geo.degenerate:
            continue
        corners = tuple(
            (*geo.verts[v], *geo.corner_normals[i], *(value for uv in uv_sets for value in uv[i]))
            for i, v in zip(p.loop_indices, geo.corners[p.index])
        )
        first = min(range(len(corners)), key=corners.__getitem__)
        # Keep the winding as well as coordinates, material, normals and UVs.
        signature = (p.material_index, corners[first:] + corners[:first])
        if signature in signatures:
            duplicate.add(p.index)
        else:
            signatures.add(signature)
    return duplicate


def closed_components(geo, min_faces=4, max_faces=None):
    bm = bmesh.new()
    bm.from_mesh(geo.mesh)
    bm.verts.index_update()
    bm.faces.index_update()
    for verts in connected_components(bm.verts):
        if len(verts) < 4:
            continue
        faces = {f for v in verts for f in v.link_faces}
        if len(faces) < min_faces or (max_faces is not None and len(faces) > max_faces):
            continue
        face_ids = {f.index for f in faces}
        if not all(geo.opaque_faces[i] for i in face_ids):
            continue
        if any(not e.is_manifold or not e.is_contiguous for v in verts for e in v.link_edges):
            continue
        yield face_ids, [v.index for v in verts]
    bm.free()


def strictly_within_bounds(geo, low, high, margin):
    return np.all((geo.bounds_low > low + margin) & (geo.bounds_high < high - margin), axis=1)


def enclosed_in_convex_island(geo):
    """Prove containment of the entire polygon in one opaque, closed convex solid."""
    hidden = np.zeros(len(geo.faces), dtype=bool)
    for faces, verts in closed_components(geo, max_faces=110):
        points = geo.world[verts]
        low, high = points.min(axis=0), points.max(axis=0)
        if np.any(high - low <= 2 * ENCLOSURE_MARGIN):
            continue
        candidates = strictly_within_bounds(geo, low, high, ENCLOSURE_MARGIN) & geo.opaque_faces & ~hidden
        candidates[list(faces)] = False
        ids = np.flatnonzero(candidates)
        if not len(ids):
            continue
        in_component = np.isin(geo.tri_poly, list(faces))
        tri = geo.world[geo.tris[in_component]]
        normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        length = np.linalg.norm(normal, axis=1)
        if np.any(length <= 1e-12):
            continue
        normal /= length[:, None]
        offsets = np.einsum("ij,ij->i", tri[:, 0], normal)
        center = points.mean(axis=0)
        if np.mean(center @ normal.T - offsets) > 0:
            normal = -normal
            offsets = -offsets
        if np.max(points @ normal.T - offsets) > 0.000004:
            continue
        target_vertices = list({v for i in ids for v in geo.corners[i]})
        distances = geo.world[target_vertices] @ normal.T - offsets
        within = {v for v, inside in zip(target_vertices, np.all(distances < -ENCLOSURE_MARGIN, axis=1)) if inside}
        for i in ids:
            hidden[i] = all(v in within for v in geo.corners[i])
    return set(np.flatnonzero(hidden).tolist())


def roof_slabs(deck):
    """Keep the watertight sheet components as occluders throughout the pass."""
    for faces, verts in closed_components(deck, min_faces=50):
        tri_ids = np.isin(deck.tri_poly, list(faces))
        assert np.all(deck.nonzero[tri_ids])
        points = deck.world[verts]
        yield (BVHTree.FromPolygons(deck.world.tolist(), deck.tris[tri_ids].tolist(),
                                    all_triangles=True, epsilon=0.00025),
               points.min(axis=0), points.max(axis=0))


def enclosed_in_roof(geo, solids):
    """Check a closed deck's upper and lower skin and reject any boundary crossings."""
    valid = geo.nonzero
    tri_poly = geo.tri_poly[valid]
    tri_tree = BVHTree.FromPolygons(geo.world.tolist(), geo.tris[valid].tolist(),
                                   all_triangles=True, epsilon=0.00025)
    hidden = set()
    for slab, low, high in solids:
        crossing = {int(tri_poly[i]) for _, i in slab.overlap(tri_tree)}
        candidates = strictly_within_bounds(geo, low, high, ROOF_MARGIN) & geo.opaque_faces
        candidates[list(crossing | hidden)] = False
        approved = {}
        for i in np.flatnonzero(candidates):
            for v in geo.corners[i]:
                if v in approved:
                    continue
                x, y, z = geo.world[v]
                bottom, *_ = slab.ray_cast((x, y, low[2] - 0.1), (0, 0, 1))
                top, *_ = slab.ray_cast((x, y, high[2] + 0.1), (0, 0, -1))
                approved[v] = (bottom is not None and top is not None
                               and bottom.z + ROOF_MARGIN < z < top.z - ROOF_MARGIN)
            if all(approved[v] for v in geo.corners[i]):
                hidden.add(int(i))
    return hidden


def erase_faces(geo, remove):
    mesh = geo.mesh
    original_faces = len(mesh.polygons)
    keep_normals = mesh.has_custom_normals or any(p.use_smooth for p in mesh.polygons)
    temporary = "_precinct_corner_before_cleanup"
    if keep_normals:
        ids = mesh.attributes.new(temporary, "INT", "CORNER")
        ids.data.foreach_set("value", np.arange(len(mesh.loops), dtype=np.int32))
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in sorted(remove)], context="FACES")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    if len(mesh.polygons) != original_faces - len(remove):
        raise RuntimeError(f"Unexpected surviving polygon count in {mesh.name}.")
    if keep_normals:
        attr = mesh.attributes[temporary]
        selection = np.empty(len(mesh.loops), dtype=np.int32)
        attr.data.foreach_get("value", selection)
        mesh.attributes.remove(attr)
        mesh.normals_split_custom_set(geo.corner_normals[selection].tolist())
    mesh.calc_loop_triangles()
    assert len(geo.tris) - len(mesh.loop_triangles) == geo.triangles(remove)


def cleanup_module(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    bpy.context.view_layer.update()
    deck = bpy.context.scene.objects.get(ROOF_DECK)
    slabs = tuple(roof_slabs(Geometry(deck))) if deck is not None else ()
    if deck is not None and len(slabs) != 4:
        raise RuntimeError(f"Expected four closed main hall roof shells, found {len(slabs)}.")
    results = {}
    seen = set()
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH" or obj.name == ROOF_DECK or not obj.data.polygons:
            continue
        if obj.data in seen or obj.modifiers or obj.data.shape_keys:
            continue
        if not all(opaque_material(m) for m in obj.data.materials):
            continue
        seen.add(obj.data)
        geo = Geometry(obj)
        degenerate = geo.degenerate
        duplicate = duplicate_faces(geo)
        convex = enclosed_in_convex_island(geo) - degenerate - duplicate
        roof = enclosed_in_roof(geo, slabs) - degenerate - duplicate - convex if obj.name in ROOF_ATTACHMENTS else set()
        remove = degenerate | duplicate | convex | roof
        if not remove:
            continue
        counts = {key: geo.triangles(ids) for key, ids in (("zero_area", degenerate), ("exact_duplicate", duplicate),
                                                         ("inside_opaque_solid", convex), ("inside_roof_shell", roof))}
        erase_faces(geo, remove)
        results[obj.name] = counts
        print(f"  {obj.name}: {sum(counts.values()):,} tris removed {counts}", flush=True)
    if results:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(path))
        bpy.ops.export_scene.gltf(filepath=str(path.with_suffix(".glb")), export_format="GLB",
                                  export_materials="EXPORT", export_yup=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules_dir", type=Path, help="Directory containing the packed .blend modules to update.")
    parser.add_argument("--report", type=Path, default=Path("hidden_faces_report.json"), help="Output JSON path.")
    args = parser.parse_args()
    paths = {}
    for name in MODULES:
        matches = list(args.modules_dir.rglob(f"{name}.blend"))
        if len(matches) != 1:
            parser.error(f"Expected exactly one {name}.blend under {args.modules_dir}; found {len(matches)}.")
        paths[name] = matches[0]

    results = {}
    totals = Counter()
    for name, path in paths.items():
        print(f"=== {name} ===", flush=True)
        changes = cleanup_module(path)
        if changes:
            results[name] = changes
            for counts in changes.values():
                totals.update(counts)
    report = {"unique_triangles_removed": sum(totals.values()), "by_rule": dict(totals), "modules": results}
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(report["by_rule"], flush=True)


if __name__ == "__main__":
    main()
