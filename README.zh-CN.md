# Blender O3D IO Rework

[English](README.md) | **简体中文**

**Blender O3D IO Rework** 是一个面向 **OMSI 2** 模型的增强版社区分支，基于开源的
`Blender-O3D-IO` / `OMSI O3D IO` 导入导出插件。相比公开原版，它补上了两组功能：

- **自动解密**经过顶点加扰的 O3D 加密模型。
- **内置 DirectX 文本 `.x` 导入器**：直接导入 `model.cfg` 引用的 `.x` 模型，并正确
  创建材质、加载贴图，不再需要另外安装 `io_import_x`。

导入对话框中的 **Import .x files** 选项仍然保留，默认开启。

## 下载

| Blender 版本 | 安装包 | 安装方式 |
|---|---|---|
| **4.2 及以上**（4.3–4.5、5.x） | [Blender-O3D-IO-Rework-1.1.0-extension.zip](dist/Blender-O3D-IO-Rework-1.1.0-extension.zip) | 偏好设置 → Get Extensions → 菜单 → Install from Disk |
| **4.1.x** | [Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip](dist/Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip) | 偏好设置 → 插件 → Install from Disk |
| **2.79b – 3.3.x**（传统插件包） | [Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip](dist/Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip) | 2.79b：文件 → 用户偏好设置 → 插件 → 从文件安装；3.x：偏好设置 → 插件 → Install from Disk |

同一个 Blender 只安装一个 OMSI 插件即可。不要同时启用两个 OMSI 导入器。如果你
之前装过名为 `OMSI O3D IO (Import + Export)` 或 `Blender-O3D-IO-Public` 的开发版，
请先停用旧插件，再启用 **Blender O3D IO Rework**。

**当前版本：Blender O3D IO Rework 1.1.0。** 统一项目品牌后版本号重新编排，四个
Blender 版本的构建使用同一个发行号（之前现代版的 5.3.1 与 3.x 版的 1.1.8 开发版
版本号停用）。各安装包的 SHA-256 见 [dist/SHA256SUMS.txt](dist/SHA256SUMS.txt)。

## 功能

### O3D 顶点解密

- 还原 O3D v4–v7 加密文件中的顶点位置、法线和 UV。
- 支持 `key == 0` 的两种固定种子（flags 第 2 位为 0 / 1）、非零 key 以及 alternative
  encryption seed。
- 加密模块同时提供反向变换，Blender 3.x 的导出路径
  `export_o3d(..., encrypted=True)` 已接入该模块。
- 不再依赖私有的 `o3d_crypto.py`。

### DirectX `.x` 导入

- 支持 OMSI 使用的文本 DirectX 格式（`xof 0302txt 0032` / `xof 0303txt 0032`）。
- 解析 `Frame` 层级和 `FrameTransformMatrix` 变换。
- 顶点、面、逐角法线、UV、材质列表均可导入，也支持 `{Material_1}` 这类顶层命名
  材质引用。
- `SkinWeights` 会被导入为顶点组（不会生成骨架/armature）。
- 复用原有的 `model.cfg` 材质系统，因此 `[matl]`、透明、灯光贴图等设置对 `.x`
  网格同样生效。
- `.x` 材质默认双面显示；有效的 `MeshNormals` 会使用平滑着色。

### 贴图与解析修复

- 贴图扩展名不匹配时，会用相同文件名尝试其他 OMSI 常用格式。例如 O405 的 `.x`
  中写的是 `wheels.png`，实际贴图却是 `Texture/wheels.tga`，现在能自动找到。
- 修复带蒙皮 O3D 的骨骼列表数量和骨名解析（包括
  `GN92_articul_bellows_*.o3d`）。
- 扩展名识别不区分大小写，`.X` 引用也能识别。

### 原有功能

- OMSI `.o3d`、`.cfg`、`.sco` 模型导入，`.map` 瓦片导入及 O3D 导出（1.1.0 现代包
  自带 O3D 导出器，3.x 包包含 Blender-O3D-IO-Public 原有导出器）。
- 继承上游插件的 LOD、材质配置和 OMSI 材质/节点系统。

## 安装

### Blender 4.2 及以上

1. 下载 `dist/Blender-O3D-IO-Rework-1.1.0-extension.zip`。
2. 打开 **编辑 → 偏好设置 → Get Extensions**。
3. 点右上角下拉菜单，选择 **Install from Disk…**。
4. 选中 ZIP 文件（不要解压），启用 **Blender O3D IO Rework**。

### Blender 4.1

1. 下载 `dist/Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip`。
2. 打开 **编辑 → 偏好设置 → 插件**。
3. 打开下拉菜单 → **Install from Disk…**，选择 ZIP，然后启用
   **Blender O3D IO Rework**。

### Blender 2.79b – 3.3.x

1. 下载 `dist/Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip`。
2. Blender 2.79b 使用 **文件 → 用户偏好设置 → 插件 → 从文件安装…**；
   Blender 3.x 使用 **编辑 → 偏好设置 → 插件 → Install from Disk…**。
3. 启用 **Blender O3D IO Rework**。

> 更新已加载的插件后，请**完全退出并重新打开 Blender**，再重新导入文件。只在当前
> 会话里重新导入仍然会使用旧代码。

## 使用

1. 在 Blender 中选择 **文件 → 导入 → OMSI Model Config (*.cfg, *.sco, *.o3d)**。
2. 选择 `model.cfg`（例如 `MAN_NL_NG/Model/model_EN92.cfg` 或
   `O405/Model/model_o405.cfg`）。
3. 保持 **Import .x files** 勾选；原有自定义法线、隐藏额外 LOD 等选项仍可正常使用。
4. Blender 4.x/5.x 切换到 **材质预览 / Material Preview** 查看贴图；Blender 2.79b
   把视图着色切换为 **Textured / 纹理**，或用经典的 **Blender Render** 引擎渲染。

O3D 文件只要头部包含加密 key 就会自动解密；`[mesh]` 中引用的 `.x` 文件会直接导入，
不需要额外选项。

## 验证

本次整合已在 MAN NL/NG、Scania Citywide GN14、O405、Toyota Echosport 等 OMSI 2
模型集上验证。

- **325 / 325** 个加密 O3D 文件解密后的顶点与参考解码器逐位一致（float32），
  0 个不一致、0 个失败。
- 对已安装 OMSI `Vehicles` 目录下全部 **1779** 个 `.x` 文件做解析扫描，全部成功；
  唯一的零顶点网格是 `OTOKAR_KENT_LF_V2_8K/Model/otokar/kokpit2.x`，其 `Mesh`
  块本身为空。
- 使用集成的 Blender 3.x 导出器把 `EN92_wagenkasten.o3d` 重新加密后，得到与原游戏
  文件**逐字节相同**的 242,508 字节 O3D。
- **Blender 2.79b**（从传统 ZIP 全新安装）：完整 EN92 `model_EN92.cfg` 导入 210 个
  网格、71454 个顶点；前车门可见，经典 Blender Internal 引擎能渲染出车身贴图。
  Toyota 导入 8/8 个 `.x` 网格（4924 顶点、5426 面）且都有贴图；O405 2/2 个 `.x`
  车轮成功找到 `wheels.tga`、`wheelf.tga`；Scania GN14 导入 41/41 个 `.x` 有贴图
  网格。O3D 与 cfg 导出也成功完成，导出的 O3D 可被重新解析。
- **Blender 3.3.21**：`Toyota_Echoverso/model/model.cfg` 的 8/8 个 `.x` 全部导入
  （4924 顶点、5426 面、9 个材质槽）；Scania Citywide GN14 导入 41 个 `.x` 和
  233 个 O3D；`O405/model_o405.cfg` 的 2 个 `.x` 前轮均成功加载 `wheels.tga` 和
  `wheelf.tga`。
- **Blender 4.1.1**：EN92 正常解密导入，包围盒范围为
  `(-1.275, -5.874, 0.194)` 到 `(1.275, 5.836, 2.989)`；Toyota 8/8 个 `.x` 有贴图；
  O405 2/2 个 `.x` 有贴图；Scania 41/41 个 `.x` 有贴图。4.1 传统 ZIP 也在一个
  全新的 Blender 4.1.1 用户目录中从磁盘安装并启用成功。
- **Blender 5.3.1**（以扩展形式安装）：EN92 解密后包围盒正确；Toyota 8/8 个 `.x`
  有贴图；O405 2/2 个 `.x` 有贴图；Scania 41/41 个 `.x` 有贴图。同时修复了
  Blender 5.3 对无效 O3D 拓扑设置自定义法线时的崩溃（改为先校验网格，再赋法线）。
  从 **1.0.1** 起修复了完整 EN92 前车门透明问题：在网格校验移除无效面前就保留每个面的
  材质索引；诊断渲染确认车门已重新可见。
- Blender 4.2–5.2 没有逐一运行测试；它们与已测试的 Blender 4.1.1、5.3.1 使用同一套
  现代代码。

## 范围与已知限制

- 内置 `.x` 读取器只支持**文本** DirectX `.x`，不支持二进制 `.x`。本次扫描到的
  OMSI 2 安装中所有 `.x` 文件均为文本格式。
- 动画、`MeshVertexColors`、`DeclData` 等扩展块会跳过；`SkinWeights` 只转换为
  Blender 顶点组，不创建骨架。
- 本次新增的是 `.x` 导入功能和材质处理，不包含新的 `.x` 导出器。
- 贴图查找会搜索模型的 `texture` 目录及上级目录。本机安装中，被引用 `.x` 材质的
  1312 条贴图引用有 1303 条可按文件名匹配；3 辆车中的 9 条引用在磁盘上完全没有
  对应文件，因此这些材质仍会没有贴图。
- 本项目不是上游官方发行版。再分发时请保留原作者署名和许可证声明。

## 致谢与许可证

- **Blender-O3D-IO-Public**：Adam/Thomas Mathieson 及贡献者，
  <https://github.com/space928/Blender-O3D-IO-Public>（GPL-3.0；`dds_loader`
  组件为 MIT）。
- **OMSI O3D IO 5.3.0** 组合版导入/导出移植：Nathan Burnham（Road-hog123）、
  Adam/Thomas Mathieson、Blender 5.3 移植者等；导入器 GPL-3.0-only，导出器
  Apache-2.0。1.1.0 包已在 `source/` 内保留原许可证文件。
- 感谢以上作者的倾情开发与伟大的开源精神，没有你们的付出就没有如今OMSI模组圈的繁荣。
- O3D 顶点加扰行为依据公开的 OMSI loader / `omsi-o3d` 参考实现重写，加密模块是
  独立的 Python 实现。
- openOMSI 项目及 `docs/FORMATS.md`：<https://github.com/openOMSI-org/openOMSI>

本仓库包含多种许可证的组件。请查看 [LICENSE](LICENSE)（GPL-3.0）、
[LICENSE-APACHE-2.0.txt](LICENSE-APACHE-2.0.txt)、
[LICENSE-MIT-dds_loader.txt](LICENSE-MIT-dds_loader.txt) 和
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。本仓库新增的整合代码按 GPL-3.0
提供。

## 仓库结构

```text
README.md / README.zh-CN.md   英文 / 中文说明
CHANGELOG.md                  版本记录
RELEASE_NOTES.md              建议的 GitHub Release 文本
dist/                         可直接上传的 release 资产及校验和
source/blender-4.1plus/     现代导入/导出器源码（Blender 4.1+）
source/blender-3.x/           旧版 Blender 2.79–3.x 插件源码
```
