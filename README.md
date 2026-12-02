# Vela NPU 补丁包（Armada OS 掌机）

[Vela](https://github.com/zrprod9-cmyk/vela)（Decky 插件，按游戏做超分）的**可分发包**。
除了插件本体，还带了 Vela 上游没有、但 **NPU 超分与补帧**必须的系统部件，装完即用。

面向 Odin 2 Portal / SM8550 / Adreno 740 / v73 NPU 这类机器。

## 两个分支

| 分支 | 是什么 | 谁在用 |
|---|---|---|
| **`main`**（默认） | NPU 补丁包：改版 `fsr4npud`、开机补启 unit、37 张图清单、`patches/` 恢复补丁、`workpack/` 任务包 | 装机、修 NPU、升级上游 |
| **[`vela-cn`](https://github.com/wann1216/vela-npu/tree/vela-cn)** | Vela 插件**源码本体**：汉化（202 词条）、排除游戏、系统文件包按钮、中文更新通道 | 改插件代码、发插件新版本 |

两个分支历史独立（`vela-cn` 带着原 `wann1216/vela-cn` 仓库的完整提交历史，从 580e90f 起）。
**改插件 → 切到 `vela-cn` 分支；改 NPU/系统件 → 留在 `main`。**

> **要把上游原版 Vela 改成「现在这一版」（汉化 + 16 处本机定制）？**
> 用 [`workpack/`](workpack/README.md)：给 AI 读的任务包，`./workpack/apply.sh 原版目录 输出目录`
> 一条命令搞定，`./workpack/verify.sh 输出目录 --baseline` 验收（2026-12-02 实测与掌机现网逐字节一致）。

## 包里多了什么（上游没有）

| 部件 | 装到 | 作用 |
|---|---|---|
| `fsr4npud-t8` | `/var/lib/vela-npu-fix/` | 支持 `FSR4NPUD_HVX_THREADS` 的 NPU 守护进程。原版在这台机器上 **3/4 线程算错**，本版固定 2 线程 |
| `vela-npu-boot.service` | `/etc/systemd/system/` | sysext 合并后**补启动** `vela-npu`。sysext 自带的 unit 进不了开机事务，开机后 NPU 会不可用 |
| `zz-vela-npu-thread2.conf` | `/etc/systemd/system/vela-npu.service.d/` | drop-in：固定 2 线程 + 图清单 22→**37**，多出来的包括 **Universal NPU Upscaler / FrameGen** 和下面那 5 张 sysfiles 图 |

`patches/bootstrap.py` 会在插件首次加载时自动安装这三样（**幂等**：逐字节比对，内容没变就不动，
只有守护进程或 drop-in 变了才重启 `vela-npu`，避免打断正在跑的游戏）。

## 系统文件（Release `sysfiles-1`）

Vela 面板里有一个 **「补齐系统文件」** 按钮。它从本仓库的 Release `sysfiles-1`
下载 5 张 NPU 图，装到 `/var/lib/extensions/vela-npu-extra/`（sysext，`/usr` 只读），
再 `systemd-sysext refresh` 叠加生效。

这 5 张是 **非 QAT 的原图**，比 QAT 版快一截（package 23 里没有，package 25 才有）。
缺了它们 Vela 会 fallback 到 QAT 版，**每帧多 3~4 ms**。

| 文件 | 大小 | 用途 |
|---|---:|---|
| `qsr_m2x_540_d2s2.bin` | 233,472 | 通用超分 540p→1080p |
| `qsr_m2x_360_d2s2.bin` | 167,936 | 通用超分 360p→720p |
| `sesr_m11_540_d2s2_fast.bin` | 368,640 | Ultra 540p 快速版 |
| `sesr_xl_540_aimet_c64.bin` | 823,296 | Ultra 540p 高画质 |
| `mlfi_fused_320_w8a8.bin` | 7,069,696 | 帧生成 fused 320 |

> ⚠️ **只放 .bin 不够，`--graphs` 白名单必须包含这 5 个图名。**
> 守护进程按白名单开 socket，不在名单里的图**根本不会加载**，症状是「文件明明装上了，
> 但帧率没变化」。`zz-vela-npu-thread2.conf` 里已补到 37 个图名（含这 5 个），
> 如果你自己改过 drop-in，请确认这一项。

面板上的按钮行为：**缺件时白底可点**；**文件齐全后变灰、不可点**（不缺就不给一个点了没用的按钮）。

## 安装

### 方式一：交给 WorkBuddy

下载 Release 里的 `Vela-0.13.0-npu-full.zip`，解压后对 AI 说：

> 读 `<解压目录>/WORKBUDDY.md`，按里面的步骤装完并验证，把 `bootstrap` 状态和 `Vela ready` 发我。

`WORKBUDDY.md` 是给 AI 的可执行 runbook：前置检查 → 装系统件 → 装插件 → 验证 → 失败处理 → 回滚。

### 方式二：手动

```bash
unzip Vela-0.13.0-npu-full.zip && cd Vela-0.13.0-npu-full
sudo bash install.sh
```

### 方式三：只要插件

Release 里还有 `Vela-0.13.0-npu.zip`，Decky → 设置 → 开发者 → 从 zip 安装。

## Release 清单

| Tag | 资产 | 大小 | 说明 |
|---|---|---:|---|
| `v0.15.7-cn3` | `vela-cn-0.15.7-cn3.zip` | 50,855 | **最新**：插件中文版（`releases/latest` 指向它，插件自动更新读这个） |
| `v0.15.2-zh` | `vela-0.15.2-zh.zip` | 20,176,700 | 旧中文版（上游 0.15.2 打底） |
| `v0.13.0-npu` | `Vela-0.13.0-npu-full.zip` | 21,375,390 | 旧版：插件 + 系统件 |
| `v0.13.0-npu` | `Vela-0.13.0-npu.zip` | 21,544,519 | 旧版：只要插件 |
| `sysfiles-1` | 上面那 5 个 `.bin` | 合计 8.7 MB | 供面板「补齐系统文件」按钮下载（**已标 prerelease**） |

> ⚠️ **发布约定**：插件自动更新读 `releases/latest`，而 `latest` 取「最新创建的非 prerelease 发布」。
> 所以**任何不带插件 zip 的发布（`sysfiles-1` 这类资产包）都要勾上 prerelease**，
> 否则它会抢占 `latest`，让插件更新检查拿到空资产。`sysfiles-1` 已按此标记，
> 直链 `releases/download/sysfiles-1/<文件>` 不受影响（实测 200）。

## 校验

```bash
# 仓库内文件（在仓库根目录执行）
sha256sum -c SHA256SUMS

# Release 资产（先下载到当前目录，再对照 SHA256SUMS.release）
sha256sum -c SHA256SUMS.release
```

`SHA256SUMS` 只列仓库里真实存在的文件，`SHA256SUMS.release` 列 Release 资产。
两者分开是因为 `sha256sum -c` 遇到不存在的文件会直接报错退出。

## 前提

系统要有 `armada-vela-npu` 扩展（Armada OS 镜像自带）：

```bash
ls /usr/lib64/vela-npu/fsr4npud   # 存在就行
```

QNN 运行时（`/usr/lib64/vela-npu` 约 166MB、`/usr/lib/rfsa/adsp` 约 140MB）**不在本包里**，
由系统扩展提供，包内只做存在性检查。

## 回滚

```bash
sudo bash uninstall.sh
```

删掉 drop-in 后 `vela-npu.service` 回到 sysext 自带的原版守护进程与默认线程数。

## 结构

```
WORKBUDDY.md            给 AI 的安装 runbook
UPGRADE-TEMPLATE.md     上游发新版后的升级模版（九步流程 + 三层架构 + 坑清单，照抄即可）
INSTALL.md              给人看的说明
install.sh / uninstall.sh
SHA256SUMS              仓库内文件校验清单
SHA256SUMS.release      Release 资产校验清单
system/npu-fix/         改版 NPU 守护进程
system/systemd/         开机补启 unit + 线程数/图清单 drop-in
patches/bootstrap.py    插件内负责自动安装上述部件
patches/extras.py       插件内「补齐系统文件」按钮的后端（改过：下载重试 + SHA256 校验）
patches/vela_restore_patch.py   中文版恢复补丁（0.15.7-cn2 起插件更新会覆盖篡改，每次更新后重跑，幂等）
patches/upstream-0.15.7-to-cn3/ 中文版相对上游 0.15.7 的差异（main.py / index.js / plugin.json / package.json 四个 unified diff）
patches/README.md       插件改动的说明与重装恢复步骤
workpack/               ★ 工作任务包：让 AI 把原版 Vela 改成「现在这一版」
  README.md               入口：情况判断（同版本/新版/只要能用）+ 最短路径
  TASK.md                 目标、三级验收、边界、决策默认值
  FEATURES.md             现状规格书：16 处定制逐项「改前→改后→关键字符串→没改会怎样」
  RUNBOOK.md              逐步执行：取原版 → L2 → L3 → 静态校验 → 部署掌机 → 回滚
  PITFALLS.md             14 条坑（含「锚点比替换文本短 → 多出残留行」的真实 bug）
  apply.sh / verify.sh    一键改造 / 验收（幂等检查 + 逐字节比对）
  baseline/               目标状态快照（4 个文件 + MANIFEST.sha256）
docs/vela-preset-preview.html   面板「处理器预设」效果（四方块选模板 + 单按钮套用）
docs/vela-update-fix-report.html 0.9→0.13 更新失败排查与修复记录
```

### 中文版恢复补丁做了什么

`patches/vela_restore_patch.py` 在插件更新后把改动重新打回去（**幂等**，已打过会跳过），共 7 组、16 处实现
（逐项规格见 [`workpack/FEATURES.md`](workpack/FEATURES.md)）：

1. 下载镜像换成可用的 `ghfast.top` / `ghproxy.net` / 直连（`gh-proxy.com` 已失效），3 轮 × 3 源 + 校验
2. 禁用态按钮加 `.vela-disabled { … !important }`，防 `.gpfocus` 把灰底刷成白底看起来可点
3. 「补齐系统文件」的文案齐全性修正
4. 删掉「系统」页上游 `UpdateSection`（点了会装回上游版、覆盖中文版）
5. 面板底部改为「自动检查更新」开关 + 简介（指向 `wann1216/vela-npu` 的 Release），「从 Vela 排除此游戏」置顶
6. `_cnUnwrap` 解包后端 `{ok, data}` 信封（不解包会出现开关存不上、按钮出现 `NaN` 项）
7. **处理器预设**：按本机 SOC 自动预选模板，四方块只用来选模板、「套用模板」一个按钮套到当前游戏
   （865 = 30 帧 720p、8 Gen 2 = 60 帧 720p、8 Gen 3 / Q8 = 60 帧 1080p；新游戏「原封未动」时自动套一次）

```sh
# 参数是插件目录，默认 /var/home/armada/homebrew/plugins/Vela
sudo python3 patches/vela_restore_patch.py
# 其它用户/路径：
sudo python3 patches/vela_restore_patch.py /home/<user>/homebrew/plugins/Vela
sudo systemctl restart plugin_loader
```

脚本幂等：已应用的改动会跳过（按「目标片段已在文件里」判定），重复跑只输出「完成」。
**插件每次更新都会覆盖这些改动，更新后必须重跑一遍。**


sysfiles 的 5 个 `.bin` **不在仓库里**（8.7 MB 二进制，放 Release 更合适），
路径为 `releases/download/sysfiles-1/<文件名>`。

## 许可

插件本体沿用上游 **GPL-3.0-only**；本包的补丁件同许可。
