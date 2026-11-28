# 01 · 博丽神社全境 (Hakurei Shrine Precinct) — v1.1.0

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](../LICENSE)
[![Release](https://img.shields.io/badge/Release-v1.1.0-hakurei-shrine-red.svg)](https://github.com/yezhiyuan535/Gensokyo-Architecture-Project/releases/tag/v1.1.0-hakurei-shrine)

> **幻想乡建筑项目（Gensokyo Architecture Project）** 首个开源完整建筑境域资产。`v1.1.0` 精修版全面消除全主体建筑侧面/顶部穿模与屋谷接面破损，重做低矮切妻渡廊下与 4 道高精度曲面拟合暗铜屋谷槽，并彻底升级后院流造小祠堂 **`M09_Hokora`**（零穿瓦三层曲脊 + 2 件 2K 烘焙精雕挂件与守社双狐）。

---

## 开发版本

[查看 v1.4.0 第一轮减面记录及验收结果](v1.4.0/README.md)。

## 下载资产包（分为两大独立包 · [GitHub Releases](https://github.com/yezhiyuan535/Gensokyo-Architecture-Project/releases/tag/v1.1.0-hakurei-shrine)）

| 资产包 | 文件名 | 大小 | 内含格式与内容 | 直接下载 |
| :--- | :--- | :---: | :--- | :---: |
| **包 1 · 博丽神社完整总装包** | `01_Hakurei_Shrine_Full_Precinct_v1.1.0.zip` | **460.84 MiB** | 全境总装 `Hakurei_Shrine_Precinct_Full`（`.blend` / `.glb` / `.fbx`）+ 独立连体主体建筑群 `Hakurei_Shrine_Complex_Unified`（`.blend` / `.glb` / `.fbx`）+ 数据清单与 CC BY 4.0 协议 | [点击下载包 1](https://github.com/yezhiyuan535/Gensokyo-Architecture-Project/releases/download/v1.1.0-hakurei-shrine/01_Hakurei_Shrine_Full_Precinct_v1.1.0.zip) |
| **包 2 · 14 大模块化零件拆件包** | `02_Hakurei_Shrine_Modular_Parts_v1.1.0.zip` | **594.01 MiB** | 25 个独立拆件模块（M01~M14，涵盖建筑、鸟居、手水舍、发光石灯笼、狛犬、壁挂龙口、锦鲤/圣莲、精修小祠堂及 2K 烘焙雕花注连绳/守社双狐、古井、拱桥、山池与林木），均含轻量化 `.blend` 与 `.glb`（详见 [PARTS_INDEX.md](PARTS_INDEX.md)） | [点击下载包 2](https://github.com/yezhiyuan535/Gensokyo-Architecture-Project/releases/download/v1.1.0-hakurei-shrine/02_Hakurei_Shrine_Modular_Parts_v1.1.0.zip) |

<details>
<summary>SHA-256 校验值</summary>

- `01_Hakurei_Shrine_Full_Precinct_v1.1.0.zip`: `b7ac0ef6a0973e483123d635de81fec80fe7049c1393cb10e11443dad810ab5e`
- `02_Hakurei_Shrine_Modular_Parts_v1.1.0.zip`: `a045fa86c4affaf7a4a6201cf89cfde8ba58952670c59820b4a6f5204f107c21`

</details>

---

## v1.1.0 最新白天全景与精修局部实拍 (Cycles PBR)

### 白天全景篇（山巅鸟瞰 / 参道大鸟居 / 前庭主体建筑群 / 后院圣域全景）
![Hakurei Shrine Daytime Panoramic](renders/19_Hakurei_Daytime_Panoramic_4views.jpg)

### 白天局部特写篇（唐破风雕花 / 精修流造小祠堂双狐 / 壁挂青铜龙口 / 神池瀑布游鱼圣莲）
![Hakurei Shrine Daytime Details](renders/20_Hakurei_Daytime_Details_4views.jpg)

### 精修流造小祠堂 `M09_Hokora` 四视角近景特写
![Hakurei Shrine Hokora Masterwork](renders/18_Hokora_Masterwork_Audit_4views.jpg)

### 全主体建筑零穿模屋谷接面与屋顶核验
![Hakurei Shrine Roof Junctions](renders/16_Roof_Junctions_Audit_4views.jpg)
![Hakurei Shrine Building Sides Tops](renders/17_Building_Sides_Tops_Audit_4views.jpg)

### 傍晚与黄昏三时辰氛围摄影
![Hakurei Shrine Late Afternoon](renders/14_Hakurei_LateAfternoon_Bangwan_Photos.jpg)
![Hakurei Shrine Dusk](renders/15_Hakurei_Dusk_Huanghun_Photos.jpg)

### 全境水景与室内外贯通
![Hakurei Shrine Water Garden](renders/12_Water_Garden_Masterwork_4views.jpg)
![Hakurei Shrine Passages and Interiors](renders/08_Passages_And_Interiors_Audit_4views.jpg)

---

## 核心技术规格 (`PRECINCT_MANIFEST.json`)

- **占地尺度**：56m × 62m 山顶神社全境（Z-Up，单位：米；原点位于拜殿前中轴地面）
- **网格体量**：`143` 网格对象（`61` 独立共享网格）| **`348,288` 独立三角面**（实例化总渲染面数 **`467,109`**）
- **材质与纹理**：`49` 套去重 CC0 PBR 材质 / `138` 张全打包贴图（抗平铺白川砂与 2048px 三材复合苔藓草地、哑光日式熏瓦、2K 白川御影石狛犬与守社双狐、雕花桧木注连绳摇铃、氧化铜绿古青铜龙口、无影清澈山泉透射水体）
- **室内外可通行与零穿模体检**：**12/12 室内外通道射线贯通**（拜殿→币殿→掏空奥本殿→渡廊下→社务所灵梦榻榻米茶室），**11 座发光石灯笼**（10 座春日灯笼 + 1 座临池雪见灯笼），**0 屋顶穿瓦、0 负缩放镜像对象、0 FBX 材质警告**。

---

## 引擎导入指南 (Blender / UE5 / Unity / Godot)

1. **单根层级**：总装资产分别收口于单一根节点 `Hakurei_Shrine_Precinct_Root`（全境）与 `Hakurei_Shrine_Complex_Root`（连体建筑群），可直接整体移动或缩放。
2. **Alpha 透贴材质**：导入 UE5 / Unity / Godot 后，请将 `Mat_Card_shrine_door`、`Mat_Card_shrine_window`、`Mat_Foliage_CedarNeedles`、`Mat_Foliage_SakuraBlossom` 设置为 **Alpha Clip / Masked（阈值 `0.45`）+ 双面渲染（Two-Sided）**。
3. **清澈水面阴影设置**：在实时引擎中，建议关闭 `M11_Pond_Water` 与 `M04_Chozuya_Water` 的阴影投射（Cast Shadows = Off），以便自然光穿透水面照亮水下锦鲤与湿鹅卵石池底。
