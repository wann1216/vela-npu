# 对插件的改动

本目录是**上游 Vela 插件没有、但本机实测必须改的**几个文件。重装插件后请按下面的说明
把它们放回 `py_modules/`，否则会退回有缺陷的原版。

## 0. Vela 0.15.7-cn2（2026-12-02 起）用 `vela_restore_patch.py`

新版插件自带「系统文件包」按钮和排除列表，已不做 `bootstrap.py` / `extras.py` 那套。
但有三个实测问题：① `gh-proxy.com` 镜像 0/3 全断，安装脚本抓不到；② 手柄聚焦时
`.vela-tile.gpfocus` 的 `background:#fff !important` 会把「齐全后灰化禁用」的按钮刷白，
看起来像还能点；③ 面板底部的更新开关没了（新版只剩每天一次 toast），而「系统」页里的
上游更新区块指向 `zrprod9-cmyk/vela`，点更新会把中文版覆盖成上游版。用幂等补丁脚本一次修好：

```bash
P=~/homebrew/plugins/Vela
cp main.py $P/main.py.bak-before-patch
cp dist/index.js $P/dist/index.js.bak-before-patch
python3 patches/vela_restore_patch.py "$P"
echo armada | sudo -S -p '' systemctl restart plugin_loader
```

脚本做七件事：镜像换成 `ghfast.top` / `ghproxy.net` / 直连并 3 轮 × 3 源重试（下载后
校验脚本体积和关键标记）；**141.8MB 的 NPU 包也走镜像轮转 + 断点续传 + 12 秒无速度弃源**，
从脚本里读包名和 sha256、校验过后 `--local` 交给安装脚本（原来大包是脚本内直连 GitHub
一条 curl 干等，实测 ghfast 58 秒 / 2.5MB/s，断点续传中途失败不丢已下部分）；给禁用按钮加 `.vela-disabled` 类与同优先级 `!important` 灰态；
齐全时文案补「按钮变灰属正常」；**删掉指向上游的 UpdateSection**（防自动更新覆盖中文版）；
底部更新区 = 「自动检查更新」开关 + 简介（2026-12-02 定稿：不要手动更新按钮，开关走
`cn_update_*`、指向 `wann1216/vela-npu` 的 Release）；**「从 Vela 排除此游戏」开关移到面板最上面**；**「处理器预设」**（v3 定稿：识别本机
处理器自动预选模板，四方块保留用于选模板（865=30帧/720p、8 Gen 2=60帧/720p、
8 Gen 3=60帧/1080p、Q8=60帧/1080p），「套用模板」收成一个按钮；打开新游戏且设置原封未动
时自动套用一次，手动调过的不覆盖；帧率=FG Base FPS Cap、分辨率=Steam 每游戏分辨率覆盖；
预设分辨率不再被 window_fix 自动重置回全屏；芯片选择记住为本机默认并按 device.py 的 soc
自动识别）；
**返回值解包 `_cnUnwrap`**——后端 `_run` 统一包 `{ok,data}`，而中文版的 cn* 调用用裸
`callable` 直读 `r.auto`/`r.list`/`r.installed`，全读在信封层（undefined），症状是
「自动更新开关存不上/进面板就是关」「按钮显示更新剩下的 NaN 项」「排除开关不亮、
装完按钮不变灰」。解包后这些全部恢复正常。
重复执行会跳过已应用的改动（脚本能从「原版」和「旧按钮版」两种状态收敛到定稿版）。
**插件每次更新都会覆盖这些改动，更新后必须重跑。**

参考事实（2026-12-02 实测）：NPU 系统包指向上游 `zrprod9-cmyk/vela` 的
`vela-npu-sysext-26.raw`（141.8MB，安装脚本自带 sha256 校验），装好后 5 项全绿、
37 个图齐全、守护进程 `backend qnn` 在跑——包本身没问题，问题只在面板提示与更新指向。

## 1. `main.py`（三行调用，旧版 0.15.4）

`_main()` 开头加了一段调用（其余代码未改）：

```diff
     async def _main(self):
         home, settings = decky.DECKY_USER_HOME, decky.DECKY_PLUGIN_SETTINGS_DIR
+        # 首次加载时补齐 NPU 超分/补帧需要的系统件（自定义守护进程、开机补启 unit、线程数 drop-in）
+        try:
+            import bootstrap
+            bootstrap.ensure_system(decky.logger.info, decky.logger.error)
+        except Exception as e:  # noqa: BLE001
+            decky.logger.error(f"bootstrap: {e}")
```

## 2. `bootstrap.py`（旧版 0.15.4）

随插件放到 `py_modules/bootstrap.py`。从 `system/` 读三个系统件装到系统里，
逐字节比对、幂等，内容没变就不动。

## 3. `extras.py`（旧版 0.15.4，面板「补齐系统文件」按钮的后端）

随插件放到 `py_modules/extras.py`。**这是改过的版本**，原版有三个实测出来的问题：

| 问题 | 原版行为 | 本版 |
|---|---|---|
| 下载源 | 三个源各试**一次** | 3 轮 × 3 源轮转，任一成功即止 |
| 镜像 | `ghproxy.net` + `gh-proxy.com` | `ghproxy.net` + `ghfast.top`（`gh-proxy.com` 实测 0/3 全断，剔除） |
| 校验 | 只比字节数 | 字节数 + **SHA256**（`SYS_SHA256`，5 个文件全有） |

**为什么必须改**：到 GitHub 的线路是**概率性** TLS 中断，不是稳定的通或断。
2026-12-01 实测单次成功率：直链 3/5、`ghproxy.net` 2/3、`ghfast.top` 2/3、`gh-proxy.com` 0/3。
原版三源各一次，5 个文件整套只有约八成能装完；用户会随机遇到「下载失败：xxx.bin」。

只比大小也挡不住**镜像返回 HTML 错误页**和 **CDN 半截缓存** —— 这两种情况大小可能凑巧对，
但内容已经坏了，装进去 NPU 会加载失败。SHA256 能拦住。

## 重装插件后的恢复步骤

```bash
P=~/homebrew/plugins/Vela
cp patches/bootstrap.py $P/py_modules/
cp patches/extras.py    $P/py_modules/
# main.py 的三行调用按上面 diff 手工加回
sudo systemctl restart plugin_loader
```

然后看面板：系统文件卡片应显示 `5/5 已就位`，按钮为灰色（不缺件）。

## 上游升级时怎么用本目录

上游 `zrprod9-cmyk/vela` 发新版后的完整流程（下载 → 搬中文层 → 跑本补丁 → 校验 → 打包发布 →
掌机更新 → 回写仓库）见仓库根 **`UPGRADE-TEMPLATE.md`**。本目录两个资产在流程里的角色：

- `vela_restore_patch.py` —— 流程第 ④ 步，在中文层之上打本机定制（16 处，幂等）。
- `upstream-0.15.7-to-cn3/*.patch` —— 中文层（vela-cn 分支 0.15.7-cn3）对上游原版的 diff 快照，流程第 ③ 步的
  「A 路直接套用」；上游改动大时改走「B 路三方合并」（模版 ③B）。
