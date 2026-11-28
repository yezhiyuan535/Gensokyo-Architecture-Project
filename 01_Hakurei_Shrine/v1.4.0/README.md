# 博丽神社 v1.4.0

第一轮减面清理。此次删除完全埋在不透明实体中的面、表面属性一致的同向重复面和零面积面。全境、连体建筑及受影响的 10 个独立零件均已重导出。

| 三角面 | v1.3.1 | v1.4.0 | 减少 |
| --- | ---: | ---: | ---: |
| 全境含实例 | 570,577 | 520,234 | 50,343（8.8%） |
| 去重网格 | 444,212 | 394,629 | 49,583（11.2%） |

去重网格共删除 39,833 个埋在实体内部的面、4,892 个重复面和 4,858 个零面积面。

## 验收

- 七个固定机位的 14,112 条首表面射线均在 0.5 毫米容差内一致。
- 旧版和新版共有 155 个网格实例，实例变换一致。剩余 GLB 三角面的位置、绕序、UV 和材质与 v1.3.1 一致。
- 原有 12 条通行检查、社务所 119 条接地检查及 Godot 角色胶囊神池双向通行全部通过。

[总装清单](PRECINCT_MANIFEST.json) · [分零件减面明细](validation/hidden_faces_report.json) · [可见表面对照](validation/visible_surface_comparison.json)

![博丽神社 v1.4.0 七视角验收](renders/Hidden_Faces_Review.jpg)

## 模型与工具

该快照对应本地项目目录 **hakurei_shrine_precinct_v1_4**。final_precinct 保存全境和连体建筑的 Blender、GLB、FBX，modules 保存 25 套 Blender 和 GLB 零件。[模型 SHA-256 清单](ASSET_CHECKSUMS.sha256)涵盖这 56 个模型文件，路径相对于该项目目录。

在 v1.3.1 的零件副本中复现这一轮清理时，使用 Blender 5.3 对应的 bpy Python 环境及 NumPy，并把零件目录作为脚本的第一个参数。脚本就地更新传入目录中的对应 Blender 与 GLB 文件，并输出分零件统计。[减面脚本](tools/remove_hidden_precinct_faces.py)
