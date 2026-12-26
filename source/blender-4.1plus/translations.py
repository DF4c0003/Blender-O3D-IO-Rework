# -*- coding: utf-8 -*-
"""Simplified Chinese (zh_HANS) UI translations for the combined add-on.

Only user-visible interface strings are translated.  English remains the
source language and every other locale is unaffected.
"""

# Strings Blender looks up with the generic ("*") translation context:
# property names/descriptions (including enum items), panel draw labels,
# menu entry labels and file-dialog option labels.
_UI_ZH = {
    # ----- shared / Blender terminology (kept consistent with built-in zh_HANS) -----
    "Location": "位置",
    "Rotation": "旋转",
    "Scale": "缩放",
    "Selected": "选中项",
    "Render": "渲染",
    "All": "全部",
    "Name": "名称",
    "UV Map": "UV 贴图",
    "UV Layer": "UV 层",
    "Include": "包括",
    "File Path": "文件路径",

    # ----- exporter: menu, options and descriptions -----
    "OMSI Mesh (.o3d)": "OMSI 网格 (.o3d)",
    "Apply Transforms": "应用变换",
    "Which transforms affect the export result": "哪些变换会影响导出结果",
    "Merge Materials": "合并材质",
    "Within Objects": "对象内",
    "Between Objects": "对象间",
    "Merge Materials Within Objects": "合并对象内材质",
    "Merges duplicate material slots within objects": "合并对象内重复的材质槽",
    "Merge Materials Between Objects": "合并对象间材质",
    "Merges duplicate material slots between objects": "合并对象间重复的材质槽",
    "SDK Compatibility": "SDK 兼容性",
    "Maintain compatibility with OMSI 1": "保持与 OMSI 1 兼容",
    "Animation Origin": "动画原点",
    "Include the transformation matrix for origin_from_mesh": "包含 origin_from_mesh 的变换矩阵",
    "Skin Weights": "蒙皮权重",
    "Include vertex weights for smoothskin mesh deformation": "包含用于平滑蒙皮网格变形的顶点权重",
    "Whether the selected or active for render UV map is used": "使用选中的 UV 贴图，还是激活的渲染 UV 贴图",
    "Material Output Node": "材质输出节点",
    "Material Output Node Name": "材质输出节点名称",
    "The name of the material output node to be exported": "要导出的材质输出节点名称",
    "Material Output Node Render Target": "材质输出节点渲染目标",
    "Only use material outputs that target this render engine": "仅使用面向此渲染引擎的材质输出节点",
    "Render Target": "渲染目标",
    "Get export filename from active object": "以活动对象名称作为导出文件名",
    "Use the active object's name as the export filename instead of the blend file's name":
        "使用活动对象的名称作为导出文件名，而不是 .blend 文件的名称",
    "Number of vertices or triangles in optimised mesh is too many for OMSI 1.":
        "优化后的网格顶点或三角形数量过多，超出 OMSI 1 的限制。",

    # ----- importer: model import menu and options -----
    "OMSI Model Config (*.cfg, *.sco, *.o3d)": "OMSI 模型配置 (*.cfg, *.sco, *.o3d)",
    "Import custom normals": "导入自定义法线",
    "Import the mesh normals as Blender custom split normals. This allows the original normal data to be preserved correctly but can be harder to edit later.":
        "将网格法线作为 Blender 自定义拆分法线导入。这样可以正确保留原始法线数据，但之后可能更难编辑。",
    "Import .x files": "导入 .x 文件",
    "Import .x Files": "导入 .x 文件",
    "Import DirectX text .x meshes referenced by model.cfg using the bundled parser.":
        "使用内置解析器导入 model.cfg 中引用的 DirectX 文本 .x 网格。",
    "Override text encoding (leave blank for default)": "覆盖文本编码（留空使用默认编码）",
    "If you are having issues with some letters/accents in object names not importing correctly, try adjusting this. Sometimes model cfg files are encoded with an unusual encoding scheme. This usually depends on the region/language of the computer used to make the cfg file. For western Europe try: 'cp-1252', for Eastern Europe (Cyrillic languages) try: 'cp-1251', for a full list of supported encodings check this website: https://docs.python.org/3/library/codecs.html#standard-encodings":
        "如果对象名称中的某些字母/重音字符导入后不正确，请尝试调整此项。模型 cfg 文件有时会使用不常见的编码，这通常取决于制作 cfg 文件时计算机所在的地区/语言。西欧可尝试 'cp-1252'，东欧（西里尔语系）可尝试 'cp-1251'；完整支持编码列表见：https://docs.python.org/3/library/codecs.html#standard-encodings",
    "Hide additional LODs": "隐藏额外的 LOD",
    "Hides any meshes in LODs other than the highest quality one.": "隐藏除最高质量 LOD 之外的其它 LOD 中的网格。",
    "Parent collection (leave blank for default)": "父集合（留空使用默认）",
    "When set, this will place all the imported objects in the specified collection. If a collection with the specified name does not exist, it will be created.":
        "设置后，所有导入的对象都会放入指定的集合。如果该名称的集合不存在，则会创建它。",

    # ----- importer: map tile menu and options -----
    "OMSI Map Tile (*.map)": "OMSI 地图瓦片 (*.map)",
    "Import SCOs": "导入 SCO",
    "Import the SCO files": "导入 SCO 文件",
    "Import Splines": "导入样条",
    "Import the map's splines": "导入地图中的样条",
    "Spline Tesselation Precision": "样条细分精度",
    "The minimum distance between spline segments": "样条线段之间的最小距离",
    "Spline Tesselation Curve Precision": "样条曲线细分精度",
    "The minimum sag distance between the curve and the tessellated segment. Note that this is used in combination with the above setting, whichever is lower is used by the tessellator.":
        "曲线与细分线段之间的最小矢高距离。注意此项与上面的设置配合使用，细分器会采用两者中较小的值。",
    "Centre Tile X": "中心瓦片 X",
    "When loading a global.cfg file, the x coordinate of the first tile to load.":
        "加载 global.cfg 文件时，要加载的第一个瓦片的 X 坐标。",
    "Centre Tile Y": "中心瓦片 Y",
    "When loading a global.cfg file, the y coordinate of the first tile to load.":
        "加载 global.cfg 文件时，要加载的第一个瓦片的 Y 坐标。",
    "Load Radius": "加载半径",
    "When loading a global.cfg file, how many tiles around the centre tile to load. Set to 0 to only load the centre tile, 1 loads the centre tile and it's 4 neighbours, 2 loads the centre tile and it's 8 neighbours...":
        "加载 global.cfg 文件时，围绕中心瓦片要加载多少瓦片。设为 0 只加载中心瓦片；1 加载中心瓦片及其 4 个相邻瓦片；2 加载中心瓦片及其 8 个相邻瓦片……",

    # ----- importer: map preview panel / operator options -----
    "Import Omsi Map": "导入 OMSI 地图",
    "Roadmap Mode": "路线图模式",
    "Imports trees, water and full quality splines for roadmap rendering":
        "导入树木、水体和完整质量的样条，用于路线图渲染",
    "Spline Preview Quality": "样条预览质量",
    "Clear Preview": "清除预览",
    "Map Path:": "地图路径：",
    "Preview map": "预览地图",
    "Clear map preview": "清除地图预览",
    "Load for roadmap": "加载为路线图",
    "Load tiles": "加载瓦片",
    "Tile coords x: {x} y: {y}": "瓦片坐标 x: {x} y: {y}",
}

# Operator titles and tooltips are looked up with the "Operator" context.
# These msgids are unique enough to also expose through "*" so file-dialog
# buttons and future UI paths keep the translation.
_OPERATOR_ZH = {
    "Export O3D": "导出 O3D",
    "Export selection to OMSI Mesh file (.o3d)": "将选中内容导出为 OMSI 网格文件 (.o3d)",
    "Import OMSI Model.cfg": "导入 OMSI 模型 (.cfg)",
    "Imports an OMSI model file from a CFG, SCO, or O3D file": "从 CFG、SCO 或 O3D 文件导入 OMSI 模型",
    "Import OMSI tile.map/global.cfg": "导入 OMSI 地图瓦片 (.map / global.cfg)",
    "Imports an OMSI map file from a .map/.cfg file": "从 .map/.cfg 文件导入 OMSI 地图文件",
    "Import OMSI global.cfg": "导入 OMSI global.cfg",
    "Imports an OMSI global.cfg file and generates a preview of it": "导入 OMSI global.cfg 文件并生成其预览",
}

# Panel headers ("Basic", "Advanced", "Import Omsi Map").  Blender's panel
# header lookup has used different contexts across versions, so cover the
# generic, operator and panel contexts.
_PANEL_ZH = {
    "Basic": "基本",
    "Advanced": "高级",
    "Import Omsi Map": "导入 OMSI 地图",
}


def _build_translations():
    zh = {}
    for msgid, text in _UI_ZH.items():
        zh[("*", msgid)] = text
    for msgid, text in _OPERATOR_ZH.items():
        zh[("Operator", msgid)] = text
        zh[("*", msgid)] = text
    for msgid, text in _PANEL_ZH.items():
        zh[("*", msgid)] = text
        zh[("Operator", msgid)] = text
        zh[("Panel", msgid)] = text
    return {"zh_HANS": zh}


translations = _build_translations()
