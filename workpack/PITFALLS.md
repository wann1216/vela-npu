# PITFALLS — 踩过的 14 个坑

> 每条都是真机/真跑踩出来的，不是理论。标 🔴 的会直接产出「看起来对但实际坏」的文件。

---

## 1. 🔴 L3 必须先打 L2

L3 的锚点全是 L2 的中文文本（`'从 GitHub 获取（经国内镜像，约 145MB）'`、`renderCnExclude` 等）。
对纯原版跑 `vela_restore_patch.py`，第一项就崩：

```
[FAIL] 镜像列表: 找不到锚点，请检查插件版本
```

**别去改脚本凑锚点**，那是把 L3 和 L1 耦死。正确顺序永远是 L1 → L2 → L3。

---

## 2. 🔴 幂等判定要「新文本已存在就先跳过」

```python
if new and new in s:
    print(f"  [skip] {tag}: 已应用"); continue
```

少了这一段，重复运行会**再次插入**。注意先判 `new`，再判 `old`——顺序反了等于没判。

---

## 3. 🔴 锚点比替换文本短 → 多出残留行（**本包刚修的真实 bug**）

`OLD_LOOP` 原来只锚了这**一行**：

```python
"    'for u in ' + \" \".join(CN_NPU_URLS) + '; do curl -fsSL \"$u\" -o /tmp/vela-npu.sh && break; done; '"
```

但它的后面紧跟两行「默认安装」：

```python
"    'if [ -e /dev/disk/by-partlabel/dsp_a ]; then bash /tmp/vela-npu.sh --force; '"
"    'else VELA_NPU_PART=/tmp/dsp.img bash /tmp/vela-npu.sh --force; fi'"
```

而 V1/V2 的替换文本里**已经把这两行重写过了**（`--local /tmp/vela-npu.raw`）。
结果：从原版重建会留下旧的两行，命令变成「先 `--local` 装一次，再不带 `--local` 装一次」
（第二次会自己重下 141MB），**不报错，只是慢一倍**。

修法：锚点吃掉整段。

```python
OLD_LOOP = OLD_LOOP_HEAD + "\n" + OLD_LOOP_TAIL   # 三行一起
patch(MAIN, [("NPU 包下载提速", [OLD_LOOP, OLD_LOOP_HEAD, NEW_LOOP_V1], NEW_LOOP_V2)])
```

`olds` 里同时保留短锚点作为历史中间态的兜底，但**长锚点必须排第一**。

> 掌机没暴露这个 bug 是因为当初是手改的。重建才现原形——这就是「逐字节比对」的价值。

---

## 4. 🔴 同一段文本里的多处插入，合并成一个一对多锚点

「排除开关置顶」和「预设区块挂载」的插入点在同一段 JSX 里。
分开写成两个 `patch()` 调用时，第一个改完，第二个的 `old` 已经不存在 → 报 FAIL；
就算硬凑锚点，第二项的 `new in s` 判定也会因为被第一项改过而误判。

做法：

```python
patch(JS, [..., ("排除开关置顶+预设挂载", [OLD_MOUNT_EXCL, OLD_MOUNT_PRISTINE], NEW_MOUNT_FULL)])
```

一个 tag、一次替换、`olds` 列全部历史形态。

---

## 5. 锚点有先后依赖：解包补丁要在 callable 之前

`CHIP_CALLABLE` 写的是 `_cnUnwrap("cn_chip_pref")`，而 `_cnUnwrap` 是 B6 那一步加进去的。
所以 `patch(JS, [...])` 里 **B6（返回值解包）必须排在 B12（预设 callable）前面**。
现在的顺序已经是对的，别为了「看起来整齐」重排。

---

## 6. 🔴 后端 `{ok,data}` 信封 vs 前端裸读 = `NaN 项` / 开关存不住

后端统一：

```python
async def xxx(self, ...): return await self._run(fn, ...)   # → {"ok": True, "data": ...}
```

前端必须：

```js
const cnUpdAuto = _cnUnwrap("cn_update_auto");
```

`_cnUnwrap` 兼容裸值与信封两种。**新增任何 callable 都要走它**，否则就是同一个 bug 再来一次。
症状固定：界面出现 `NaN 项`、开关关掉再进又是开的、列表永远空。

---

## 7. `plugin.json` 属主是 root，`armada` 写进去就是 0 字节

loader 重启后会把 `plugin.json` 恢复成 `root:root`。用 `armada` 身份 `cat >` 会得到空文件，
而且**不报错**（重定向成功，内容被吞）。必须：

```sh
echo armada | sudo -S -p "" cp /var/tmp/plugin.json ~/homebrew/plugins/Vela/plugin.json
```

改完 `md5sum` 对一遍，别信「命令没报错」。

---

## 8. `echo pass | sudo -S` 会吃掉 stdin

`cat local.json | ssh-host 'echo armada | sudo -S -p "" tee dest'` →
密码行先进 sudo，剩下的文件内容被 `tee` 当标准输入读到的**可能是空**。
可靠姿势：**先落 `/var/tmp`，再 `sudo cp`**（不要 heredoc、不要管道直喂 sudo）。

---

## 9. `pad.sh` 管道传二进制会被毁

`sh pad.sh 'tar czf - ...' | grep ...` 之类的过滤会把二进制打成文本。
取文件用 `tar czf /var/tmp/x.tgz && base64 -w0` 单行传回，本机 `base64 -d | tar xzf --no-same-owner`。

---

## 10. 掌机上没有 node

`dist/index.js` 是 ESM（`export default`），`node --check` 直接查会报 `export` 语法错误。
做法：复制成 `.mjs` 再 `node --check`，而且**拷回本机**查（掌机无 node）。

---

## 11. `patch -q` 在某些环境里报 `invalid option -- 'q'`

本机 GNU patch 2.7.6 实测如此。用 `-s`（silent）；`--dry-run` 才是判断能不能打的正规姿势：

```sh
patch -p1 --dry-run -s < x.patch && patch -p1 -s < x.patch
```

---

## 12. 补丁脚本中途 FAIL 时，前面的项已经写盘了

`patch()` 是「一段文本一次读写」，`patch(MAIN, ...)` 和 `patch(JS, ...)` 是两次独立写入。
后端那批成功、前端那批 FAIL 时，文件处于**半改状态**。
所以：**每次只往干净目录打一次**，失败就 `rm -rf` 重来，别在残骸上续打。

---

## 13. 用编辑器改补丁脚本时，锚点要选块内唯一文本

定稿 v3 时踩过：`CHIP_UI` v1/v2 的块尾是同一句 `const renderCnExclude = () => (`
→ 用这句当 Edit 锚点会同时命中两处/命中错处。
选块内独有的字符串（如 v2 专属的提示文案）定位。

---

## 14. 更新通道的国内镜像：实测全灭，别再试

对 `api.github.com` 测了 10 个镜像 × 2 轮：`kkgithub` / `bgithub` / `ghp.ci` / `moeyy` /
`homeboyc` / `99988866` / `mirror.ghproxy` / `gitmirror` / `gitdl` / `ghfast`，结果基本
`000`（连不上）或 `403`（镜像拒绝 API）；`ghfast.top` 对 `releases/latest` **页面** 301 可用，
对 API 不行。

所以更新检查现在就是**直连 `api.github.com` + 普通 HTTP 失败重试**。
「走镜像查更新」这条已判定为不可行，**用户已明确暂停**，不要再花时间。
（下载 141MB 包体走镜像轮转是另一回事，那是有效的——见 B2。）
