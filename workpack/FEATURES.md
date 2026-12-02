# FEATURES — 现状规格书

> 「我现在的样子」的可执行描述。每一项写清：**改前 → 改后 → 关键字符串 → 没改会怎样**。
> 关键字符串是给 AI 做 grep 定位与验收用的，必须逐字匹配。

改动只落在 4 个文件：
`main.py`、`dist/index.js`、`plugin.json`、`package.json`。

---

## A. L2 中文层提供了什么（先决条件，17 项 L3 都依赖它）

| 能力 | 落点 | 关键字符串 |
|---|---|---|
| 完整汉化（202 词条） | `dist/index.js` | 面板文案全中文，无 `Upscaling`/`Frame Generation` 等英文残留 |
| 游戏排除列表 | `main.py` + `dist/index.js` | `CN_EXCLUDE`、`excluded_list`、`excluded_set` |
| 系统文件包按钮（装 NPU 包） | `main.py` + `dist/index.js` | `npu_install`、`cn_pkg_status`、`npu_state` |
| 中文更新通道 | `main.py` | `CN_REPO = "wann1216/vela-npu"`、`cn_update_check`、`cn_update_apply`、`_cn_ver`（解析 cnN 后缀） |
| 底部更新区（开关 + 简介） | `dist/index.js` | `cn_update_state`、`cn_update_auto` |
| 版本号 | `package.json` | `0.15.7-cn3`（`plugin.json` 的 `name` 仍是 `Vela`） |

L2 的载体：`../patches/upstream-0.15.7-to-cn3/` 四个 unified diff（`-p1`，路径前缀 `a/upscale/`）。
对 **0.15.7 原版** 干净应用，无一 reject。上游换版后这 4 个 diff 会漂移，需按 `../UPGRADE-TEMPLATE.md` 重做。

---

## B. L3 的 16 处定制

顺序即 `vela_restore_patch.py` 的执行顺序。**后端 5 项在前，前端 11 项在后**（前端有一项的锚点依赖后端已改）。

### B1. 后端 · NPU 安装脚本下载：镜像列表换源

- **改前**：`ghfast.top` / `gh-proxy.com` / 直连 三源
- **改后**：`ghfast.top` / `ghproxy.net` / 直连
- **为什么**：实测 `gh-proxy.com` 对 `releases/latest/download` **0/3 全灭**；`ghproxy.net` 约 2/3 可用
- **关键字符串**：`CN_NPU_URLS`、`ghproxy.net`
- **没改**：下载脚本时约 1/3 概率直接失败，用户看到「三个镜像都拿不到安装脚本」

### B2. 后端 · NPU 包下载提速（141.8MB 那一坨）

- **改前**：一行 `for u in $URLS; do curl ... && break; done`，下完直接 `bash /tmp/vela-npu.sh --force`
- **改后**：三段式
  1. **脚本**：3 轮 × 3 源轮转，每源 `--retry 2`，下来后校验 `> 8000 字节` 且含 `no dsp partition` 标记才算成功
  2. **包体**：从脚本里解析 `VER` / `IMAGE_SHA256`，自己拼 `vela-npu-sysext-$VER.raw` 地址，
     `getraw()` 做 **断点续传**（`-C -`）+ **卡死弃源**（`--speed-limit 50000 --speed-time 12`，连续 12 秒低于 50KB/s 就换源）+ 3 轮 × 3 源
  3. **安装**：`sha256sum -c` 校验通过后才 `bash /tmp/vela-npu.sh --force --local /tmp/vela-npu.raw`（不再让安装脚本自己再直连一次）
- **关键字符串**：`getraw()`、`--local /tmp/vela-npu.raw`、`-gt 100000000`
- **没改**：线路抖动时干等（安装脚本里那条直连 curl 无超时控制），或反复从头下 141MB

### B3. 后端 · 处理器预设存储 `cn_chip_pref`（只读/写，不套用）

- **改前**：无此函数
- **改后**：`def cn_chip_pref(chip=None, appid=None, res=None)`，一个函数三用
  - 全 `None` → 返回 `{ok, chip, apps}`
  - 给 `chip` → 记住本机处理器档
  - 给 `appid` + `res` → 记下「这个游戏被预设设成什么分辨率」
- **持久化**：`~/.local/share/vela/cn-update.json`（`CN_PREF`），与更新开关共用同一份配置
- **关键字符串**：`def cn_chip_pref(`、`CN_PREF`、`"apps"`

### B4. 后端 · 预设分辨率不被重置 `_cn_preset_win`

- **改前**：`game_state` 的 `window_fix` 看到「窗口不是全屏」就自动改回全屏 → 预设设的 720p 窗口一秒被推翻
- **改后**：`_cn_preset_win(appid, win)` 比对 `cn-update.json` 里记的分辨率；命中就**豁免** `window_fix`
- **关键字符串**：`_cn_preset_win`（定义 1 处 + 调用 1 处，共 2）
- **没改**：套用模板后画面又变回全屏，用户以为「预设没生效」——这是本项最大的坑

### B5. 后端 · 暴露 callable

- **改后**：`async def cn_chip_pref(self, chip=None, appid=None, res=None): return await self._run(cn_chip_pref, chip, appid, res)`
- **约定**：`_run` 返回 `{"ok": True, "data": ...}` 信封 → 前端必须用 `_cnUnwrap` 解
- **关键字符串**：`async def cn_chip_pref(`

---

### B6. 前端 · 返回值解包 `_cnUnwrap`（修「NaN 项 / 开关存不上」）

- **改前**：`const cnUpdAuto = callable("cn_update_auto");` 然后直读 `r.auto` / `r.list`
  但后端统一返回 `{ok, data}`，于是 `r.list.length` = `undefined` → 界面显示 `NaN 项`，
  开关读到的 `auto` 永远是 `undefined` → 打开后再进又是关的
- **改后**：`_cnUnwrap(name)` 包装：调 callable → 若 `r && r.ok && r.data !== undefined` 就返回 `r.data`，否则原样返回；
  兼容后端两种返回形态（裸值 / 信封）
- **关键字符串**：`_cnUnwrap`（≥ 8 处）、`cnUpdApply`
- **没改**：`NaN 项`、开关状态存不住、排除列表读不出来

### B7. 前端 · 禁用按钮 CSS

- **改后**：`.vela-btn.vela-disabled` 系列用 `!important` 压掉 `gpfocus` 的高亮
  （否则手柄焦点一落到灰按钮上就被刷成可点样式，用户以为能点）
- **关键字符串**：`vela-disabled`（≥ 1）
- **没改**：装好包后「系统文件包」按钮看着可点，点了没反应

### B8. 前端 · 禁用按钮 class

- 按钮 `className` 拼接里加 `done ? "vela-disabled" : ""`
- **关键字符串**：同 B7（class 与 CSS 同名，靠数量区分：CSS 1 处 + class 1 处 ≥ 2 更保险）

### B9. 前端 · 齐全说明文案

- **改前**：`done ? "无需操作" : "从 GitHub 获取（经国内镜像，约 145MB）"`
- **改后**：`done ? "无需操作（按钮变灰属正常）" : "从 GitHub 获取（经国内镜像，约 145MB）"`
- **为什么**：用户看到灰按钮以为坏了，这一句解释省掉一轮答疑
- **关键字符串**：`无需操作（按钮变灰属正常）`

### B10. 前端 · 摘掉上游更新区块

- **改前**：渲染 `SP_JSX.jsx(UpdateSection, { up: up }), `
- **改后**：整段删除（`UpdateSection` 函数体保留，不做无用删除）
- **为什么**：上游区块的更新地址指 `zrprod9-cmyk/vela`，会把中文版覆盖回英文原版
- **关键字符串**：`jsx(UpdateSection` **必须 = 0**（注意断言是调用处，不是函数名）
- **没改**：面板出现两个「更新」，且点上游那个会毁掉汉化

### B11. 前端 · 排除开关从底部移走

- **改后**：`renderCnExclude()` 从原挂载位（`PanelSectionRow` 之后）摘掉，改由 B16 统一挂到最上面
- **关键字符串**：`renderCnExclude`（定义 1 + 调用 1）
- **没改**：排除开关在底部、又在顶部，出现两个

### B12. 前端 · 预设 callable + 常量

- **改后**：`const cnChipPref = _cnUnwrap("cn_chip_pref");`
- **关键字符串**：`cn_chip_pref`（前端 1 处）

### B13. 前端 · 预设状态与加载（Hooks）

- **改后**：`cnChipSel` / `cnChipMsg` / `cnChipAutoDone` 三个 state；
  进面板时读 `cn_chip_pref()` 拿 `chip`，再按 `gs.device.soc` 自动预选；
  **新游戏自动套一次**由 `cnChipAutoDone` 标记控制（手动调过就不再覆盖）
- **关键字符串**：`cnChipSel`、`cnChipAutoDone`（各 ≥ 2）
- **没改**：每次进面板都重置，或者每进一次就覆盖用户手动调的值

### B14. 前端 · 预设区块（v3 定稿：四方块 + 一个按钮）

- **结构**：收起态一行「处理器预设 · 当前：8 Gen 2（60 帧 · 720p）」→ 点开出现四个方块
- **四个模板**（`CN_CHIPS`）：

  | key | 名称 | 帧率上限 `cap` | 分辨率 `res` |
  |---|---|---|---|
  | `865` | 865 | 30 | `1280x720` |
  | `8gen2` | 8 Gen 2 | 60 | `1280x720` |
  | `8gen3` | 8 Gen 3 | 60 | `Default`（= 1080p） |
  | `q8` | Q8 | 60 | `Default` |

- **交互**：点方块只**选中**（`active: sel === c.key`，提示「已选择…点『套用模板』应用到本游戏」），
  点**唯一的**「套用模板」按钮才真正执行 `cnChipApply`
- **自动预选**（`cnChipAuto`）：`SM8550`/`QCS8550`→`8gen2`；`SM8650`→`8gen3`；`SM8750`/`SM8850`→`q8`；其他→`865`
- **套用动作**：`cnChipPref(key, appid, res)` 记偏好 → `setOverride(res)` 写 Steam 每游戏分辨率 →
  `toggleNpuFg(fg, mult, cap)` 设帧率上限（`fg_cap`）
- **关键字符串**：`套用模板`（≥ 3：常量/提示/按钮）、`CN_CHIPS`
- **没改**：没有预设功能，用户每个游戏手动调帧率+分辨率

### B15. 前端 · 排除开关置顶 + 预设挂载（一对多锚点）

- **改后**：面板最上面是「从 Vela 排除此游戏」开关，紧接处理器预设区块；
  底部**只留**更新开关 + 简介
- **为什么合并成一项**：两处插入点在同一段文本里，分开打会互相破坏幂等判定（见 `PITFALLS.md` #4）
- **关键字符串**：`renderCnExclude()` 出现在预设区块**之前**

---

## C. 与用户对话里定过的口径（别自作聪明改回去）

1. 「检查更新（有新版自动安装）」按钮**去掉**，只保留简介 + 自动更新开关。
2. 「从 Vela 排除此游戏」放**最上面**。
3. 处理器预设：**四方块保留**（用来选模板），**套用只留一个按钮**。
4. 本机芯片**自动识别并预选**；新游戏未手动调过时**自动套一次**。
5. 帧率 = `fg_cap`；分辨率 = Steam 每游戏 `ResolutionOverride`（1080p 写 `"Default"`）。
6. 更新通道指 `wann1216/vela-npu` 的 Release（读 `releases/latest` 第一个 `.zip`）；国内镜像方案**暂停**（api.github.com 走镜像实测全灭，别浪费时间）。
