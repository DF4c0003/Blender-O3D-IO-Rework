# ==============================================================================
#  OMSI DirectX text .x mesh parser for Blender-O3D-IO-Public
#  SPDX-License-Identifier: GPL-3.0-or-later
#
#  This is an independent, dependency-free reader for the *text* flavour of
#  the DirectX .x format used by OMSI model.cfg files:
#    xof 0302txt 0032 / xof 0303txt 0032
#
#  It intentionally does not evaluate templates.  It reads the geometric
#  payload (Frame/FrameTransformMatrix, Mesh, MeshNormals, MeshMaterialList,
#  MeshTextureCoords, SkinWeights) and safely skips metadata, animation and
#  unused extension blocks.
# ==============================================================================

"""Minimal DirectX text .x parser tailored to OMSI vehicle models.

The public API is :func:`parse_x_file` / :func:`parse_x_bytes`.  The result is
a list of plain dictionaries, one per Mesh block, with transforms already
composed in column-vector (Blender/mathutils-compatible) form.
"""

from __future__ import annotations

import math
import os
import re


class XParseError(ValueError):
    """Raised when a .x file is binary, truncated or has malformed data."""


_IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_.\-]*")
_NUMBER_RE = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?")
_SEPARATORS = " \t\r\n;,"

_IDENTITY = (
    (1.0, 0.0, 0.0, 0.0),
    (0.0, 1.0, 0.0, 0.0),
    (0.0, 0.0, 1.0, 0.0),
    (0.0, 0.0, 0.0, 1.0),
)


def _matmul(a, b):
    """Multiply two 4x4 matrices stored as rows of tuples."""
    return tuple(
        tuple(
            a[i][0] * b[0][j] + a[i][1] * b[1][j]
            + a[i][2] * b[2][j] + a[i][3] * b[3][j]
            for j in range(4)
        )
        for i in range(4)
    )


def _matrix_from_dx(values):
    """Convert a row-vector DirectX Matrix4x4 to a column-vector matrix.

    .x stores the 16 floats row-major for ``p' = p * M``.  Blender/mathutils
    uses ``p' = M * p``, which is the transpose of the stored matrix.
    """
    return tuple(tuple(values[c * 4 + r] for c in range(4)) for r in range(4))


def _skip_quoted(text, i, n):
    """Return the index just after a double-quoted string."""
    i += 1
    while i < n:
        c = text[i]
        if c == "\\":
            i += 2
        elif c == '"':
            return i + 1
        else:
            i += 1
    raise XParseError("unterminated string literal")


def _skip_block_body(reader):
    """Skip a block whose opening ``{`` has already been consumed."""
    text = reader.text
    n = reader.length
    i = reader.pos
    depth = 1
    while i < n:
        c = text[i]
        if c == '"':
            i = _skip_quoted(text, i, n)
        elif c == "/" and i + 1 < n and text[i + 1] == "/":
            q = text.find("\n", i + 2)
            i = n if q < 0 else q + 1
        elif c == "/" and i + 1 < n and text[i + 1] == "*":
            q = text.find("*/", i + 2)
            i = n if q < 0 else q + 2
        elif c == "{":
            depth += 1
            i += 1
        elif c == "}":
            depth -= 1
            i += 1
            if depth == 0:
                reader.pos = i
                return
        else:
            i += 1
    raise XParseError("unterminated block (missing '}')")


class _Reader:
    __slots__ = ("text", "pos", "length", "named_materials")

    def __init__(self, text):
        self.text = text
        self.length = len(text)
        self.pos = 0
        self.named_materials = {}

    def error(self, message):
        line = self.text.count("\n", 0, self.pos) + 1
        return XParseError("line {0}: {1}".format(line, message))

    def skip(self):
        """Skip whitespace, separators, BOM and comments."""
        text = self.text
        n = self.length
        i = self.pos
        while i < n:
            c = text[i]
            if c in _SEPARATORS or c == "\ufeff":
                i += 1
            elif c == "/" and i + 1 < n and text[i + 1] == "/":
                q = text.find("\n", i + 2)
                i = n if q < 0 else q + 1
            elif c == "/" and i + 1 < n and text[i + 1] == "*":
                q = text.find("*/", i + 2)
                if q < 0:
                    raise self.error("unterminated block comment")
                i = q + 2
            else:
                break
        self.pos = i
        return i

    def read_identifier(self):
        i = self.skip()
        m = _IDENT_RE.match(self.text, i)
        if m is None:
            snippet = self.text[i:i + 40].replace("\n", " ")
            raise self.error("expected a block keyword, got: {0!r}".format(snippet))
        self.pos = m.end()
        return m.group(0)

    def read_header_to_brace(self):
        """Read text between an object keyword and ``{``; return that header."""
        text = self.text
        n = self.length
        i = self.skip()
        start = i
        while i < n:
            c = text[i]
            if c == "{":
                self.pos = i + 1
                return text[start:i].strip()
            if c == '"':
                i = _skip_quoted(text, i, n)
            elif c == "/" and i + 1 < n and text[i + 1] == "/":
                q = text.find("\n", i + 2)
                i = n if q < 0 else q + 1
            elif c == "/" and i + 1 < n and text[i + 1] == "*":
                q = text.find("*/", i + 2)
                if q < 0:
                    raise self.error("unterminated block comment in header")
                i = q + 2
            elif c == "}":
                raise self.error("unexpected '}' while looking for '{'")
            else:
                i += 1
        raise self.error("unterminated object header (missing '{')")

    def read_float(self):
        i = self.skip()
        m = _NUMBER_RE.match(self.text, i)
        if m is None:
            snippet = self.text[i:i + 40].replace("\n", " ")
            raise self.error("expected a number, got: {0!r}".format(snippet))
        self.pos = m.end()
        try:
            value = float(m.group(0))
        except ValueError as exc:
            raise self.error("invalid numeric value: {0!r}".format(m.group(0))) from exc
        if not math.isfinite(value):
            raise self.error("non-finite numeric value")
        return value

    def read_int(self):
        i = self.skip()
        m = _NUMBER_RE.match(self.text, i)
        if m is None:
            snippet = self.text[i:i + 40].replace("\n", " ")
            raise self.error("expected an integer, got: {0!r}".format(snippet))
        self.pos = m.end()
        value = m.group(0)
        try:
            if "." in value or "e" in value.lower():
                return int(float(value))
            return int(value)
        except ValueError as exc:
            raise self.error("invalid integer value: {0!r}".format(value)) from exc

    def read_string(self):
        i = self.skip()
        if i >= self.length or self.text[i] != '"':
            snippet = self.text[i:i + 40].replace("\n", " ")
            raise self.error("expected a quoted string, got: {0!r}".format(snippet))
        i += 1
        out = []
        while i < self.length:
            c = self.text[i]
            if c == '"':
                self.pos = i + 1
                return "".join(out)
            if c == "\\" and i + 1 < self.length:
                nxt = self.text[i + 1]
                # Keep backslashes in Windows paths unless they escape a
                # quote/backslash.  DirectX's text representation uses \"
                # and \\ for those two characters.
                if nxt in ('"', "\\"):
                    out.append(nxt)
                    i += 2
                    continue
            out.append(c)
            i += 1
        raise self.error("unterminated string literal")

    def expect_close(self):
        """Consume trivia and the closing brace of a simple block."""
        i = self.skip()
        if i >= self.length or self.text[i] != "}":
            snippet = self.text[i:i + 40].replace("\n", " ")
            raise self.error("expected '}', got: {0!r}".format(snippet))
        self.pos = i + 1


def _header_name(header):
    """Extract the optional instance name from an object header."""
    if not header:
        return ""
    # Strip template UUID references.
    header = re.sub(r"<[^>]*>", " ", header)
    header = header.split("//", 1)[0].strip()
    if len(header) >= 2 and header[0] == '"' and header[-1] == '"':
        header = header[1:-1]
    return header.strip()


def _read_values(reader, count, width):
    """Read ``count`` arrays of ``width`` floats (fast local loop)."""
    rf = reader.read_float
    result = []
    for _ in range(count):
        if width == 3:
            result.append((rf(), rf(), rf()))
        elif width == 2:
            result.append((rf(), rf()))
        else:
            result.append(tuple(rf() for _ in range(width)))
    return result


def _read_index_faces(reader):
    """Read MeshFace entries: n; i0, i1, ...; ..."""
    count = reader.read_int()
    if count < 0 or count > 100_000_000:
        raise reader.error("unreasonable face count: {0}".format(count))
    ri = reader.read_int
    faces = []
    for _ in range(count):
        k = ri()
        if k < 0 or k > 1_000_000:
            raise reader.error("unreasonable face vertex count: {0}".format(k))
        faces.append(tuple(ri() for _ in range(k)))
    return faces


def _read_mesh_normals(reader):
    n = reader.read_int()
    if n < 0 or n > 100_000_000:
        raise reader.error("unreasonable normal count: {0}".format(n))
    normals = _read_values(reader, n, 3)
    face_normals = _read_index_faces(reader)
    reader.expect_close()
    return {"kind": "mesh_normals", "normals": normals, "face_normals": face_normals}


def _read_mesh_texture_coords(reader):
    n = reader.read_int()
    if n < 0 or n > 100_000_000:
        raise reader.error("unreasonable UV count: {0}".format(n))
    coords = _read_values(reader, n, 2)
    reader.expect_close()
    return {"kind": "mesh_texture_coords", "coords": coords}


def _read_material(reader, name):
    values = [reader.read_float() for _ in range(11)]
    material = {
        "kind": "material",
        "name": name,
        "face_color": tuple(values[0:4]) or (1.0, 1.0, 1.0, 1.0),
        "power": values[4],
        "specular": tuple(values[5:8]),
        "emissive": tuple(values[8:11]),
        "texture": "",
    }
    while True:
        reader.skip()
        if reader.pos >= reader.length:
            raise reader.error("unterminated Material block")
        if reader.text[reader.pos] == "}":
            reader.pos += 1
            break
        child = _read_object(reader)
        if child and child.get("kind") == "texture_filename":
            material["texture"] = child["filename"]
        # Other children (e.g. Material extensions) are skipped.
    # `tuple(values[0:4]) or ...` above is intentionally never empty; keep
    # the values exactly as stored (some OMSI materials use alpha = 0).
    return material


def _read_material_list(reader):
    n_materials = reader.read_int()
    n_indices = reader.read_int()
    if n_materials < 0 or n_materials > 1_000_000:
        raise reader.error("unreasonable material count")
    if n_indices < 0 or n_indices > 100_000_000:
        raise reader.error("unreasonable material-index count")
    ri = reader.read_int
    indices = [ri() for _ in range(n_indices)]
    materials = []
    while True:
        reader.skip()
        if reader.pos >= reader.length:
            raise reader.error("unterminated MeshMaterialList block")
        if reader.text[reader.pos] == "}":
            reader.pos += 1
            break
        if reader.text[reader.pos] == "{":
            # Named-template reference, e.g. "{Material_1}".  Materials
            # defined at top level (common for OMSI matrix displays) are
            # collected by parse_x_bytes before their Frame is read.
            reader.pos += 1
            reference_name = reader.read_identifier()
            reader.skip()
            if reader.pos < reader.length and reader.text[reader.pos] == "}":
                reader.pos += 1
            material = reader.named_materials.get(reference_name)
            if material is not None:
                materials.append(material)
            continue
        child = _read_object(reader)
        if child and child.get("kind") == "material":
            materials.append(child)
    return {
        "kind": "material_list",
        "materials": materials,
        "indices": indices,
        "declared_materials": n_materials,
    }


def _read_texture_filename(reader):
    filename = reader.read_string()
    reader.expect_close()
    return {"kind": "texture_filename", "filename": filename}


def _read_matrix(reader):
    values = [reader.read_float() for _ in range(16)]
    reader.expect_close()
    return {"kind": "matrix", "matrix": _matrix_from_dx(values)}


def _read_skin_weights(reader):
    name = reader.read_string()
    n = reader.read_int()
    if n < 0 or n > 100_000_000:
        raise reader.error("unreasonable skin weight count")
    ri = reader.read_int
    indices = [ri() for _ in range(n)]
    weights = [reader.read_float() for _ in range(n)]
    offsets = [reader.read_float() for _ in range(16)]
    reader.expect_close()
    return {
        "kind": "skin_weights",
        "name": name,
        "indices": indices,
        "weights": weights,
        "offset": offsets,
    }


def _read_mesh(reader, frame_name, mesh_name):
    n_vertices = reader.read_int()
    if n_vertices < 0 or n_vertices > 50_000_000:
        raise reader.error("unreasonable vertex count: {0}".format(n_vertices))
    vertices = _read_values(reader, n_vertices, 3)
    n_faces = reader.read_int()
    if n_faces < 0 or n_faces > 50_000_000:
        raise reader.error("unreasonable face count: {0}".format(n_faces))
    # Faces are stored like MeshFace entries but without the leading count
    # list (the count has already been consumed above).
    ri = reader.read_int
    faces = []
    for _ in range(n_faces):
        k = ri()
        if k < 0 or k > 1_000_000:
            raise reader.error("unreasonable face vertex count: {0}".format(k))
        faces.append(tuple(ri() for _ in range(k)))

    mesh = {
        "kind": "mesh",
        "name": mesh_name,
        "frame_name": frame_name,
        "vertices": vertices,
        "faces": faces,
        "normals": None,
        "face_normals": None,
        "uvs": None,
        "materials": [],
        "material_indices": None,
        "skin_weights": [],
        "world": _IDENTITY,
    }
    while True:
        reader.skip()
        if reader.pos >= reader.length:
            raise reader.error("unterminated Mesh block")
        if reader.text[reader.pos] == "}":
            reader.pos += 1
            break
        child = _read_object(reader)
        if not child:
            continue
        kind = child.get("kind")
        if kind == "mesh_normals":
            mesh["normals"] = child["normals"]
            mesh["face_normals"] = child["face_normals"]
        elif kind == "mesh_texture_coords":
            mesh["uvs"] = child["coords"]
        elif kind == "material_list":
            mesh["materials"] = child["materials"]
            mesh["material_indices"] = child["indices"]
            mesh["declared_materials"] = child.get("declared_materials", len(child["materials"]))
        elif kind == "skin_weights":
            mesh["skin_weights"].append(child)
        # Other Mesh children (MeshVertexColors, XSkinMeshHeader, DeclData,
        # etc.) are parsed/skipped safely by _read_object.
    return mesh


def _read_object(reader, world=None, out=None, frame_name=""):
    """Parse one object (keyword and body); return a payload dictionary.

    Frame blocks directly append their contained Mesh dictionaries to
    ``out`` (if provided) with their final world transform applied.
    """
    keyword = reader.read_identifier()
    header = reader.read_header_to_brace()
    name = _header_name(header)

    if keyword == "Frame":
        _read_frame_body(reader, world if world is not None else _IDENTITY, out, name)
        return None
    if keyword == "Mesh":
        mesh = _read_mesh(reader, frame_name, name)
        if world is not None:
            mesh["world"] = world
        if out is not None:
            out.append(mesh)
        return mesh
    if keyword == "MeshNormals":
        return _read_mesh_normals(reader)
    if keyword == "MeshTextureCoords":
        return _read_mesh_texture_coords(reader)
    if keyword == "MeshMaterialList":
        return _read_material_list(reader)
    if keyword == "Material":
        return _read_material(reader, name)
    if keyword == "TextureFilename":
        return _read_texture_filename(reader)
    if keyword == "FrameTransformMatrix":
        return _read_matrix(reader)
    if keyword == "SkinWeights":
        return _read_skin_weights(reader)

    # Metadata, animations, vertex colours, declaration data, templates and
    # unknown vendor extensions are not needed for mesh import.  Their blocks
    # can contain nested blocks and arbitrary text, so skip by brace matching.
    _skip_block_body(reader)
    return None


def _read_frame_body(reader, parent_world, out, frame_name):
    local_world = parent_world
    while True:
        reader.skip()
        if reader.pos >= reader.length:
            raise reader.error("unterminated Frame block")
        if reader.text[reader.pos] == "}":
            reader.pos += 1
            return
        child = _read_object(reader, local_world, out, frame_name)
        if child and child.get("kind") == "matrix":
            # Child frames later in this frame inherit this local transform.
            # A FrameTransformMatrix normally appears before its geometry;
            # geometry already read stays at the parent transform (standard
            # DirectX ordering).
            local_world = _matmul(parent_world, child["matrix"])


def _decode_x_bytes(data):
    if data.startswith(b"\xef\xbb\xbf"):
        text = data.decode("utf-8-sig", errors="replace")
    else:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = data.decode("cp1252", errors="replace")
    return text


def parse_x_bytes(data):
    """Parse text DirectX .x bytes and return a list of mesh dictionaries.

    Each dictionary contains ``vertices`` (x,y,z triples), ``faces`` (index
    tuples in DirectX winding), ``normals``/``face_normals``, ``uvs``,
    ``materials``, ``material_indices``, ``skin_weights`` and the 4x4
    column-vector ``world`` matrix.  Binary .x files raise XParseError.
    """
    text = _decode_x_bytes(bytes(data))
    reader = _Reader(text)
    reader.skip()
    line_end = text.find("\n", reader.pos)
    if line_end < 0:
        line_end = text.find("\r", reader.pos)
    header_line = text[reader.pos:line_end if line_end >= 0 else reader.length].strip()
    parts = header_line.split()
    if len(parts) < 2 or parts[0].lower() != "xof" or "txt" not in parts[1].lower():
        raise XParseError(
            "unsupported DirectX .x header (only text .x files are supported): {0!r}".format(header_line[:80])
        )
    reader.pos = line_end + 1 if line_end >= 0 else reader.length
    out = []
    while True:
        reader.skip()
        if reader.pos >= reader.length:
            break
        if reader.text[reader.pos] == "}":
            raise reader.error("unexpected '}' at top level")
        child = _read_object(reader, _IDENTITY, out, "")
        if child and child.get("kind") == "material" and child.get("name"):
            # Top-level Material blocks can be referenced by name from later
            # MeshMaterialList blocks (e.g. "{Material_1}").
            reader.named_materials[child["name"]] = child
    return out


def parse_x_file(filepath):
    """Read and parse a text DirectX .x file; see :func:`parse_x_bytes`."""
    with open(filepath, "rb") as handle:
        return parse_x_bytes(handle.read())
