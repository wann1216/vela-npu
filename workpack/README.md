# Vela 汉化 + 本机定制「工作任务包」

> **给 AI 的一句话任务**：把上游原版 Vela（`zrprod9-cmyk/vela`）改成掌机上现在这一版
> （完整汉化 + 16 处本机定制，`0.15.7-cn2`），改完应与 `baseline/` 逐字节一致。
>
> 本包 2026-12-02 在真机（AYANEO Odin2 Portal / ArmadaOS）全链路实测：
> **原版 0.15.7 → 中文层 → 定制层 → 与本机现网 4 个文件逐字节一致**，且补丁二次运行全部 skip。

---

## 0. 先判断你属于哪种情况

| 情况 | 走哪条路 | 用时 |
|---|---|---|
| **A. 上游还是 0.15.7**，你要一份「我现在的样子」 | `./apply.sh`（L2 diff + L3 脚本），完事后再 `./verify.sh --baseline` | 3 分钟 |
| **B. 上游发了新版**（≠0.15.7） | 先按仓库根 `../UPGRADE-TEMPLATE.md` 把中文层搬到新版，再 `apply.sh --l3-only` | 半天，含人工判断 |
| **C. 只想在掌机上用，不想改造** | 别用本包，从本仓库 Release 装 `vela-cn-0.15.7-cn3.zip`（源码见 `vela-cn` 分支） | 2 分钟 |

判断版本：

```sh
python3 -c "import json;print(json.load(open('原版目录/upscale/package.json'))['version'])"
# 0.15.7  → 走 A
```

---

## 1. 三层结构（顺序不能反）

```
L1 上游原版  ──►  L2 中文层  ──►  L3 本机定制层
   zrprod9          vela-npu       本包 patches/
   release zip      的 vela-cn      vela_restore_patch.py
                    分支
```

| 层 | 内容 | 载体 | 被覆盖后 |
|---|---|---|---|
| **L1** | 插件全量：`main.py` `dist/index.js` `py_modules/` `assets/` | 上游 release `vela-X.Y.Z.zip` | — |
| **L2** | 202 词条汉化、游戏排除、系统文件包按钮、中文更新通道（`CN_REPO=wann1216/vela-npu`） | `../patches/upstream-0.15.7-to-cn3/*.patch`（4 个 unified diff）；源码在同仓库 [`vela-cn` 分支](https://github.com/wann1216/vela-npu/tree/vela-cn) | 重打 |
| **L3** | 16 处本机定制（NPU 下载提速、返回值解包、处理器预设…） | `../patches/vela_restore_patch.py`（幂等） | **必重跑** |

> ⚠️ **L3 的锚点是 L2 的中文文本**。对纯 L1 原版跑 L3 一定 `[FAIL] 找不到锚点`，
> 这不是 bug，是设计。先 L2 后 L3。

---

## 2. 包内有什么

| 文件 | 给谁看 | 内容 |
|---|---|---|
| `README.md` | AI 入口 | 本文件：决策树 + 最短路径 |
| `TASK.md` | AI | 目标状态、输入输出、边界（不许改什么）、三级验收 |
| `FEATURES.md` | AI + 人 | **现状规格书**：16 项改造 + L2 能力，逐项写「改前行为 / 改后行为 / 关键字符串 / 没改会怎样」 |
| `RUNBOOK.md` | 执行者 | 逐步操作：取原版 → L2 → L3 → 静态校验 → 部署掌机 → 回滚 |
| `PITFALLS.md` | 执行者 | 13 条踩过的坑（含本次刚修的重复插入 bug） |
| `apply.sh` | 机器 | 一键：L2 + L3 + 静态校验（不改原目录，输出到新目录） |
| `verify.sh` | 机器 | 验收：语法、16 项标记、幂等、`--baseline` 逐字节 |
| `baseline/` | 机器 | 目标状态快照（4 个文件 + `MANIFEST.sha256`），L2/L3 只改这 4 个 |

---

## 3. 最短路径（情况 A）

```sh
cd workpack

# 1) 打一版出来（不动原目录）
./apply.sh /path/to/原版解压目录 /tmp/vela-out

# 2) 验收（应输出 ALL PASS，且 4 个文件与 baseline 逐字节一致）
./verify.sh /tmp/vela-out/upscale --baseline

# 3) 装到掌机（见 RUNBOOK.md §5，注意 plugin.json 属主是 root）
```

`apply.sh` 会自动做三件事：把原版复制到输出目录 → `patch -p1` 打 4 个 L2 diff →
跑 `vela_restore_patch.py` 打 L3 → 再做一遍静态标记检查。

---

## 4. 改完应该是什么样（用户可见的 8 条）

1. 面板全中文（202 词条），无英文残留。
2. 底部只有一个「自动更新」开关 + 一段简介，**没有**「检查更新」按钮，**没有**上游那个跳到 zrprod9 的更新区块。
3. 「从 Vela 排除此游戏」在面板**最上面**，不在底部。
4. 处理器预设：默认收起，一点展开四个方块（865 / 8 Gen 2 / 8 Gen 3 / Q8）；
   点方块只**选**模板，要点「套用模板」才生效；本机芯片自动预选；新游戏首次进面板自动套一次。
5. 套用后：帧率上限按模板设（30 / 60），分辨率写进 Steam 每游戏配置（720p / 1080p），
   且**不会被窗口逻辑自动重置回全屏**。
6. 系统文件包按钮：下载 141.8MB 的 NPU 包走三个镜像轮转 + 断点续传 + sha256 校验；装好前按钮不可点（灰化）。
7. 任何后端调用失败都不再显示 `NaN 项`、开关状态也能存住（返回值解包修好了）。
8. 更新开关指向 `wann1216/vela-npu` 的 Release（不是上游）。

细节和代码位置见 `FEATURES.md`。

---

## 5. 硬约束

- **不要**为了「让结果一致」去直接覆盖 `baseline/` 的文件当实现手段——那是验收基准，不是安装包。情况 A 用它比对，情况 B 它已过期（见 `TASK.md` §4）。
- **不要**改 `plugin.json` 的 `version` 之外的元信息（`name` 必须是 `Vela`、`flags` 必须保留原值 `[]`）。
- **不要**动 `py_modules/`、`assets/`、`system/`——L2/L3 不碰它们。
- L3 脚本必须保持幂等：重复跑只能打印 `[skip]`，不能重复插入。
