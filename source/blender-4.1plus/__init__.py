"""Blender O3D IO Rework — OMSI O3D importer/exporter with decryption and X import.

This is an integration build of two separately ported add-ons:
- exporter/: O3D Exporter 5.3.0 (Nathan Burnham / Road-hog123, Apache-2.0),
  originally ported from blender-omsi-exporter 3.2.1-rc.0.
- importer/: OMSI O3D Importer 5.3.0 (Adam/Thomas Mathieson, GPL-3.0;
  bundled dds_loader is MIT), the import-only port of Blender-O3D-IO
  1.2.3-beta.

On top of those ports, Rework 1.1.0 adds O3D vertex decryption, a built-in
text DirectX .x importer, model.cfg material integration and related fixes.
See the project README for the full feature and verification list.
"""

import bpy

from .translations import translations


bl_info = {
    "name": "Blender O3D IO Rework",
    "author": "Nathan Burnham (Road-hog123); Adam/Thomas Mathieson; Blender 5.3 ports; Rework contributors",
    "version": (1, 1, 0),
    "blender": (4, 0, 0),
    "location": "File > Import / File > Export",
    "description": "Import OMSI O3D/CFG/SCO/MAP/X models with O3D decryption, and export to OMSI models",
    "category": "Import-Export",
}

from . import exporter, importer


def register():
    bpy.app.translations.register(__name__, translations)
    exporter.register()
    importer.register()


def unregister():
    importer.unregister()
    exporter.unregister()
    bpy.app.translations.unregister(__name__)


if __name__ == "__main__":
    register()
