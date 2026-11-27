# 01 · 博丽神社全境 (Hakurei Shrine Precinct) — v1.0.0

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](../LICENSE)
[![Release](https://img.shields.io/badge/Release-v1.0.0-hakurei-shrine-red.svg)](https://github.com/yezhiyuan535/Gensokyo-Architecture-Project/releases/tag/v1.0.0-hakurei-shrine)

> **幻想乡建筑项目（Gensokyo Architecture Project）** 首个开源完整建筑境域资产。本版为初步完结 v1.0.0 公开预览版，后续将结合社区与审评反馈持续迭代精修。

---

## 下载资产包（分为两大独立包 · [GitHub Releases](https://github.com/yezhiyuan535/Gensokyo-Architecture-Project/releases/tag/v1.0.0-hakurei-shrine)）

| 资产包 | 文件名 | 大小 | 内含格式与内容 | 直接下载 |
| :--- | :--- | :---: | :--- | :---: |
| **包 1 · 博丽神社完整总装包** | `01_Hakurei_Shrine_Full_Precinct_v1.0.0.zip` | **440.06 MiB** | 全境总装 `Hakurei_Shrine_Precinct_Full`（`.blend` / `.glb` / `.fbx`）+ 独立连体主体建筑群 `Hakurei_Shrine_Complex_Unified`（`.blend` / `.glb` / `.fbx`）+ 数据清单与 CC BY 4.0 协议 | [点击下载包 1](https://github.com/yezhiyuan535/Gensokyo-Architecture-Project/releases/download/v1.0.0-hakurei-shrine/01_Hakurei_Shrine_Full_Precinct_v1.0.0.zip) |
| **包 2 · 14 大模块化零件拆件包** | `02_Hakurei_Shrine_Modular_Parts_v1.0.0.zip` | **572.06 MiB** | 23 个独立拆件模块（M01~M14，涵盖建筑、鸟居、手水舍、发光石灯笼、狛犬、壁挂龙口、锦鲤/圣莲、小祠堂、古井、拱桥、山池与林木），均含轻量化 `.blend` 与 `.glb`（详见 [PARTS_INDEX.md](PARTS_INDEX.md)） | [点击下载包 2](https://github.com/yezhiyuan535/Gensokyo-Architecture-Project/releases/download/v1.0.0-hakurei-shrine/02_Hakurei_Shrine_Modular_Parts_v1.0.0.zip) |

<details>
<summary>SHA-256 校验值</summary>

- `01_Hakurei_Shrine_Full_Precinct_v1.0.0.zip`: `200d058f6dc0c7625fb9eb9a24c24a622f0e438ebb51d1fef3f0435f9e7a09ef`
- `02_Hakurei_Shrine_Modular_Parts_v1.0.0.zip`: `bc9fba3597f0464957a9bd174e891b0e1b77513904c516cd60beb70d1b33543b`

</details>

---

## 三时辰实景与水景渲染预览 (Cycles PBR)

### 白天 · 清朗初夏晴日
![Hakurei Shrine Daytime](renders/13_Hakurei_Daytime_Photos.jpg)

### 傍晚 · 鎏金斜阳暖暮
![Hakurei Shrine Late Afternoon](renders/14_Hakurei_LateAfternoon_Bangwan_Photos.jpg)

### 黄昏 · 紫绯逢魔时刻与全境灯火
![Hakurei Shrine Dusk](renders/15_Hakurei_Dusk_Huanghun_Photos.jpg)

### 全境水景与池泉回游庭园（叠石瀑布 / 锦鲤圣莲 / 壁挂青铜龙口 / 古井）
![Hakurei Shrine Water Garden](renders/12_Water_Garden_Masterwork_4views.jpg)

### 室内外贯通与全境航拍
![Hakurei Shrine Aerial Overview](renders/01_Precinct_Aerial_Overview_4views.jpg)
![Hakurei Shrine Passages and Interiors](renders/08_Passages_And_Interiors_Audit_4views.jpg)

---

## 核心技术规格 (`PRECINCT_MANIFEST.json`)

- **占地尺度**：56m × 62m 山顶神社全境（Z-Up，单位：米；原点位于拜殿前中轴地面）
- **网格体量**：`140` 网格对象（`58` 独立共享网格）| **`315,324` 独立三角面**（实例化总渲染面数 **`434,145`**）
- **材质与纹理**：`47` 套去重 CC0 PBR 材质 / `131` 张全打包贴图（抗平铺白川砂与 2048px 三材复合苔藓草地、哑光日式熏瓦、2K 白川御影石狛犬、氧化铜绿古青铜龙口、无影清澈山泉透射水体）
- **室内外可通行与灯光**：**12/12 室内外通道射线贯通**（拜殿→币殿→掏空奥本殿→渡廊下→社务所灵梦榻榻米茶室），**11 座发光石灯笼**（10 座春日灯笼 + 1 座临池雪见灯笼，内置自发光火袋与实景暖光 `POINT` 光源），**0 负缩放镜像对象、0 FBX 材质警告**。

---

## 引擎导入指南 (Blender / UE5 / Unity / Godot)

1. **单根层级**：总装资产分别收口于单一根节点 `Hakurei_Shrine_Precinct_Root`（全境）与 `Hakurei_Shrine_Complex_Root`（连体建筑群），可直接整体移动或缩放。
2. **Alpha 透贴材质**：导入 UE5 / Unity / Godot 后，请将 `Mat_Card_shrine_door`、`Mat_Card_shrine_window`、`Mat_Foliage_CedarNeedles`、`Mat_Foliage_SakuraBlossom` 设置为 **Alpha Clip / Masked（阈值 `0.45`）+ 双面渲染（Two-Sided）**。
3. **清澈水面阴影设置**：在实时引擎中，建议关闭 `M11_Pond_Water` 与 `M04_Chozuya_Water` 的阴影投射（Cast Shadows = Off），以便自然光穿透水面照亮水下锦鲤与湿鹅卵石池底。
