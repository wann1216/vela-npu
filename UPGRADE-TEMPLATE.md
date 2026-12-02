# Vela 升级模版：上游发新版后照此执行

> 上游 [zrprod9-cmyk/vela](https://github.com/zrprod9-cmyk/vela) 发布新版后，按本文把三层改动
> 搬到新版、发布中文版、更到掌机。
> 全部命令在 2026-12-02 对 **v0.15.7** 实测走通：原版 → 中文层 → 补丁层 → **与掌机现网逐字节一致**。

## 0. 三层架构（顺序不能反）

| 层 | 是什么 | 放在哪 | 上游更新后 |
|---|---|---|---|
| **L1 上游原版** | 插件全量：`main.py`、`dist/index.js`、`py_modules/`、`assets/` | 上游 release `vela-X.Y.Z.zip` | 换新版 |
| **L2 中文层** | 完整汉化（202 词条）+ 排除游戏 + 系统文件包按钮 + 中文更新通道 | **源码在本仓库 `vela-cn` 分支**（原 `wann1216/vela-cn` 仓库已并入并删除）；发布包在本仓库 Release（**只含 4 个代码文件**，zip 内带 `upscale/` 前缀）；diff 快照 `patches/upstream-0.15.7-to-cn3/` | 被覆盖 → 重打 |
| **L3 补丁层** | 16 处本机定制（清单见 §4） | `patches/vela_restore_patch.py`（幂等） | 被覆盖 → **必重跑** |

覆盖链：**L1 ← L2 ← L3**。
⚠️ L3 的锚点是 L2 的中文文本——**对纯 L1 原版跑会 `[FAIL] 找不到锚点`**（实测）。先 L2 后 L3。

## 1. 九步流程

### ① 下载上游新版（镜像概率性抽风，三源轮转）

```bash
V=0.15.8   # ← 新版号
for m in ghfast.top ghproxy.net ""; do
  curl -fL --connect-timeout 15 --retry 2 -o vela-$V.zip \
    "https://${m:+$m/}https://github.com/zrprod9-cmyk/vela/releases/download/v$V/vela-$V.zip" && break
done
unzip -t vela-$V.zip >/dev/null && echo ZIP_OK
# 官方校验（release 自带 .sha256 资产，格式 `hash  文件名`）
curl -fsSL -o vela-$V.zip.sha256 \
  "https://github.com/zrprod9-cmyk/vela/releases/download/v$V/vela-$V.zip.sha256" \
  && sha256sum -c vela-$V.zip.sha256
```

> 实测（2026-12-02）：ghfast 对 20MB 超时、ghproxy.net 通（~200KB/s）；小文件两镜像都可能超时，多试或直连。

### ② 解包 + 看上游改了什么

```bash
unzip -q vela-$V.zip -d up-$V              # → up-$V/upscale/（保持 pristine，别在它里面改）
diff -rq up-<旧V>/upscale up-$V/upscale     # 只关心 4 个代码文件；py_modules/assets 变了 → ⑥ 打全量包
diff -u up-<旧V>/upscale/dist/index.js up-$V/upscale/dist/index.js | less
cp -r up-$V cn-$V                          # 中文层在 cn-$V 里做，up-$V 留作 base/theirs
```

**保留 `up-<旧V>` 目录**——它是 ④ 三方合并的 base。

### ③ 搬中文层（L2）：先 A 后 B

**A. 直接套旧快照**（上游没动我们改过的区域；先 dry-run）：

```bash
cd cn-$V
for p in <仓库>/patches/upstream-<旧V>-to-cn<旧N>/*.patch; do
  patch -p1 --dry-run < "$p" && patch -p1 < "$p"
done
```

**B. 三方合并**（A 有 FAIL/冲突时；ours=我们的中文版，base=旧上游，theirs=新上游）：

```bash
mkdir -p cn-$V/dist
for f in main.py plugin.json package.json; do
  git merge-file -p <旧cn>/$f        up-<旧V>/upscale/$f up-$V/upscale/$f > cn-$V/$f          || echo "$f 有冲突"
done
git merge-file -p <旧cn>/dist/index.js up-<旧V>/upscale/dist/index.js up-$V/upscale/dist/index.js \
  > cn-$V/dist/index.js || echo "index.js 有冲突"
grep -rn '<<<<<<<' cn-$V/             # 有输出 = 待人工裁：结构取 theirs（上游新代码），文案取 ours（中文）
```

**上游新增英文词条时**：对比新旧上游 `var en = { ... }` 块，把新增键补进 `vela-cn` 的
`tools/vela-zh.json`（现 202 条）——L2 是整块替换，JSON 缺键 = 新词条丢翻译。

### ④ 跑补丁层（L3）

```bash
python3 patches/vela_restore_patch.py cn-$V/upscale
# 16 项应全 [ok]；[FAIL] 找不到锚点 = 上游改了那段 → 打开脚本按上下文改锚点
#   （old 可传列表做多锚点备选；同一段文本多处插入要合并成一对锚点，别分开打）
# 再跑一遍应全 [skip]（幂等）
```

### ⑤ 校验（四道，全过才继续）

```bash
cp cn-$V/upscale/dist/index.js /tmp/chk.mjs && node --check /tmp/chk.mjs   # 前端语法
python3 -m py_compile cn-$V/upscale/main.py                                 # 后端语法
python3 patches/vela_restore_patch.py cn-$V/upscale | grep -c '\[skip\]'    # 应=16（幂等）
grep -c 'jsx(UpdateSection' cn-$V/upscale/dist/index.js                     # 应=0（上游更新区块已摘除）
```

再与上一版产物 `diff -r` 走一遍，确认差异只有「上游新改动 + 你这版的预期变化」。
标记抽查（都应 ≥1 且不比上一版少）：`_cnUnwrap`、`vela-disabled`、`自动检查更新`、
`cn_chip_pref`、`CN_REPO`、`excluded_list`。

### ⑥ 改版本号、打包

```bash
# package.json 的 version 改成 X.Y.Z-cn1（更新比较只取数字段：0.15.8-cn1 > 0.15.7-cn2 ✓）
# 小包（上游只动 4 个代码文件）——必须带 upscale/ 前缀（更新器剥首段）：
cd cn-$V && zip -r ../vela-cn-$V-cn1.zip \
  upscale/dist/index.js upscale/main.py upscale/plugin.json upscale/package.json
# ⚠️ 上游动了 py_modules/ 或 assets/ → 小包不够（代码新配资源旧），改打全量：
#   cd cn-$V && zip -r ../vela-cn-$V-cn1.zip upscale
```

### ⑦ 发布 vela-cn release

```bash
# 源码改动先提交到本仓库 vela-cn 分支：
#   git checkout vela-cn && git add -A && git commit -m "..." && git push origin vela-cn
# 再发 release（更新器读的是 release 包，不是分支）。
# tag vX.Y.Z-cnN；更新器读 releases/latest 的第一个 .zip → 一个 release 只放一个 zip
# 本机无 gh CLI，走 API（PAT 用完即弃，不落盘）：
curl -X POST -H "Authorization: Bearer $TOKEN" https://api.github.com/repos/wann1216/vela-npu/releases \
  -d '{"tag_name":"v0.15.8-cn1","target_commitish":"vela-cn","name":"Vela 中文版 0.15.8-cn1","body":"上游 0.15.8 + 汉化 + 定制"}'
# 取返回 id 后传资产（zip 内必须带 upscale/ 前缀，更新器剥首段）：
curl -X POST -H "Authorization: Bearer $TOKEN" \
  "https://uploads.github.com/repos/wann1216/vela-npu/releases/$ID/assets?name=vela-cn-0.15.8-cn1.zip" \
  --data-binary @vela-cn-0.15.8-cn1.zip
# ⚠️ 本仓库还有 sysfiles-1 等无 zip 的发布；发完务必确认 releases/latest 指向插件版：
curl -s https://api.github.com/repos/wann1216/vela-npu/releases/latest | grep -o '"tag_name": "[^"]*"' 
```

### ⑧ 掌机更新 + 重跑 L3

- 面板「系统」→「自动检查更新」（每日一次，指向 vela-cn）；或手动 scp 4 个文件覆盖。
  插件文件 armada 可写，**目录 root 不能新建文件** → 别在插件目录里 `cp .bak`，备份放 `/var/tmp/`。
- **更新后必跑 L3**（更新会把 16 处定制全覆盖掉）：
  掌机上 `python3 /var/tmp/vela_restore_patch.py`（与仓库版同步的副本），或重新 scp 仓库版过去。
- 重启加载器（**直接重启会断 SSH**）：
  `nohup sh -c "sleep 1; printf 'armada\n' | sudo -S -p '' systemctl restart plugin_loader" &`
- 验证：`curl -s http://127.0.0.1:1337/plugins/Vela/dist/index.js | wc -c` == 本地文件字节数；
  日志出现 `Vela ready`、无 Traceback；面板开关 / 处理器预设 / 排除开关逐个点一遍。

### ⑨ 回写本仓库

```bash
# 新快照（供下次升级当 A 路补丁 / B 路 ours 参考）：
D=patches/upstream-$V-to-cn1; mkdir -p "$D"
diff -u --label a/upscale/main.py --label b/upscale/main.py \
  up-$V/upscale/main.py cn-$V/upscale/main.py > "$D/main.py.patch"
# index.js / plugin.json / package.json 同理
# vela_restore_patch.py 锚点若改了 → 一起提交
# SHA256SUMS 全量重算（仓库惯例，sha256sum -c 逐文件校验）
# push：偶发 502/GnuTLS → 重试 2~4 次加 -c http.version=HTTP/1.1；
#        push 后 git ls-remote origin main 校验 SHA（失败也可能报 Everything up-to-date，别信）
```

## 2. 掌机现状基线（2026-12-02，v0.15.7-cn2 + L3）

- 插件目录 `/var/home/armada/homebrew/plugins/Vela`；备份在 `/var/tmp/vela-*.bak-*`
- 掌机补丁副本 `/var/tmp/vela_restore_patch.py`（与仓库 `patches/` 版同步）
- 标记基线：index.js `_cnUnwrap`=11、`vela-disabled`=2、`cn_chip_pref`=1、`自动检查更新`=1、
  `jsx(UpdateSection)`=0；main.py `CN_REPO`=2、`CN_NPU_CMD`=2、`excluded_list`=3
- NPU 系统包指向上游 release（`vela-npu-sysext-26.raw`，sha256 校验）；`--graphs` 白名单 **37 图**

## 3. 已知坑（每次过一遍）

1. **幂等判定**：old 是 new 的子串会重复插入 → 脚本已改为「new in s 先跳过」；删除类改动 new 传空串。
2. **同一段文本多处插入** → 合并成一对多锚点（old 传列表），分开打会互相破坏「已应用」检测。
3. **返回值信封**：后端 `_run` 统一包 `{ok,data}`，前端 cn* 裸 callable 直读信封层 →
   开关存不上 / 按钮 NaN 项 / 排除开关不亮 → 用 `_cnUnwrap` 解包（L3 已含）。
4. **`.gpfocus{background:#fff!important}`** 会把禁用态刷白 → 禁用类同优先级 `!important`（L3 已含）。
5. **插件目录 root 属主**不能新建文件 → `cp xx.bak` 会 Permission denied；备份放 `/var/tmp/`。
6. **直接 `systemctl restart plugin_loader` 断 SSH** → nohup sleep 1 后台执行。
7. **raw.githubusercontent 有 CDN 缓存** → 推完立刻用 raw 算 hash 会拿到旧内容；用 blob API 校验。
8. **`--graphs` 必须含全部图名**（现 37），少一个就 fallback QAT、每帧慢 3~4ms；
   上游加新图时同步 `system/systemd/zz-vela-npu-thread2.conf`。
9. **上游「系统」页 UpdateSection 指向上游** → 点更新会把中文版覆盖掉（L3 已摘除其渲染调用）。
10. **小包 vs 全量包**：上游动了 `py_modules/`/`assets/` 必须打全量 zip，否则代码新、资源旧。
11. **镜像全断**：`gh-proxy.com` 已死（0/3）别用；ghfast / ghproxy.net / 直连轮转，下载后务必 `unzip -t`。

## 4. L3 补丁清单（`vela_restore_patch.py`，16 处 / 幂等）

- **后端 main.py（2）**：镜像列表（gh-proxy 死 → ghfast/ghproxy/直连，3 轮 × 3 源 + 完整性校验）；
  NPU 包下载提速（镜像轮转 + `curl -C -` 断点续传 + 12s 无速度弃源 + sha256 校验后 `--local` 装）。
- **前端 dist/index.js（14）**：
  1. 处理器预设（识别本机 soc 自动预选；四方块选模板 + 「套用模板」一个按钮；
     865=30帧/720p、8G2=60帧/720p、8G3/Q8=60帧/1080p；新游戏「原封未动」自动套一次，
     手动调过的不覆盖；帧率=FG Base FPS Cap、分辨率=Steam 每游戏覆盖；预设分辨率豁免 window_fix）
  2. 底部更新区 = 「自动检查更新」开关 + 简介（指向 vela-cn，不放手动更新按钮）
  3. 返回值解包 `_cnUnwrap`（修开关存不上 / NaN 项 / 排除开关不亮）
  4. 禁用按钮灰态（CSS + class，防手柄聚焦 gpfocus 刷白）
  5. 系统文件卡片齐全文案
  6. 删上游 UpdateSection 渲染调用
  7. 「排除此游戏」开关置顶 + 预设区块挂载（一对多锚点）

## 5. 资产索引

| 东西 | 位置 |
|---|---|
| 上游原版 | `zrprod9-cmyk/vela` releases（`vela-X.Y.Z.zip` + `.sha256` + NPU sysext） |
| 中文版源码 | **本仓库 `vela-cn` 分支**（`git checkout vela-cn`；原 `wann1216/vela-cn` 仓库已并入此分支并删除） |
| 中文版发布 | **本仓库 `wann1216/vela-npu` releases**（更新通道 `CN_REPO`，读 latest 第一个 `.zip`）。⚠️ 本仓库 `main` 下还有 `sysfiles-1` 等无 zip 的发布，发插件版时务必让插件 release 成为最新创建的那个 |
| 词条表 / 汉化工具 | `vela-cn` 分支的 `tools/vela-zh.json`（202 条）、`tools/build_vela_cn.py` |
| 本仓库 | `wann1216/vela-npu`：`patches/`（L3 + L2 diff 快照）、`system/`（NPU 系统件） |
| 掌机插件 | `/var/home/armada/homebrew/plugins/Vela`；loader 日志 `journalctl -u plugin_loader` |
