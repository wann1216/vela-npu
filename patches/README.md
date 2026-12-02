# 对插件的改动

本目录是**上游 Vela 插件没有、但本机实测必须改的**几个文件。重装插件后请按下面的说明
把它们放回 `py_modules/`，否则会退回有缺陷的原版。

## 0. Vela 0.15.7-cn2（2026-12-02 起）用 `vela_restore_patch.py`

新版插件自带「系统文件包」按钮和排除列表，已不做 `bootstrap.py` / `extras.py` 那套。
但有两个实测问题：① `gh-proxy.com` 镜像 0/3 全断，安装脚本抓不到；② 手柄聚焦时
`.vela-tile.gpfocus` 的 `background:#fff !important` 会把「齐全后灰化禁用」的按钮刷白，
看起来像还能点。用幂等补丁脚本一次修好：

```bash
P=~/homebrew/plugins/Vela
cp main.py $P/main.py.bak-before-patch
cp dist/index.js $P/dist/index.js.bak-before-patch
python3 patches/vela_restore_patch.py "$P"
echo armada | sudo -S -p '' systemctl restart plugin_loader
```

脚本做三件事：镜像换成 `ghfast.top` / `ghproxy.net` / 直连并 3 轮 × 3 源重试（下载后
校验脚本体积和关键标记）；给禁用按钮加 `.vela-disabled` 类与同优先级 `!important` 灰态；
齐全时文案补「按钮变灰属正常」。重复执行会跳过已应用的改动。
**插件每次更新都会覆盖这些改动，更新后必须重跑。**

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
