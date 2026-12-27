# ==============================================================================
#  Copyright (c) 2022 Thomas Mathieson.
# ==============================================================================

import os
import bpy
import numpy as np
from .dds_loader.dds_loader import DDSTexture, FormatNotValid, FormatNotSupported


def log(*args):
    print("[O3D_Texture_Import]", *args)


class TextureSlotWrapper:
    """
    Wrapper around old texture slot type
    """

    class TextureWrapper:
        """
        Wrapper around old texture type
        """

        def __init__(self, image):
            self.image = image

    def __init__(self, image):
        self.texture = TextureSlotWrapper.TextureWrapper(image)


_IMAGE_EXTENSIONS = (".dds", ".tga", ".bmp", ".png", ".jpg", ".jpeg")


def _tga_has_alpha(path):
    """Return whether a TGA declares real alpha data.

    Blender 2.79 leaves the alpha channel at zero for 32-bit TGA files whose
    TGA header declares zero alpha bits (many OMSI textures are like this,
    with the unused alpha byte set to zero).  Blender 2.8+ ignores that
    unused byte.  Detect it from the header so the 2.79 path can disable
    image alpha and avoid making textured materials transparent.
    """
    try:
        with open(path, "rb") as header_file:
            header = header_file.read(18)
        if len(header) < 18:
            return True
        return header[16] == 32 and (header[17] & 0x0F) != 0
    except (IOError, OSError):
        return True


def _find_texture_variant(path_prefix):
    """Find a texture with the same stem but another OMSI image extension.

    Some .x files store stale texture names: for example O405's wheels use
    ``wheels.png`` in the .x material while the shipped file is
    ``Texture/wheels.tga``.  Windows' extension hiding can also leave an
    extension out.  Try the usual OMSI image types before giving up.
    """
    for extension in _IMAGE_EXTENSIONS:
        candidate = path_prefix + extension
        if os.path.isfile(candidate):
            return candidate, extension == ".dds"
    return None, False


def load_image(base_file_path, texture_path, abs_path=False):
    if not texture_path or not texture_path.strip():
        # Materials without a diffuse texture (e.g. .x SolidColor/classic
        # Material blocks with no TextureFilename) must not trigger a
        # fruitless filesystem search or a confusing warning.
        return None
    if base_file_path[-3:] == "sco":
        tex_file = os.path.dirname(base_file_path) + "\\texture\\" + texture_path.lower()
    elif base_file_path[-3:] == "map":
        tex_file = os.path.dirname(base_file_path) + "\\..\\..\\" + texture_path.lower()
    else:
        tex_file = os.path.dirname(base_file_path) + "\\..\\texture\\" + texture_path.lower()

    if abs_path:
        tex_file = texture_path.lower()

    pre, ext = os.path.splitext(tex_file)
    is_dds = False
    if os.path.isfile(pre + ".dds"):
        tex_file = pre + ".dds"
        is_dds = True
    elif not os.path.isfile(tex_file):
        variant, is_dds = _find_texture_variant(pre)
        if variant is not None:
            tex_file = variant

    # Attempt a manual search for the file if we couldn't find it
    if not os.path.isfile(tex_file):
        tex_dir = os.path.dirname(base_file_path)
        while True:
            found = False
            for prefix in (os.path.join(tex_dir, texture_path.lower()),
                           os.path.join(tex_dir, "texture", texture_path.lower())):
                if os.path.isfile(prefix):
                    tex_file = prefix
                    is_dds = prefix.lower().endswith(".dds")
                    found = True
                    break
                stem, _ = os.path.splitext(prefix)
                variant, variant_is_dds = _find_texture_variant(stem)
                if variant is not None:
                    tex_file = variant
                    is_dds = variant_is_dds
                    found = True
                    break
            if found:
                break

            last_dir = tex_dir
            tex_dir = os.path.dirname(tex_dir)
            # Exit case if no texture was found
            if os.path.ismount(tex_dir) or last_dir == tex_dir:
                break

    if os.path.isfile(tex_file):
        # TODO: Alpha_8_UNORM DDS files are not supported by Blender
        image = bpy.data.images.load(tex_file,
                                     check_existing=True)
        if (bpy.app.version < (2, 80) and tex_file.lower().endswith(".tga")
                and not _tga_has_alpha(tex_file)):
            image.use_alpha = False

        if not image.has_data and is_dds:
            # image.has_data doesn't necessarily mean Blender can't load it (sometimes it's deferred), but there's a
            # good chance it failed.
            # Try loading the DDS file ourselves
            dds = DDSTexture()
            try:
                dds.load(tex_file)
            except FormatNotValid as e:
                log("DDS format not valid: " + str(e))
                dds = None
            except FormatNotSupported as e:
                log("DDS format not supported: " + str(e))
                dds = None

            if dds and dds.dxgi_format == 65:
                # log("Loading Alpha_8 DDS file...")
                # For now, we only support ALPHA_8_UNORM DDS files as they are uncompressed, and so far have been the
                # only dds format encountered which isn't supported by Blender
                surf = dds.surfaces[0]

                image = bpy.data.images.new(tex_file, surf.width, surf.height, alpha=dds.header.ddspf.dwABitMask != 0)

                # Fast way to set pixels (since 2.83).  Blender 2.79 exposes
                # image.pixels as a bpy_prop_array without foreach_set().
                pixels = np.repeat(np.array(surf.data, np.dtype('B')).astype(np.float32), 4)
                if hasattr(image.pixels, "foreach_set"):
                    image.pixels.foreach_set(pixels)
                else:
                    image.pixels[:] = pixels.tolist()

                # Pack the image into .blend so it gets saved with it.
                # Blender 2.79 can only pack an edited image as internal PNG.
                if bpy.app.version < (2, 80):
                    image.pack(as_png=True)
                else:
                    image.pack()

        return image
    else:
        log("WARNING: Couldn't find texture: {0}".format(texture_path))
        return None


def load_texture_into_new_slot(base_file_path, texture_path, mat, abs_path=False):
    image = load_image(base_file_path, texture_path, abs_path)

    if image is not None:
        if bpy.app.version[0] < 3 and bpy.app.version[1] < 80:
            tex = bpy.data.textures.new(texture_path, type="IMAGE")
            tex.type_recast()
            tex.image = image
            texs = mat.texture_slots.add()
            texs.texture = tex
            # Blender 2.79's classic texture slots need the UV mapping layer
            # set explicitly for imported meshes to show their diffuse map.
            texs.texture_coords = 'UV'
            texs.uv_layer = 'UV Map'
            return texs
        else:
            # Wrapper around old texture type
            return TextureSlotWrapper(image)
    return None
