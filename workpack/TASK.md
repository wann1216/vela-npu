# TASK — 把原版 Vela 改成「我现在的样子」

## 1. 目标

给定上游原版 Vela 插件目录，产出一份**可安装的插件目录**，其行为与本机现网
`0.15.7-cn2` 一致；四个被改动的代码文件在情况 A 下与 `baseline/` **逐字节一致**。

```
输入：  原版解压目录（含 upscale/main.py、upscale/dist/index.js、package.json、plugin.json）
输出：  同结构插件目录，版本号 0.15.7-cn2，16 处定制生效
```

## 2. 可观测验收（不只靠「看起来对」）

### 2.1 一级：能跑

- `python3 -m py_compile main.py` 通过
- `node --check`（复制成 `.mjs` 再查）通过——`index.js` 是 ESM，直接 check 会报 `export`
- `python3 -c "import json;json.load(open('plugin.json'))"` 通过，`name == "Vela"`

### 2.2 二级：16 项标记齐全

`verify.sh` 会逐项断言（阈值见脚本内 `EXPECT` 表）。核心几条：

| 断言 | 期望 |
|---|---|
| `main.py` 含 `ghproxy.net` | ≥ 1（镜像列表已换，不是 gh-proxy.com） |
| `main.py` 含 `getraw()` | = 1（断点续传函数） |
| `main.py` 含 `CN_REPO = "wann1216/vela-npu"` | = 1（更新通道在本仓库） |
| `main.py` 含 `def cn_chip_pref(` 与 `async def cn_chip_pref(` | 各 = 1 |
| `main.py` 含 `_cn_preset_win` | ≥ 2（定义 + 调用） |
| `dist/index.js` 含 `_cnUnwrap` | ≥ 8 |
| `dist/index.js` 含 `套用模板` | ≥ 3 |
| `dist/index.js` 含 `cnChipAutoDone` | ≥ 2 |
| `dist/index.js` 含 `jsx(UpdateSection` | **= 0**（上游更新区块已摘掉，函数体留着不算错） |
| `dist/index.js` 含 `vela-disabled` | ≥ 1 |

### 2.3 三级：逐字节

```sh
./verify.sh <输出目录>/upscale --baseline
```

四个文件与 `baseline/` 比对：`main.py`、`dist/index.js`、`plugin.json`、`package.json`。
情况 A（上游仍 0.15.7）**必须全 IDENTICAL**；情况 B（上游新版）跳过此项，只要求二级全过。

## 3. 边界（不要做）

| 不要 | 原因 |
|---|---|
| 改 `plugin.json` 的 `name` | loader 按 name 路由 callable 与面板，改了面板空白 |
| 改 `plugin.json` 的 `flags`（原值 `[]`） | 加 `root` 会换跑进程用户，本插件的路径/属主假设会变 |
| 动 `py_modules/`、`assets/`、`system/` | L2/L3 不碰；改了等于分叉上游 |
| 改 NPU 包的下载地址里的 `zrprod9-cmyk/vela` | 包是上游发的，中文版只做「怎么下得更快」，不换包源 |
| 改更新通道 `CN_REPO` | 已定 `wann1216/vela-npu`（读该仓库 `releases/latest` 第一个 zip）；镜像方案（api.github.com 走镜像）实测全灭，**暂不做** |
| 在 L3 里做「删除再插入」式改动 | 破坏幂等，第二次跑会重复插入 |

## 4. 决策点（AI 需要自己判断，默认值已给）

| 决策 | 默认 | 何时改 |
|---|---|---|
| 走 A 还是 B | A（版本 0.15.7） | 版本号 ≠ 0.15.7 → B，先移植 L2 |
| 要不要 `--baseline` 比对 | 情况 A 要比 | 情况 B 必然不一致，别比，浪费判断 |
| 后端返回的信封 | `{"ok": True, ...}` | 新增 callable 必须遵守，前端 `_cnUnwrap` 依赖它 |
| 预设默认档 | 按 SOC 自动：865=30帧/720p、8G2=60帧/720p、8G3/Q8=60帧/1080p | 用户明确要别的档位时改 `CHIP_PREF_FN` 里的表 |

## 5. 交付物清单

- [ ] 输出目录可被 `verify.sh` 全绿
- [ ] `git diff` 只涉及 4 个文件（`main.py`、`dist/index.js`、`plugin.json`、`package.json`）
- [ ] 补丁脚本二次运行输出 16 个 `[skip]`
- [ ] 部署到掌机后：`systemctl is-active plugin_loader` = active，面板能打开，预设有四个方块
