# ==============================================================================
#  Copyright (c) 2022-2023 Thomas Mathieson.
# ==============================================================================

from dds_loader import DDSTexture
import numpy as np

dds_texture = DDSTexture()
dds_texture.load("C:\\Program Files\\OMSI 2\\maps\\Grand Paris-Moulon\\texture\\map\\tile_5_-13.map.12.dds")

for surface in dds_texture.surfaces:
    print(surface)
    arr = np.array(surface.data, np.dtype('B'))
    for y in range(surface.height):
        for x in range(surface.width):
            print(f"{arr[x + y * surface.height]:>4}", end="")
        print()