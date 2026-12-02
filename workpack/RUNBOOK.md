# RUNBOOK — 逐步执行

> 全部命令在 2026-12-02 对 **上游 0.15.7** 实测跑通，最终与掌机现网逐字节一致。
> 约定：`$SRC` = 原版解压目录，`$OUT` = 输出目录，`$PACK` = 本包目录（`workpack/`）。

---

## 0. 准备

### 0.1 取原版 0.15.7

```sh
mkdir -p /var/tmp/vela-work && cd /var/tmp/vela-work
Z=https://github.com/zrprod9-cmyk/vela/releases/download/v0.15.7/vela-0.15.7.zip
for m in "https://ghfast.top/" "https://ghproxy.net/" ""; do
  curl -fL --connect-timeout 10 --max-time 300 -o vela-0157.zip "${m}${Z}" && break
done
ls -l vela-0157.zip            # 约 1~2MB；只有几百字节就是被墙页，换源
unzip -o vela-0157.zip -d orig # 解出 orig/upscale/
```

### 0.2 确认版本与目录形态

```sh
SRC=/var/tmp/vela-work/orig
python3 -c "import json;print(json.load(open('$SRC/upscale/package.json'))['version'])"
ls $SRC/upscale            # assets dist main.py package.json plugin.json py_modules
```

版本是 `0.15.7` → 走本 RUNBOOK；不是 → 先看 `../UPGRADE-TEMPLATE.md`。

---

## 1. 打 L2（中文层）

```sh
OUT=/var/tmp/vela-work/out
rm -rf "$OUT" && cp -r "$SRC" "$OUT"
cd "$OUT"

for p in "$PACK"/../patches/upstream-0.15.7-to-cn3/*.patch; do
  printf '%-22s ' "$(basename "$p")"
  if patch -p1 --dry-run -s < "$p" >/dev/null 2>&1; then
    patch -p1 -s < "$p" && echo OK
  else
    echo FAIL; patch -p1 --dry-run < "$p" 2>&1 | head -5   # 看 hunk 漂移
  fi
done
```

**四个都必须是 OK**。有一个 FAIL 就停下：说明 zip 不是 0.15.7，或解压路径不是 `upscale/`。

L2 自检：

```sh
grep -c "CN_REPO" out/upscale/main.py        # ≥ 1
grep -c "_cnUnwrap" out/upscale/dist/index.js # 此时还是 0（L3 才加）
python3 -c "import json;print(json.load(open('out/upscale/package.json'))['version'])"  # 0.15.7-cn2
```

---

## 2. 打 L3（16 处定制）

```sh
python3 "$PACK"/../patches/vela_restore_patch.py "$OUT/upscale"
```

期望输出：**16 行 `[ok]` + `完成`**，顺序如下（后端 5 → 前端 11）：

```
[ok] 镜像列表
[ok] NPU 包下载提速
[ok] 处理器预设后端
[ok] 处理器预设方法
[ok] 预设分辨率不被重置
[ok] 底部更新区（开关+简介，自原版）
[ok] 返回值解包（修 NaN/开关不保存）
[ok] 禁用按钮 CSS
[ok] 禁用按钮 class
[ok] 齐全说明
[ok] 去掉上游更新区块
[ok] 排除开关原位移除
[ok] 处理器预设 callable
[ok] 处理器预设状态+加载
[ok] 处理器预设区块
[ok] 排除开关置顶+预设挂载
```

出现 `[FAIL] xxx: 找不到锚点` → 说明 L2 没打成功或版本不是 0.15.7（**不要**去改脚本凑锚点）。

再跑一遍，必须**全 `[skip]`**（幂等）：

```sh
python3 "$PACK"/../patches/vela_restore_patch.py "$OUT/upscale" | grep -c skip   # 16
```

> 注：如果你从**更早的本机版本**（比如只打了 V1 下载逻辑的中间态）升级，`olds` 列表里已备好
> `OLD_LOOP_HEAD` / `NEW_LOOP_V1` 两个历史锚点，同样是一次替换到位。

---

## 3. 静态校验

```sh
cd "$OUT/upscale"

# Python 语法
python3 -m py_compile main.py && echo PY_OK

# JS 语法（ESM，必须复制成 .mjs 再 check）
cp dist/index.js /tmp/vela-check.mjs && node --check /tmp/vela-check.mjs && echo JS_OK
# 掌机上没有 node —— 拷回本机查，别在掌机上找 node

# 关键标记
grep -c "getraw()" main.py                    # 1
grep -c "jsx(UpdateSection" dist/index.js     # 0  ← 必须是 0
grep -c "套用模板" dist/index.js               # ≥ 3
```

或直接：

```sh
"$PACK"/verify.sh "$OUT/upscale" --baseline
```

---

## 4. 与 baseline 比对（情况 A 必做）

```sh
"$PACK"/verify.sh "$OUT/upscale" --baseline
# 期望：main.py / plugin.json / package.json / dist/index.js 全部 IDENTICAL，末行 ALL PASS
```

不一致时按文件定位：`diff <(baseline 的) <(你的)`。常见原因见 `PITFALLS.md`。

---

## 5. 部署到掌机

> 掌机 = AYANEO Odin2 Portal（ArmadaOS）。本仓库约定用 `pad.sh` 走 SSH（`armada@`）。
> 插件目录：`~/homebrew/plugins/Vela/`

### 5.1 先备份现网

```sh
sh pad.sh 'cd ~/homebrew/plugins && tar czf /var/tmp/vela-backup-$(date +%m%d-%H%M).tgz Vela && ls -l /var/tmp/vela-backup-*.tgz | tail -1'
```

### 5.2 传文件

**不要**用 `cat file | pad.sh 'cat > dest'`（管道偶发不落盘，且 `sudo` 会吃掉 stdin）。
必要时用 base64 过桥：

```sh
cd "$OUT/upscale" && tar czf /var/tmp/vela-out.tgz main.py dist/index.js plugin.json package.json
base64 -w0 /var/tmp/vela-out.tgz > /var/tmp/vela-out.b64

sh pad.sh 'base64 -d > /var/tmp/vela-out.tgz' < /var/tmp/vela-out.b64
sh pad.sh 'cd /var/tmp && tar xzf vela-out.tgz && md5sum main.py dist/index.js'
```

### 5.3 落盘（注意属主）

`~/homebrew/plugins/Vela/plugin.json` 在 loader 重启后会变成 **root 属主**，
`armada` 用户写不进去 → 会得到 0 字节文件。必须 `sudo cp`：

```sh
sh pad.sh 'echo armada | sudo -S -p "" cp /var/tmp/main.py           ~/homebrew/plugins/Vela/main.py'
sh pad.sh 'echo armada | sudo -S -p "" cp /var/tmp/dist/index.js     ~/homebrew/plugins/Vela/dist/index.js'
sh pad.sh 'echo armada | sudo -S -p "" cp /var/tmp/plugin.json       ~/homebrew/plugins/Vela/plugin.json'
sh pad.sh 'echo armada | sudo -S -p "" cp /var/tmp/package.json      ~/homebrew/plugins/Vela/package.json'
```

校验哈希与本地一致后再重启：

```sh
sh pad.sh 'md5sum ~/homebrew/plugins/Vela/{main.py,plugin.json,package.json} ~/homebrew/plugins/Vela/dist/index.js'
md5sum "$OUT/upscale"/{main.py,plugin.json,package.json} "$OUT/upscale"/dist/index.js
```

### 5.4 重启加载器

```sh
sh pad.sh 'echo armada | sudo -S -p "" systemctl restart plugin_loader; sleep 6; systemctl is-active plugin_loader'
# active
```

面板里应能看到：顶部排除开关 → 处理器预设（收起，一行显示当前档）→ 展开四个方块 + 「套用模板」→
底部只有更新开关 + 简介。

### 5.5 功能抽查（3 条最小回归）

1. 点开预设 → 四个方块，本机档已高亮（Odin2 Portal = SM8550 → **8 Gen 2**）
2. 选另一个档 → 只变提示文案，**不改**任何东西；点「套用模板」→ 提示「已套用…（输出分辨率下次启动生效）」
3. 重进面板 → 选择被记住（`~/.local/share/vela/cn-update.json` 里有 `chip` / `apps`）

---

## 6. 回滚

```sh
sh pad.sh 'cd ~/homebrew/plugins && tar xzf /var/tmp/vela-backup-<时间>.tgz && echo armada | sudo -S -p "" chown -R root:root Vela && echo armada | sudo -S -p "" systemctl restart plugin_loader'
```

或直接重装本仓库 Release 的 `vela-cn-0.15.7-cn3.zip`（最稳）。
