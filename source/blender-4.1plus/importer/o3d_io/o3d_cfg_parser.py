# ==============================================================================
#  Copyright (c) 2022-2023 Thomas Mathieson.
# ==============================================================================
import math
import os

import mathutils

import bpy
if bpy.app.version > (2, 80):
    from . import o3d_node_shader_utils


def log(*args):
    print("[O3D_CFG_Parser]", *args)


def read_generic_cfg_file(cfg_path):
    """
    Loads and parses a generic cfg file into a dictionary
    :param cfg_path: the absolute file path to load the cfg from
    :return: a dict with the cfg command (including square brackets) as the key and a list of instances (which are
             lists of lines) as values
    """
    try:
        with open(cfg_path, 'r', encoding="utf-8") as f:
            lines = [l.rstrip() for l in f.readlines()]
    except:
        with open(cfg_path, 'r', encoding="utf-16-le", errors="replace") as f:
            lines = [l.rstrip() for l in f.readlines()]

    cfg_data = {}

    current_command = None
    current_command_start = None
    param_ind = -1
    for i, line in enumerate(lines):
        if len(line) > 2 and line[0] == "[" and line[-1] == "]":
            # Append the line number to the end of the arguments list for order sensitive commands
            if current_command is not None:
                cfg_data[current_command][-1].append(current_command_start)
                cfg_data[current_command][-1].append(current_command)

            current_command = line
            current_command_start = str(i)
            param_ind = -1
        else:
            param_ind += 1

        if current_command is not None:
            # Current command is not currently parsed
            if param_ind == -1:
                if current_command in cfg_data:
                    cfg_data[current_command].append([])
                else:
                    cfg_data[current_command] = [[]]
            if param_ind >= 0:
                cfg_data[current_command][-1].append(line)

    # Append the line number to the end of the arguments list for order sensitive commands
    if current_command is not None:
        cfg_data[current_command][-1].append(current_command_start)
        cfg_data[current_command][-1].append(current_command)

    return cfg_data


def read_cfg(filepath, override_text_encoding):
    r"""
    Reads the CFG file for a mesh and parses relevant information such as materials.

    The `cfg_data` dictionary returned is of the following form:
    ::
        cfg_data = {
            0.06: {
                "SD85\SD85_spiegel.o3d": {
                    "viewpoint": ...
                    "matls": {
                        "SD84-85_03.bmp": {
                            "diffuse": "SD84-85_03.bmp",
                            "envmap": 0.5,
                            "last_line": 4673
                        },
                    }
                }
            },
        }

    :param filepath: Path to the CFG file to parse
    :param override_text_encoding: the text encoding to use to read the file instead of utf8/cp1252
    :return: (An array of model file paths (.o3d/.x),
      An array of light entity names,
      The cfg_data dictionary: {lod: {mesh/path: {'matls': {texture_path:{ material properties...}}, mesh properties}}},
      The root folder of the material).
    """
    # get the folder
    folder = (os.path.dirname(filepath))
    folder_model = os.path.join(folder, "model")

    # log("Loading " + filepath)
    encoding = override_text_encoding if override_text_encoding.strip() != "" else "1252"
    try:
        with open(filepath, 'r', encoding=encoding) as f:
            lines = [l.rstrip() for l in f.readlines()]
    except:
        # Try a different encoding
        with open(filepath, 'r', encoding="utf-8") as f:
            lines = [l.rstrip() for l in f.readlines()]

    cfg_data = {
        -1: {
            "meshes": {},
            "surface": False,
            "cfg_data": [],
            "maplights": [],
            "light_flares": [],
            "interior_lights": [],
            "spotlights": [],
        }
    }
    lights = []

    current_command = None
    current_lod = -1
    current_mat = None
    current_mesh = None
    param_ind = -1
    interior_light_ind = 0
    spotlight_ind = 0
    iter_lines = iter(enumerate(lines))
    for i, line in iter_lines:
        if len(line) > 2 and line[0] == "[" and line[-1] == "]":
            current_command = line
            param_ind = -1
        else:
            param_ind += 1

        if current_command == "[LOD]":
            if param_ind == 0:
                current_lod = float(line)
                current_mesh = None
                current_mat = None
                cfg_data[current_lod] = {
                    "meshes": {},
                    "surface": False,
                    "cfg_data": [],
                    "maplights": [],
                    "light_flares": [],
                    "interior_lights": [],
                    "spotlights": [],
                }

        elif current_command == "[groups]":
            if param_ind == -1:
                cfg_data[current_lod]["groups"] = {}
            elif param_ind == 0:
                cfg_data[current_lod]["groups"]["ind"] = int(line)
            elif param_ind == 1:
                cfg_data[current_lod]["groups"]["group"] = line

        elif current_command == "[friendlyname]":
            if param_ind == 0:
                cfg_data[current_lod]["friendlyname"] = line

        elif current_command == "[surface]":
            cfg_data[current_lod]["surface"] = True

        elif current_command == "[editor_only]":
            cfg_data[current_lod]["editor_only"] = True

        elif current_command == "[maplight]":
            if param_ind == -1:
                cfg_data[current_lod]["maplights"].append({})
                cfg_data[current_lod]["maplights"][-1]["x"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["maplights"][-1]["y"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["maplights"][-1]["z"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["maplights"][-1]["r"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["maplights"][-1]["g"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["maplights"][-1]["b"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["maplights"][-1]["range"] = float(next(iter_lines)[1])
                lights.append(cfg_data[current_lod]["maplights"][-1])

        elif current_command == "[tree]":
            if param_ind == -1:
                cfg_data[current_lod]["tree"] = {}
                cfg_data[current_lod]["tree"]["texture"] = next(iter_lines)[1]
                cfg_data[current_lod]["tree"]["min_height"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["tree"]["max_height"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["tree"]["min_aspect"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["tree"]["max_aspect"] = float(next(iter_lines)[1])

        elif current_command == "[mesh]":
            if param_ind == 0:
                current_mat = None
                mesh_path = os.path.join(folder, line)
                if not os.path.isfile(mesh_path):
                    mesh_path = os.path.join(folder_model, line)
                current_mesh = line

                cfg_data[current_lod]["meshes"][current_mesh] = {
                    "path": mesh_path,
                    "matls": {},
                    "cfg_data": []
                }

        # elif current_command == "[viewpoint]":
        #     if param_ind == 0:
        #         cfg_data[current_lod]["meshes"][current_mesh]["viewpoint"] = (int(line), i)

        elif current_command == "[interiorlight]":
            if param_ind == -1:
                interior_light_ind += 1
                cfg_data[current_lod]["interior_lights"].append({})
                lights.append(cfg_data[current_lod]["interior_lights"][-1])
                cfg_data[current_lod]["interior_lights"][-1]["variable"] = next(iter_lines)[1]
                cfg_data[current_lod]["interior_lights"][-1]["range"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["interior_lights"][-1]["red"] = float(next(iter_lines)[1]) / 255
                cfg_data[current_lod]["interior_lights"][-1]["green"] = float(next(iter_lines)[1]) / 255
                cfg_data[current_lod]["interior_lights"][-1]["blue"] = float(next(iter_lines)[1]) / 255
                cfg_data[current_lod]["interior_lights"][-1]["x_pos"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["interior_lights"][-1]["y_pos"] = float(next(iter_lines)[1])
                cfg_data[current_lod]["interior_lights"][-1]["z_pos"] = float(next(iter_lines)[1])

        elif current_command == "[spotlight]":
            if param_ind == -1:
                spotlight_ind += 1
                cfg_data[current_lod]["spotlights"].append({})
                lights.append(cfg_data[current_lod]["spotlights"][-1])

                m_light = cfg_data[current_lod]["spotlights"][-1]
                m_light["x_pos"] = float(next(iter_lines)[1])
                m_light["y_pos"] = float(next(iter_lines)[1])
                m_light["z_pos"] = float(next(iter_lines)[1])
                m_light["x_fwd"] = float(next(iter_lines)[1])
                m_light["y_fwd"] = float(next(iter_lines)[1])
                m_light["z_fwd"] = float(next(iter_lines)[1])
                m_light["col_r"] = float(next(iter_lines)[1]) / 255
                m_light["col_g"] = float(next(iter_lines)[1]) / 255
                m_light["col_b"] = float(next(iter_lines)[1]) / 255
                m_light["range"] = float(next(iter_lines)[1])
                m_light["inner_angle"] = float(next(iter_lines)[1])
                m_light["outer_angle"] = float(next(iter_lines)[1])

        elif current_command == "[light_enh]":
            if param_ind == -1:
                cfg_data[current_lod]["light_flares"].append({"type": "[light_enh]"})
                light_flare = cfg_data[current_lod]["light_flares"][-1]
                light_flare["x_pos"] = float(next(iter_lines)[1])
                light_flare["y_pos"] = float(next(iter_lines)[1])
                light_flare["z_pos"] = float(next(iter_lines)[1])
                light_flare["col_r"] = float(next(iter_lines)[1]) / 255
                light_flare["col_g"] = float(next(iter_lines)[1]) / 255
                light_flare["col_b"] = float(next(iter_lines)[1]) / 255
                light_flare["size"] = float(next(iter_lines)[1])
                light_flare["brightness_var"] = next(iter_lines)[1]
                light_flare["brightness"] = float(next(iter_lines)[1])
                light_flare["z_offset"] = float(next(iter_lines)[1])
                light_flare["effect"] = int(next(iter_lines)[1])
                light_flare["ramp_time"] = float(next(iter_lines)[1])
                light_flare["texture"] = next(iter_lines)[1]

        elif current_command == "[light_enh_2]":
            if param_ind == -1:
                cfg_data[current_lod]["light_flares"].append({"type": "[light_enh_2]"})
                light_flare = cfg_data[current_lod]["light_flares"][-1]
                light_flare["x_pos"] = float(next(iter_lines)[1])
                light_flare["y_pos"] = float(next(iter_lines)[1])
                light_flare["z_pos"] = float(next(iter_lines)[1])
                light_flare["x_fwd"] = float(next(iter_lines)[1])
                light_flare["y_fwd"] = float(next(iter_lines)[1])
                light_flare["z_fwd"] = float(next(iter_lines)[1])
                light_flare["x_rot"] = float(next(iter_lines)[1])
                light_flare["y_rot"] = float(next(iter_lines)[1])
                light_flare["z_rot"] = float(next(iter_lines)[1])
                light_flare["omni"] = int(next(iter_lines)[1]) == 1
                light_flare["rotating"] = int(next(iter_lines)[1])
                light_flare["col_r"] = float(next(iter_lines)[1]) / 255
                light_flare["col_g"] = float(next(iter_lines)[1]) / 255
                light_flare["col_b"] = float(next(iter_lines)[1]) / 255
                light_flare["size"] = float(next(iter_lines)[1])
                light_flare["max_brightness_angle"] = float(next(iter_lines)[1])
                light_flare["min_brightness_angle"] = float(next(iter_lines)[1])
                light_flare["brightness_var"] = next(iter_lines)[1]
                light_flare["brightness"] = float(next(iter_lines)[1])
                light_flare["z_offset"] = float(next(iter_lines)[1])
                light_flare["effect"] = int(next(iter_lines)[1])
                light_flare["cone_effect"] = int(next(iter_lines)[1]) == 1
                light_flare["ramp_time"] = float(next(iter_lines)[1])
                light_flare["texture"] = next(iter_lines)[1]

        elif current_command == "[matl]" or current_command == "[matl_change]":
            if param_ind == 0:
                matl = line.lower()
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][matl] = {
                    "diffuse": (line, i),
                    "type": current_command,
                    "cfg_data": []
                }
                current_mat = matl
            elif param_ind == 1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["mat_id"] = int(line)
            elif current_command == "[matl_change]" and param_ind == 2:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["change_var"] = line

        elif current_command == "[matl_alpha]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == 0:
                try:
                    cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["alpha"] = (int(line), i)
                except ValueError:
                    log("Found matl_alpha tag with invalid parameter! Line=" + str(i))

        elif current_command == "[matl_transmap]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == 0:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["transmap"] = (line, i)

        elif current_command == "[matl_envmap]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            # TODO: Load the actual transmap
            if param_ind == 0:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["envmap_tex"] = line
            if param_ind == 1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["envmap"] = (float(line), i)

        elif current_command == "[matl_envmap_mask]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == 0:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["envmap_mask"] = (line, i)

        elif current_command == "[matl_bumpmap]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == 0:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["bumpmap"] = (line, i)
            if param_ind == 1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["bumpmap_strength"] = (
                    float(line), i)

        elif current_command == "[alphascale]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == 0:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["alphascale"] = (line, i)

            # alphascale is not currently exported correctly, so we'll re-add it to the cfg_data as an unparsed command
            # so that it re-exports correctly
            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat][current_command] = []
            else:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat][current_command].append(line)

        elif current_command == "[matl_noZwrite]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["noZwrite"] = True

            # alphascale is not currently exported correctly, so we'll re-add it to the cfg_data as an unparsed command
            # so that it re-exports correctly
            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat][current_command] = []
            else:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat][current_command].append(line)

        elif current_command == "[matl_noZcheck]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["noZcheck"] = True

            # alphascale is not currently exported correctly, so we'll re-add it to the cfg_data as an unparsed command
            # so that it re-exports correctly
            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat][current_command] = []
            else:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat][current_command].append(line)

        elif current_command == "[matl_allcolor]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["allcolor"] = []
            elif param_ind < 14:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["allcolor"].append((float(line), i))

            # Allcolor is not currently exported correctly, so we'll re-add it to the cfg_data as an unparsed command
            # so that it re-exports correctly
            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat][current_command] = []
            else:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat][current_command].append(line)

        elif current_command == "[matl_nightmap]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == 0:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["nightmap"] = (line, i)

        elif current_command == "[matl_lightmap]":
            if current_mat is None:
                log("Invalid command {0} at line {1}! Must precede a [matl] command!".format(current_command, i))
                continue

            if param_ind == 0:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["lightmap"] = (line, i)

        # Unused commands are parsed and stored in the cfg_data dictionary, but they keep their square brackets so they
        # can be differentiated later.
        elif current_mat is not None:
            # Current command is not currently parsed
            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["cfg_data"].append([current_command])
            else:
                cfg_data[current_lod]["meshes"][current_mesh]["matls"][current_mat]["cfg_data"][-1].append(line)

        elif current_mesh is not None:
            # Current command is not currently parsed
            if param_ind == -1:
                cfg_data[current_lod]["meshes"][current_mesh]["cfg_data"].append([current_command])
            else:
                cfg_data[current_lod]["meshes"][current_mesh]["cfg_data"][-1].append(line)

        elif current_lod is not None and current_command is not None:
            # Current command is not currently parsed
            if param_ind == -1:
                cfg_data[current_lod]["cfg_data"].append([current_command])
            else:
                cfg_data[current_lod]["cfg_data"][-1].append(line)

    return cfg_data, (folder + os.path.sep)



