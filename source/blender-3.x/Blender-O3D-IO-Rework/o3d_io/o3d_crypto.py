# ==============================================================================
#  OMSI O3D vertex scramble/decryption module for Blender-O3D-IO-Public
#  SPDX-License-Identifier: GPL-3.0-or-later
#
#  The scrambling is the reversible vertex obfuscation applied by OMSI to
#  protected O3D files (commonly called "O3D encryption").  This is an
#  independent, pure-Python implementation compatible with the O3D loader in
#  OMSI 2 and the Rust `omsi-o3d` crate used by openOMSI.
# ==============================================================================

"""OMSI O3D vertex scrambling (decrypt/encrypt) for the public Blender add-on.

The add-on's ``o3dconvert`` module calls ``init_rand``, ``decrypt_vert`` and
``encrypt_vert`` for encrypted O3D files.  This module provides those three
functions.  It supports O3D v4-v7 files whose key field is not 0xFFFFFFFF,
including the two key-zero variants (flags & 2) and non-zero keys.

The implementation mirrors the original loader's integer arithmetic:
  * vertex-state modulus: 8000
  * vertex-count modulus: 65000 (0xFDE8)
  * key-zero fixed seed: 0x130 when (flags & 2) else 0
  * alternating seed delta: 0x17D

No code from the original private ``o3d_crypto.py`` was used; the behaviour was
implemented from the public O3D format documentation and validated against a
reference openOMSI export of an encrypted MAN EN92 body mesh.
"""

from __future__ import annotations

import math
import struct

VERTEX_MODULUS = 65000          # 0xFDE8
STATE_MODULUS = 8000            # 0x1F40
KEY_ZERO_ALT_SEED = 0x130       # 304
ALT_SEED_DELTA = 0x17D          # 381
KEY_NONE = 0xFFFFFFFF

_F32 = struct.Struct("<f")


def _f32(value):
    """Round a Python float to IEEE-754 binary32 (the precision O3D uses)."""
    return _F32.unpack(_F32.pack(float(value)))[0]


def _vertex_seed(pos):
    """Return the next-vertex seed `b` computed from the *raw* position.

    This mirrors the original loader: trunctuate float32 x/y/z, multiply the
    fractional parts, scale by 600, truncate, then keep the lowest byte.
    """
    if len(pos) < 3:
        return 0
    try:
        x, y, z = float(pos[0]), float(pos[1]), float(pos[2])
    except (TypeError, ValueError, OverflowError):
        return 0
    if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(z)):
        return 0
    try:
        fx = x - math.trunc(x)
        fy = y - math.trunc(y)
        fz = z - math.trunc(z)
        value = abs(fx * fy * fz) * 600.0
        if not math.isfinite(value):
            return 0
        return int(math.trunc(value)) & 0xFF
    except (ValueError, OverflowError):
        return 0


def init_rand(encryption_header, alt_encryption_seed, version):
    """Return the initial state used by ``decrypt_vert``/``encrypt_vert``.

    For key == 0 the state is reset to a fixed per-vertex seed inside the
    per-vertex functions, so its return value is informational only.  For
    non-zero keys the value is the first persistent state.
    """
    key = int(encryption_header) & 0xFFFFFFFF
    if key == KEY_NONE:
        return 0
    if key == 0:
        return KEY_ZERO_ALT_SEED if alt_encryption_seed else 0
    version = int(version)
    delta = ALT_SEED_DELTA if alt_encryption_seed else 0
    return (key + version - 4 + delta) % VERTEX_MODULUS


def _next_state(prev_seed, prev_vpos_seed, n_verts, encryption_header,
                alt_encryption_seed):
    """Compute the scramble state for one vertex (same for import/export)."""
    key = int(encryption_header) & 0xFFFFFFFF
    if key == 0:
        base = KEY_ZERO_ALT_SEED if alt_encryption_seed else 0
    else:
        base = prev_seed
    n = int(n_verts) % VERTEX_MODULUS
    return ((int(base) + int(prev_vpos_seed)) * n) % STATE_MODULUS


def _scramble(vert, state, inverse=False):
    """Apply the loader's scramble (``inverse=True`` produces encrypted raw).

    ``vert`` is the add-on's nested list ``[pos[3], nrm[3], uv[2]]``.
    Decryption applies the forward transform; encryption applies its inverse
    so a later decrypt restores the original values.
    """
    pos, nrm, uv = vert[0], vert[1], vert[2]

    if inverse:
        # Inverse of decrypt's UV additions.
        if state % 3 == 0:
            r = state % 50
            uv[1] = _f32(uv[1] + _f32((r * r) / 2500.0))
        if state % 5 == 0:
            r = state % 100
            uv[0] = _f32(uv[0] + _f32((r * r) / 10000.0))

        # Undo normal component swaps in reverse order...
        if state > 4500:
            nrm[0], nrm[1] = nrm[1], nrm[0]
        if state < 600:
            nrm[1], nrm[2] = nrm[2], nrm[1]
        # ...then undo the sign flips.
        if state % 7 == 0:
            nrm[2] = -nrm[2]
        if state % 3 == 0:
            nrm[1] = -nrm[1]
        if state % 4 == 0:
            nrm[0] = -nrm[0]
    else:
        if state % 4 == 0:
            nrm[0] = -nrm[0]
        if state % 3 == 0:
            nrm[1] = -nrm[1]
        if state % 7 == 0:
            nrm[2] = -nrm[2]
        if state < 600:
            nrm[1], nrm[2] = nrm[2], nrm[1]
        if state > 4500:
            nrm[0], nrm[1] = nrm[1], nrm[0]
        if state % 5 == 0:
            r = state % 100
            uv[0] = _f32(uv[0] + _f32(-(r * r) / 10000.0))
        if state % 3 == 0:
            r = state % 50
            uv[1] = _f32(uv[1] + _f32(-(r * r) / 2500.0))

    # Position-axis swaps are their own inverse.
    if state < 1000:
        pos[0], pos[1] = pos[1], pos[0]
    elif state < 3000:
        pos[0], pos[2] = pos[2], pos[0]
    elif state > 7000:
        pos[1], pos[2] = pos[2], pos[1]

    # Make sure the values that will be written as float32 are already at
    # float32 precision before deriving the next key.  This is essential for
    # encryption because the next state depends on these exact raw floats.
    pos[0], pos[1], pos[2] = _f32(pos[0]), _f32(pos[1]), _f32(pos[2])
    nrm[0], nrm[1], nrm[2] = _f32(nrm[0]), _f32(nrm[1]), _f32(nrm[2])
    return vert


def decrypt_vert(vert, encryption_header, alt_encryption_seed, prev_seed,
                 prev_vpos_seed, n_verts):
    """Decrypt one vertex; returns ``(vert, current_state, next_vpos_seed)``.

    ``prev_vpos_seed`` is the `b` value derived from the previous raw vertex
    (zero for the first vertex).  The new `b` is derived from this vertex's
    *raw* (still-encrypted) position before mutating it.
    """
    state = _next_state(prev_seed, prev_vpos_seed, n_verts,
                        encryption_header, alt_encryption_seed)
    raw_pos = (vert[0][0], vert[0][1], vert[0][2])
    next_vpos_seed = _vertex_seed(raw_pos)
    _scramble(vert, state, inverse=False)
    return vert, state, next_vpos_seed


def encrypt_vert(vert, encryption_header, alt_encryption_seed, prev_seed,
                 prev_vpos_seed, n_verts):
    """Encrypt one vertex; returns ``(raw_vert, current_state, next_vpos_seed)``.

    The exporter's ``export_vertex`` uses a flat 8-float sequence
    ``[x, y, z, nx, ny, nz, u, v]``, unlike the importer's nested
    ``[[x,y,z], [nx,ny,nz], [u,v]]`` representation.  Accept both forms and
    return the same form that was supplied.

    ``n_verts`` is the vertex count in the vertex block (the add-on passes
    ``len(vertex_list)``).  The state is derived exactly as on the loader side,
    then the inverse scramble is applied.  The returned vertex is rounded to
    float32 so the following state uses the same raw position the O3D loader
    will see after reading the file.
    """
    state = _next_state(prev_seed, prev_vpos_seed, n_verts,
                        encryption_header, alt_encryption_seed)
    is_flat = len(vert) == 8 and not isinstance(vert[0], (list, tuple))
    if is_flat:
        nested = [[float(vert[0]), float(vert[1]), float(vert[2])],
                  [float(vert[3]), float(vert[4]), float(vert[5])],
                  [float(vert[6]), float(vert[7])]]
    else:
        nested = [[float(vert[0][0]), float(vert[0][1]), float(vert[0][2])],
                  [float(vert[1][0]), float(vert[1][1]), float(vert[1][2])],
                  [float(vert[2][0]), float(vert[2][1])]]
    _scramble(nested, state, inverse=True)
    next_vpos_seed = _vertex_seed(nested[0])
    if is_flat:
        raw = nested[0] + nested[1] + nested[2]
    else:
        raw = nested
    return raw, state, next_vpos_seed
