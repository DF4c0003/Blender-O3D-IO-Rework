# ==============================================================================
#  Copyright (c) 2022 Thomas Mathieson.
# ==============================================================================
import math
import time
from math import radians

import numpy as np

import bpy
import os

if not (bpy.app.version[0] < 3 and bpy.app.version[1] < 80):
    # from bpy_extras import node_shader_utils
    from . import o3d_node_shader_utils
from . import o3dconvert

# from . import log
from mathutils import Matrix, Vector
from .o3d_cfg_parser import read_cfg, set_id_cfg_data
from .blender_texture_io import load_texture_into_new_slot, load_image


def log(*args):
    print("[O3D_Import]", *args)


def do_import(filepath, context, import_x, override_text_encoding, hide_lods):
    """
    Imports the selected CFG/SCO/O3D file
    :param override_text_encoding: the text encoding to use to read the file instead of utf8/cp1252
    :param import_x: whether to attempt to import referenced .x files
    :param hide_lods: whether additional LODs should be hidden by default
    :param filepath: the path to the file to import
    :param context: blender context
    :return: success message
    """
    obj_root = os.path.dirname(filepath)
    start_time = time.time()
    if filepath[-3:] == "o3d" or filepath[-3:] == "rdy":
        cfg_data = {
            -1: {
                "meshes": {
                    filepath: {
                        "path": filepath,
                    }
                }
            }
        }
    else:
        (cfg_data, obj_root) = read_cfg(filepath, override_text_encoding)

    files = [(cfg_data[lod]["meshes"][mesh]["path"], mesh, lod) for lod in cfg_data for mesh in cfg_data[lod]["meshes"]]
    bpy.context.window_manager.progress_begin(0, len(files))

    highest_lod = sorted(cfg_data.keys(), reverse=True)[0]

    # Iterate through the selected files
    blender_objs = []
    mat_counter = 0
    for index, current_file in enumerate(files):
        # Generate full path to file
        path_to_file = current_file[0]
        bpy.context.window_manager.progress_update(index)

        if path_to_file.lower().endswith(".x"):
            if not import_x:
                continue

            # DirectX text .x support is bundled with this build (o3d_io/x_format.py
            # and o3d_io/x_import.py).  No external add-on is required anymore.
            try:
                from . import x_import

                cfg_mats = cfg_data[current_file[2]]["meshes"][current_file[1]].get("matls", {})
                lod = current_file[2]
                legacy_ui = bpy.app.version < (2, 80)
                if legacy_ui:
                    # Blender 2.79 has no collections/view layers.  Passing the
                    # Scene works with x_import's ``collection.objects.link``.
                    x_collection = context.scene
                elif lod == -1:
                    x_collection = context.view_layer.active_layer_collection.collection
                else:
                    collection_name = "LOD_{0}".format(lod)
                    if collection_name not in bpy.data.collections:
                        x_collection = bpy.data.collections.new(collection_name)
                        bpy.context.scene.collection.children.link(x_collection)
                    else:
                        x_collection = bpy.data.collections[collection_name]

                records = x_import.create_x_objects(path_to_file, x_collection)
                for record in records:
                    obj = record["object"]
                    mat_counter = generate_materials(cfg_mats, filepath, mat_counter, record["materials"],
                                                     obj.data, obj_root, path_to_file)
                    for polygon, material_index in zip(obj.data.polygons, record["material_indices"]):
                        polygon.material_index = material_index
                    # Some OMSI .x models have mixed or inconsistent triangle
                    # winding.  With Blender's backface culling enabled those
                    # faces vanish and the model appears to be see-through.
                    # Keep X-imported materials double-sided; don't alter the
                    # materials of the O3D importer.
                    # Blender 2.79's classic material is double-sided by
                    # default and has no use_backface_culling property.
                    if not legacy_ui:
                        for material in obj.data.materials:
                            if material is not None:
                                material.use_backface_culling = False
                    obj.data.update()
                    x_import.assign_skin_weights(obj, record["skin_weights"])
                    if legacy_ui and lod != -1:
                        group_name = "LOD_{0}".format(lod)
                        group = bpy.data.groups.get(group_name)
                        if group is None:
                            group = bpy.data.groups.new(group_name)
                        group.objects.link(obj)
                    if hide_lods and lod != highest_lod:
                        if legacy_ui:
                            obj.hide = True
                        else:
                            obj.hide_set(True)
                        obj.hide_render = True
                    blender_objs.append(obj)
                log("[{0:.2f}%] Loaded .x {1}: {2} mesh(es)".format(
                    (index + 1) / len(files) * 100, path_to_file, len(records)))
                if not records:
                    log("WARNING: {0} contained no usable .x meshes!".format(path_to_file))
                continue
            except Exception as exc:
                import traceback
                traceback.print_exc()
                log("WARNING: {0} was not imported ({1}: {2})!".format(path_to_file, type(exc).__name__, exc))
                continue

        # Load mesh
        with open(path_to_file, "rb") as f:
            o3d_bytes = f.read()
        log("[{0:.2f}%] Loading {1}...".format((index + 1) / len(files) * 100, path_to_file))
        o3d = o3dconvert.import_o3d(o3d_bytes)
        verts = o3d[1]
        edges = []
        faces = o3d[2]
        mesh = bpy.data.meshes.new(name=path_to_file[len(obj_root):-4])

        vertex_pos = [x[0] for x in verts]
        normals = [x[1] for x in verts]  # [(x[1][0], x[1][2], x[1][1]) for x in verts]
        uvs = [(x[2][0], 1 - x[2][1]) for x in verts]
        face_list = [x[0] for x in faces]
        matl_ids = [x[1] for x in faces]
        materials = o3d[3]

        mesh.from_pydata(vertex_pos, edges, face_list)
        if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
            mesh.uv_textures.new("UV Map")
        else:
            mesh.uv_layers.new(name="UV Map")

        axis_conversion_matrix = Matrix((
            (1,  0,  0,  0),
            (0,  0,  1,  0),
            (0,  1,  0,  0),
            (0,  0,  0,  1)
        ))
        o3d_transform_matrix = Matrix(o3d[5])
        if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
            mesh_matrix = o3d_transform_matrix.inverted()
            o3d_transform_matrix = axis_conversion_matrix * o3d_transform_matrix
        else:
            mesh_matrix = o3d_transform_matrix.inverted()
            o3d_transform_matrix = axis_conversion_matrix @ o3d_transform_matrix

        mesh.create_normals_split()
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.normals_split_custom_set_from_vertices(normals)

        if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
            mesh.update(calc_tessface=True)
        else:
            mesh.update()

        mesh.transform(mesh_matrix)
        if mesh_matrix.is_negative:
            mesh.flip_normals()

        for face in mesh.polygons:
            for vert_idx, loop_idx in zip(face.vertices, face.loop_indices):
                mesh.uv_layers[0].data[loop_idx].uv = uvs[vert_idx]

        # Create object
        blender_obj = None
        if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
            blender_obj = bpy.data.objects.new(path_to_file[len(obj_root):-4], mesh)
            blender_obj["export_path"] = path_to_file[len(obj_root):]
            blender_objs.append(blender_obj)
            scene = bpy.context.scene
            scene.objects.link(blender_obj)
            # For objects with LODs (ie: lod != default value of -1) add them to a new group
            if current_file[2] != -1:
                group = bpy.data.groups.new("LOD_{0}".format(current_file[2]))
                group.objects.link(blender_obj)

            if hide_lods and current_file[2] != highest_lod:
                # Check this works in 2.79...
                blender_obj.hide = True
                blender_obj.hide_render = True
        else:
            blender_obj = bpy.data.objects.new(path_to_file[len(obj_root):-4], mesh)
            blender_obj["export_path"] = path_to_file[len(obj_root):]
            blender_objs.append(blender_obj)
            view_layer = context.view_layer
            # For objects with no LODs (ie: lod = default value of -1) add them to the current collection
            # Otherwise, create a new collection for the LOD
            if current_file[2] == -1:
                collection = view_layer.active_layer_collection.collection
            else:
                collection_name = "LOD_{0}".format(current_file[2])
                if collection_name not in bpy.data.collections:
                    collection = bpy.data.collections.new(collection_name)
                    bpy.context.scene.collection.children.link(collection)
                else:
                    collection = bpy.data.collections[collection_name]

            collection.objects.link(blender_obj)

            if hide_lods and current_file[2] != highest_lod:
                blender_obj.hide_set(True)
                blender_obj.hide_render = True

        # Transform object
        blender_obj.matrix_world = o3d_transform_matrix

        # Generate materials
        cfg_mats = cfg_data[current_file[2]]["meshes"][current_file[1]].get("matls", {})
        mat_counter = generate_materials(cfg_mats, filepath,
                                         mat_counter, materials, mesh, obj_root, path_to_file)

        # Populate remaining properties on the mesh
        set_id_cfg_data(bpy.data.meshes[mesh.name],
                        cfg_data[current_file[2]]["meshes"][current_file[1]].get("cfg_data", []))
        # for prop in cfg_data[current_file[2]]["meshes"][current_file[1]].items():
        #     if prop[0][0] == "[" and prop[0][-1] == "]":
        #         # This must be an unparsed property, therefore we add it to the custom properties of the mesh
        #         bpy.data.meshes[mesh.name][prop[0]] = prop[1]

        for ind, tri in enumerate(mesh.polygons):
            tri.material_index = matl_ids[ind]

        mesh.update()

        # Generate bones
        for bone in o3d[4]:
            blender_obj.vertex_groups.new(name=bone[0])
            for vert in bone[1]:
                blender_obj.vertex_groups[bone[0]].add([vert[0]], vert[1], "REPLACE")

        # Create lights
        interior_lights = cfg_data[current_file[2]]["meshes"][current_file[1]].get("interior_lights", {})
        for light_ind in interior_lights:
            light_cfg = interior_lights[light_ind]
            light_name = "::interior_light_{0}".format(light_ind)

            if bpy.app.version < (2, 80):
                light_data = bpy.data.lamps.new(name=light_name, type='POINT')
                light_data.distance = light_cfg["range"]
                light_data.energy = 0.04
                light_data.color = (light_cfg["red"], light_cfg["green"], light_cfg["blue"])
                light_data["variable"] = light_cfg["variable"]

                light_object = bpy.data.objects.new(name=light_name, object_data=light_data)

                scene = bpy.context.scene
                scene.objects.link(light_object)
            else:
                light_data = bpy.data.lights.new(name=light_name, type='POINT')
                light_data.energy = light_cfg["range"] * 10.0
                light_data.color = (light_cfg["red"], light_cfg["green"], light_cfg["blue"])
                light_data.shadow_soft_size = 0.02
                light_data["variable"] = light_cfg["variable"]

                light_object = bpy.data.objects.new(name=light_name, object_data=light_data)

                bpy.context.collection.objects.link(light_object)

            blender_objs.append(light_object)
            light_object.parent = blender_obj
            # Change light position
            light_object.location = (light_cfg["x_pos"], light_cfg["y_pos"], light_cfg["z_pos"])

        spotlights = cfg_data[current_file[2]]["meshes"][current_file[1]].get("spotlights", {})
        for light_ind in spotlights:
            light_cfg = spotlights[light_ind]
            light_name = "::spotlight_{0}".format(light_ind)

            if bpy.app.version < (2, 80):
                light_data = bpy.data.lamps.new(name=light_name, type='SPOT')
                light_data.distance = light_cfg["range"]
                light_data.energy = 0.04
                light_data.color = (light_cfg["col_r"], light_cfg["col_g"], light_cfg["col_b"])

                light_data.spot_size = math.radians(light_cfg["outer_angle"])
                light_data.spot_blend = light_cfg["inner_angle"] / light_cfg["outer_angle"]

                light_object = bpy.data.objects.new(name=light_name, object_data=light_data)

                scene = bpy.context.scene
                scene.objects.link(light_object)
            else:
                light_data = bpy.data.lights.new(name=light_name, type='SPOT')
                light_data.energy = light_cfg["range"] * 10.0
                light_data.color = (light_cfg["col_r"], light_cfg["col_g"], light_cfg["col_b"])
                light_data.shadow_soft_size = 0.02
                light_data.spot_size = math.radians(light_cfg["outer_angle"])
                light_data.spot_blend = light_cfg["inner_angle"] / light_cfg["outer_angle"]

                light_object = bpy.data.objects.new(name=light_name, object_data=light_data)

                bpy.context.collection.objects.link(light_object)

            blender_objs.append(light_object)
            light_object.parent = blender_obj

            # Change light position
            light_object.location = (light_cfg["x_pos"], light_cfg["y_pos"], light_cfg["z_pos"])

            v0 = Vector((0, 0, 1))
            v1 = Vector((light_cfg["x_fwd"], light_cfg["y_fwd"], -light_cfg["z_fwd"]))

            light_object.rotation_euler = v1.rotation_difference(v0).to_euler()

        # Create lens flares
        flares = cfg_data[current_file[2]]["meshes"][current_file[1]].get("light_flares", [])
        for flare_ind, flare in enumerate(flares):
            flare_name = "::light_enh{0}_{1}".format("" if flare["type"] == "[light_enh]" else "_2", flare_ind)
            flare_obj = bpy.data.objects.new(flare_name, None)
            if bpy.app.version < (2, 80):
                bpy.context.scene.objects.link(flare_obj)

                flare_obj.empty_draw_size = flare["size"]
                flare_obj.empty_draw_type = "IMAGE"
            else:
                bpy.context.collection.objects.link(flare_obj)

                flare_obj.empty_display_size = flare["size"]
                flare_obj.empty_display_type = "IMAGE"
                flare_obj.use_empty_image_alpha = True

            flare_obj.empty_image_offset = (-0.5, -0.5)
            flare_obj.color = (flare["col_r"], flare["col_g"], flare["col_b"], 0.5)
            flare_obj.parent = blender_obj
            flare_obj.location = (flare["x_pos"], flare["y_pos"], flare["z_pos"])
            flare_obj.rotation_euler = (-math.pi / 2, 0, 0)

            if "texture" in flare and flare["texture"] != "":
                tex_path = flare["texture"]
            else:
                tex_path = "licht.bmp"
            image = load_image(filepath, tex_path)
            flare_obj.data = image

            # Copy across all the parameters' blender can't render...
            flare_obj["type"] = flare["type"]
            if flare["type"] == "[light_enh_2]":
                flare_obj["forward_vector"] = (flare["x_fwd"], flare["y_fwd"], flare["z_fwd"])
                flare_obj["rotation_axis"] = (flare["x_rot"], flare["y_rot"], flare["z_rot"])
                flare_obj["omnidirectional"] = flare["omni"]
                flare_obj["rotating"] = flare["rotating"]
                flare_obj["max_brightness_angle"] = flare["max_brightness_angle"]
                flare_obj["min_brightness_angle"] = flare["min_brightness_angle"]
                flare_obj["cone_effect"] = flare["cone_effect"]
            flare_obj["brightness_var"] = flare["brightness_var"]
            flare_obj["brightness"] = flare["brightness"]
            flare_obj["z_offset"] = flare["z_offset"]
            flare_obj["effect"] = flare["effect"]
            flare_obj["ramp_time"] = flare["ramp_time"]

    # Populate remaining properties on the cfg
    if "cfg_data" in cfg_data[-1]:
        set_id_cfg_data(bpy.data.scenes[context.scene.name], cfg_data[-1]["cfg_data"])
    if "groups" in cfg_data[-1]:
        bpy.data.scenes[context.scene.name]["groups"] = cfg_data[-1]["groups"]
    if "friendlyname" in cfg_data[-1]:
        bpy.data.scenes[context.scene.name]["friendlyname"] = cfg_data[-1]["friendlyname"]

    bpy.ops.object.select_all(action='DESELECT')
    for x in blender_objs:
        if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
            x.select = True
        else:
            x.select_set(True)

    if len(files) == 0:
        log("WARNING: 0 models loaded! File:", filepath)

    log("Loaded {0} models in {1} seconds!".format(len(files), time.time() - start_time))
    return blender_objs


def generate_materials(cfg_materials, cfg_file_path, mat_counter, materials, mesh, obj_root, current_file_path):
    """
    Generates Blender materials for an o3d file.

    :param cfg_materials: the material dictionary for this particular mesh as defined in the model.cfg file
    :param cfg_file_path: the path to the model.cfg file
    :param mat_counter: the global material counter
    :param materials: the o3d material definition
    :param mesh: the Blender mesh to generate materials for
    :param obj_root: the mesh name and file extension
    :param current_file_path: the path to the current mesh
    :return: the new global material counter
    """

    # Create materials
    for matl in materials:
        # log(matl)
        diffuse_r = matl[0][0]
        diffuse_g = matl[0][1]
        diffuse_b = matl[0][2]
        diffuse_a = matl[0][3]
        spec_r = matl[1][0]
        spec_g = matl[1][1]
        spec_b = matl[1][2]
        emit_r = matl[2][0]
        emit_g = matl[2][0]
        emit_b = matl[2][0]
        spec_i = matl[3]
        spec_h = matl[3]
        # matls.append(())

        # if bpy.data.materials.get("{0}".format(matl[7])) is None:
        mat_blender = bpy.data.materials.new("{0}-{1}".format(matl[4], str(mat_counter)))
        if bpy.app.version < (2, 80):
            mat = mat_blender
            mat.diffuse_color = (diffuse_r, diffuse_g, diffuse_b)
            mat.specular_hardness = spec_h
            mat.specular_intensity = 1
            mat.specular_color = (spec_r, spec_g, spec_b)
            mat.emit = np.mean(np.array(matl[2]) / np.max((np.array(matl[0][:3]), np.repeat(0.0001, 3)), axis=0))
        else:
            mat_blender.use_nodes = True
            mat = o3d_node_shader_utils.PrincipledBSDFWrapper(mat_blender, is_readonly=False)
            mat.base_color = (diffuse_r, diffuse_g, diffuse_b)
            mat.specular = spec_r * 0
            mat.roughness = 1 - spec_h
            # TODO: Specular tint doesn't support colour, find a solution
            mat.specular_tint = 0  # (spec_r, spec_g, spec_b)

            mat_blender.use_backface_culling = True
            mat_blender.blend_method = "HASHED"
            mat_blender.shadow_method = "HASHED"

        # Load the diffuse texture and assign it to a new texture slot
        diff_tex = load_texture_into_new_slot(cfg_file_path, matl[4], mat)
        if diff_tex:
            if not (bpy.app.version[0] < 3 and bpy.app.version[1] < 80):
                mat.base_color_texture.image = diff_tex.texture.image

            # In some versions of Blender the colourspace isn't correctly detected, force it to sRGB for diffuse
            diff_tex.texture.image.colorspace_settings.name = 'sRGB'
            # Read the material config to see if we need to apply transparency
            key = matl[4].lower()
            if key not in cfg_materials:
                # .x materials sometimes store a relative texture path while
                # model.cfg lists only the basename (e.g.
                # "..\\texture\\foo.tga" versus "foo.tga").  Use the basename
                # for the cfg material lookup in that case; texture loading
                # already searches parent texture folders.
                basename_key = os.path.basename(key.replace("\\", "/"))
                if basename_key in cfg_materials:
                    key = basename_key
            # cfg_materials should always contain an entry for the key, but if no [matl] tag is defined it won't
            # have a "diffuse" item
            if key in cfg_materials and "diffuse" in cfg_materials[key]:
                if "alpha" in cfg_materials[key] and cfg_materials[key]["alpha"][0] > 0:
                    # Material uses alpha stored in diffuse texture alpha channel
                    if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
                        mat.use_transparency = True
                        diff_tex.use_map_alpha = True
                        diff_tex.alpha_factor = 1
                    else:
                        mat.alpha_texture.image = diff_tex.texture.image
                        if cfg_materials[key]["alpha"][0] == 1:
                            mat_blender.blend_method = "CLIP"
                            mat_blender.shadow_method = "CLIP"
                        else:
                            mat_blender.blend_method = "HASHED"
                            mat_blender.shadow_method = "HASHED"

                    mat.alpha = 0

                if "transmap" in cfg_materials[key]:
                    # Material uses dedicated transparency texture
                    if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
                        diff_tex.use_map_alpha = False
                    else:
                        # Set the specular texture to the alpha channel of the diffuse texture
                        mat.specular_texture.image = diff_tex.texture.image
                    # Load the new transmap
                    trans_map = load_texture_into_new_slot(cfg_file_path, cfg_materials[key]["transmap"][0], mat)
                    if trans_map:
                        if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
                            trans_map.texture.image.use_alpha = False
                            trans_map.use_map_alpha = True
                            trans_map.alpha_factor = 1
                            trans_map.use_map_color_diffuse = False
                        else:
                            mat.alpha_texture.image = trans_map.texture.image
                            mat_blender.blend_method = "HASHED"
                            mat_blender.shadow_method = "HASHED"
                    else:
                        mat.alpha = 1

                if "envmap" in cfg_materials[key]:
                    if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
                        mat.specular_intensity = cfg_materials[key]["envmap"][0] ** 2
                        mat.specular_hardness = 1 / 0.01
                    else:
                        mat.specular = cfg_materials[key]["envmap"][0] ** 2
                        mat.roughness = 0.01

                    if "envmap_mask" in cfg_materials[key]:
                        # Load the new transmap
                        envmap_mask = load_texture_into_new_slot(cfg_file_path, cfg_materials[key]["envmap_mask"][0],
                                                                 mat)
                        if envmap_mask:
                            if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
                                # TODO: Blender 2.79 compat for envmap masks
                                pass
                            else:
                                # TODO: Doesn't multiply by the envmap strength
                                mat.specular_texture.image = envmap_mask.texture.image

                if "bumpmap" in cfg_materials[key]:
                    if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
                        # TODO: Blender 2.79 compat for bump maps
                        # mat.specular_intensity = cfg_materials[key]["envmap"][0] ** 2
                        # mat.specular_hardness = 1 / 0.01
                        cfg_materials[key]["cfg_data"].append([
                            "[matl_bumpmap]",
                            cfg_materials[key]["bumpmap"][0],
                            str(cfg_materials[key]["bumpmap_strength"][0])
                        ])
                    else:
                        bump = load_texture_into_new_slot(cfg_file_path, cfg_materials[key]["bumpmap"][0], mat)
                        if bump is not None:
                            mat.normalmap_texture.is_bump_map = True
                            mat.normalmap_texture.image = bump.texture.image
                            mat.normalmap_strength = cfg_materials[key]["bumpmap_strength"][0]

                if "alphascale" in cfg_materials[key]:
                    # TODO: parameterize the default alphascale value
                    # mat_blender.blend_method = "BLEND"
                    # TODO: alpha_hash doesn't work correctly on  z-intersecting faces (a frequent problem with dirt maps)
                    pass

                if "allcolor" in cfg_materials[key]:
                    # TODO: Work out if this is meant to override the material values or not
                    # Allcolor allows material properties to be set to constant values
                    allcolor = cfg_materials[key]["allcolor"]
                    emission = [allcolor[4][0] * 0.1 + allcolor[10][0],
                                allcolor[5][0] * 0.1 + allcolor[11][0],
                                allcolor[6][0] * 0.1 + allcolor[12][0]]
                    specular = sum([x[0] for x in allcolor[7:10]]) / 3
                    roughness = 1 / max(allcolor[13][0] / 10, 0.1)
                    if bpy.app.version < (2, 80):
                        # Blender 2.79 materials use the classic (Blender
                        # Internal) properties; base_color/emission_color are
                        # node-wrapper properties from Blender 2.80+.
                        mat.diffuse_color = [x[0] for x in allcolor[0:3]]
                        mat.alpha = allcolor[3][0]
                        # The emission values are disabled on the modern path
                        # too because they look wrong; keep the classic value
                        # neutral.
                        mat.emit = 0
                        mat.specular_intensity = specular
                        mat.roughness = roughness
                    else:
                        mat.base_color = [x[0] for x in allcolor[0:3]]
                        mat.alpha = allcolor[3][0]
                        mat.emission_color = emission
                        # The allcolor emission values always seem to look bad, for now it's just disabled
                        mat.emission_strength = 0
                        mat.specular = specular
                        mat.roughness = roughness

                if "nightmap" in cfg_materials[key]:
                    # A nightmap is an emission texture which is automatically toggled at night
                    if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
                        # TODO: Blender 2.79 compat for nightmaps
                        cfg_materials[key]["cfg_data"].append([
                            "[matl_nightmap]",
                            cfg_materials[key]["nightmap"][0]
                        ])
                        pass
                    else:
                        nightmap = load_texture_into_new_slot(cfg_file_path, cfg_materials[key]["nightmap"][0], mat)
                        if nightmap is not None:
                            mat.emission_color_texture.image = nightmap.texture.image
                            # TODO: Parameterise the nightmaps and lightmaps
                            mat.emission_strength = 0.5

                if "lightmap" in cfg_materials[key]:
                    # A lightmap is an emission texture which is controlled by a script_var
                    if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
                        # TODO: Blender 2.79 compat for lightmaps
                        cfg_materials[key]["cfg_data"].append([
                            "[matl_lightmap]",
                            cfg_materials[key]["lightmap"][0]
                        ])
                        pass
                    else:
                        lightmap = load_texture_into_new_slot(cfg_file_path, cfg_materials[key]["lightmap"][0], mat)
                        if lightmap is not None:
                            mat.emission_color_texture.image = lightmap.texture.image
                            mat.emission_strength = 1.5

                # Populate some useful properties
                bpy.data.materials[mat_blender.name]["type"] = cfg_materials[key]["type"]
                # bpy.data.materials[mat_blender.name]["mat_id"] = cfg_materials[key]["mat_id"]
                if cfg_materials[key]["type"] == "[matl_change]":
                    bpy.data.materials[mat_blender.name]["change_var"] = cfg_materials[key]["change_var"]
                if "envmap_tex" in cfg_materials[key]:
                    bpy.data.materials[mat_blender.name]["envmap_tex"] = cfg_materials[key]["envmap_tex"]

                # Populate remaining properties
                set_id_cfg_data(bpy.data.materials[mat_blender.name],
                                cfg_materials[key].get("cfg_data", []))
                # for prop in cfg_materials[key].keys():
                #     if prop[0] == "[" and prop[-1] == "]":
                #         # This must be an unparsed property, therefore we add it to the custom properties of the mesh
                #         bpy.data.materials[mat_blender.name][prop] = cfg_materials[key][prop]
                #         # log("WARNING: Unsupported material property: " + prop + " used on " + mat_blender.name)
            else:
                pass
                # log("WARNING: Material with texture={0} not found in cfg file!".format(matl[3]))

        mesh.materials.append(mat_blender)
        mat_counter += 1
    return mat_counter
