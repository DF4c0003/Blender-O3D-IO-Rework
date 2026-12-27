# ==============================================================================
#  DirectX text .x mesh importer for Blender-O3D-IO-Public
#  SPDX-License-Identifier: GPL-3.0-or-later
# ==============================================================================

"""Turn parsed OMSI .x meshes into Blender objects.

The geometry parser lives in :mod:`o3d_io.x_format` and has no Blender
dependency.  This module handles coordinate conversion, winding, UVs, split
normals and vertex-group skin weights.  Material slots are created by
``io_o3d_import.generate_materials`` so the normal model.cfg material settings
keep working for .x-based models too.
"""

import math
import os

import bpy
from mathutils import Matrix

from . import x_format


def log(*args):
    print("[O3D_X_Import]", *args)


# OMSI's .x files use the same coordinate system as O3D.  Swapping Y/Z is the
# same conversion the O3D importer applies (OMSI Y-up -> Blender Z-up).
_AXIS_SWAP = Matrix((
    (1.0, 0.0, 0.0, 0.0),
    (0.0, 0.0, 1.0, 0.0),
    (0.0, 1.0, 0.0, 0.0),
    (0.0, 0.0, 0.0, 1.0),
))


def _normalized(vector):
    length = math.sqrt(vector[0] * vector[0] + vector[1] * vector[1] + vector[2] * vector[2])
    if length <= 1e-20:
        return (0.0, 0.0, 0.0)
    return (vector[0] / length, vector[1] / length, vector[2] / length)


def _material_tuples(mesh_data):
    """Return material tuples in the shape expected by generate_materials."""
    mats = []
    for mat in mesh_data.get("materials", []):
        mats.append((
            tuple(mat.get("face_color", (1.0, 1.0, 1.0, 1.0))),
            tuple(mat.get("specular", (0.0, 0.0, 0.0))),
            tuple(mat.get("emissive", (0.0, 0.0, 0.0))),
            mat.get("power", 1.0),
            mat.get("texture", "") or "",
        ))
    indices = mesh_data.get("material_indices") or []
    highest = max(indices) if indices else 0
    needed = max(len(mats), int(mesh_data.get("declared_materials", 0) or 0), highest + 1)
    # Keep a defensive cap so malformed files cannot allocate huge material
    # lists.  Real OMSI meshes have only a handful of materials.
    needed = min(max(needed, 1), 10000)
    while len(mats) < needed:
        mats.append(((0.8, 0.8, 0.8, 1.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 0.0, ""))
    return mats


def _face_material_indices(mesh_data):
    """Expand/normalise MeshMaterialList face indexes to one per face."""
    faces = mesh_data["faces"]
    material_count = len(_material_tuples(mesh_data))
    indices = mesh_data.get("material_indices") or []
    if not indices:
        indices = [0] * len(faces)
    elif len(indices) == 1 and len(faces) > 1:
        # DirectX's MeshMaterialList spec says a single index applies to all
        # faces (some exporters also write a full-length list anyway).
        indices = indices * len(faces)
    elif len(indices) < len(faces):
        indices = list(indices) + [indices[-1]] * (len(faces) - len(indices))
    return [max(0, min(int(i), material_count - 1)) for i in indices[:len(faces)]]


def _object_name(filepath, mesh_data, index, total):
    stem = os.path.splitext(os.path.basename(filepath))[0]
    if total == 1:
        return stem
    part = mesh_data.get("name") or mesh_data.get("frame_name") or str(index + 1)
    # Blender identifiers are limited in length; avoid overly long names for
    # files with deeply nested frame names.
    return (stem + "_" + part)[:63]


def _build_object(filepath, mesh_data, index, total):
    """Create a Blender mesh/object for a single parsed .x Mesh block."""
    vertices = mesh_data["vertices"]
    faces = mesh_data["faces"]

    # _AXIS_SWAP (Y<->Z) is a reflection.  Reverse the winding so the faces
    # remain front-facing after the coordinate conversion.
    draw_faces = [tuple(reversed(face)) for face in faces]
    name = _object_name(filepath, mesh_data, index, total)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], draw_faces)
    mesh.update()

    # --- UVs -------------------------------------------------------------
    uvs = mesh_data.get("uvs")
    if uvs and len(uvs) >= len(vertices):
        if bpy.app.version < (2, 80):
            mesh.uv_textures.new("UV Map")
            uv_layer = mesh.uv_layers[0]
        else:
            uv_layer = mesh.uv_layers.new(name="UV Map")
        uv_data = uv_layer.data
        # The DirectX texture origin is top-left; Blender is bottom-left.
        for poly in mesh.polygons:
            for loop_index in poly.loop_indices:
                vertex_index = mesh.loops[loop_index].vertex_index
                u, v = uvs[vertex_index]
                uv_data[loop_index].uv = (u, 1.0 - v)

    # --- Split normals ---------------------------------------------------
    normals = mesh_data.get("normals")
    face_normals = mesh_data.get("face_normals")
    if (normals and face_normals and len(face_normals) == len(faces)
            and all(len(a) == len(b) for a, b in zip(face_normals, faces))):
        loop_normals = []
        for normal_face in face_normals:
            for normal_index in reversed(normal_face):
                if 0 <= normal_index < len(normals):
                    loop_normals.append(_normalized(normals[normal_index]))
                else:
                    loop_normals.append((0.0, 0.0, 0.0))
        if len(loop_normals) == len(mesh.loops):
            # Flat-shaded polygons ignore explicit MeshNormals; mark the mesh
            # smooth so the imported per-corner normals actually take effect.
            mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
            # On Blender 2.8-3.x custom normals need auto smooth enabled to
            # be respected.  Blender 4.1+ removed the property entirely.
            if hasattr(mesh, "use_auto_smooth"):
                mesh.use_auto_smooth = True
            if hasattr(mesh, "create_normals_split"):
                mesh.create_normals_split()
            mesh.normals_split_custom_set(loop_normals)
            mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    world_matrix = Matrix(mesh_data.get("world", x_format._IDENTITY))
    if bpy.app.version < (2, 80):
        obj.matrix_world = _AXIS_SWAP * world_matrix
    else:
        obj.matrix_world = _AXIS_SWAP @ world_matrix
    obj["x_source"] = filepath
    obj["x_frame"] = mesh_data.get("frame_name", "")
    obj["x_mesh"] = mesh_data.get("name", "")
    return obj


def create_x_objects(filepath, collection):
    """Parse ``filepath`` and return material/skin records for its meshes.

    Each record is ``{"object", "materials", "material_indices",
    "skin_weights"}``.  The caller creates the Blender materials using the
    normal model.cfg-aware material generator and appends them to the mesh.
    Objects are linked into ``collection`` here.
    """
    mesh_list = x_format.parse_x_file(filepath)
    records = []
    for index, mesh_data in enumerate(mesh_list):
        if not mesh_data["faces"]:
            continue
        obj = _build_object(filepath, mesh_data, index, len(mesh_list))
        collection.objects.link(obj)
        records.append({
            "object": obj,
            "materials": _material_tuples(mesh_data),
            "material_indices": _face_material_indices(mesh_data),
            "skin_weights": mesh_data.get("skin_weights", []),
        })
    return records


def assign_skin_weights(obj, skin_weights):
    """Create plain vertex groups from .x SkinWeights records.

    The add-on's O3D importer also stores skin influences as vertex groups
    (without creating an armature), so followed the same convention.
    """
    for skin in skin_weights:
        group_name = skin.get("name") or "x_skin"
        group = obj.vertex_groups.get(group_name) or obj.vertex_groups.new(name=group_name)
        indices = skin.get("indices", [])
        weights = skin.get("weights", [])
        vertex_count = len(obj.data.vertices)
        for vertex_index, weight in zip(indices, weights):
            if 0 <= vertex_index < vertex_count:
                try:
                    group.add([vertex_index], float(weight), 'REPLACE')
                except (TypeError, ValueError):
                    pass
