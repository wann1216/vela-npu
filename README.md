# Vela 中文版（Steam 掌机 / 骁龙）

> **分支说明**：本目录是 [`wann1216/vela-npu`](https://github.com/wann1216/vela-npu) 的 **`vela-cn` 分支**，
> 与那里的 `main` 分支同仓库不同分支：
>
> | 分支 | 内容 |
> |---|---|
> | `main` | NPU 补丁包：改版 `fsr4npud`、开机补启 unit、37 张图清单、`patches/` 恢复补丁、`workpack/` 任务包 |
> | **`vela-cn`（本分支）** | Vela 插件源码本体：汉化、排除游戏、系统文件包按钮、中文更新通道 |
>
> 两个分支历史独立（本分支带着原 `vela-cn` 仓库的完整提交历史）。日常改插件走本分支，
> 只在发新版时把 zip 发到 Release。原 `wann1216/vela-cn` 仓库暂时保留，见文末「关于旧仓库」。

**上游项目**：[zrprod9-cmyk/vela](https://github.com/zrprod9-cmyk/vela) · **GPL-3.0**
本仓库是 **v0.15.7** 的**中文化与功能增补**，不含原始二进制资源（`assets/` 体积过大，请从上游 release 获取）。

## 相对上游改了什么

| 改动 | 说明 |
|---|---|
| **完整汉化** | `dist/index.js` 内置词条（202 条）全部译为中文；面板内硬编码文案（标签页、状态圆点、提示语）同步翻译 |
| **排除游戏** | 面板底部新增「排除此游戏」开关，写入 `~/.local/share/vela/exclude.json`；被排除的 appid 在 `apply_model` 入口直接跳过，Vela 不再介入 |
| **系统文件包按钮** | 面板底部新增「安装系统文件包」，一键执行上游官方安装脚本（`install-vela-npu.sh`，约 145MB，需联网），用于补齐 NPU 运行环境 |

## 安装

```bash
# 1. 取上游完整包（含 assets，必须）
curl -L -o vela.zip https://github.com/zrprod9-cmyk/vela/releases/download/v0.15.7/vela-0.15.7.zip
unzip -q vela.zip -d /tmp/vela

# 2. 用本仓库的两个文件覆盖
cp dist/index.js /tmp/vela/upscale/dist/index.js
cp main.py       /tmp/vela/upscale/main.py
cp plugin.json   /tmp/vela/upscale/plugin.json

# 3. 装进 Decky（先备份旧版）
cd /var/home/$USER/homebrew/plugins
tar -czf /tmp/Vela-backup.tar.gz Vela
rm -rf Vela && cp -r /tmp/vela/upscale Vela

# 4. 重载
sudo systemctl restart plugin_loader.service
```

## 目录

```
dist/index.js          汉化 + 新增区块（排除游戏 / 系统文件包）
main.py                新增 excluded_list / excluded_set / npu_install 与排除守卫
plugin.json            中文描述
tools/build_vela_cn.py 生成脚本（把术语表灌进 index.js）
tools/vela-zh.json     202 条中文词条
```

## 许可

上游 Vela 插件本体为 **GPL-3.0**，本仓库的修改（词条、脚本、增补功能）同样以 **GPL-3.0** 发布，见 `LICENSE`。
Vela 名称与原始实现版权归 [zrprod9-cmyk](https://github.com/zrprod9-cmyk) 及贡献者所有。
第三方组件许可见上游 `assets/licenses/`。

## 已知限制与解决办法：缺 dsp 分区

上游 `install-vela-npu.sh` 第 2 步要从 `dsp` 分区（`/dev/disk/by-partlabel/dsp_a`）读取
DSP shell 与 C++ 运行时。**AYN Odin 2 Portal / Armada OS 7.2.6 没有这个分区标签**，直接跑会报：

```
Vela NPU: FAILED - no dsp partition /dev/disk/by-partlabel/dsp_a
```

**解决办法**（本项目已内置到「安装系统文件包」按钮）：

这 3 个文件本机已在 `/usr/lib/rfsa/adsp`，用它们拼一个 ext4 镜像当作 dsp 分区，
再用 `VELA_NPU_PART=/tmp/dsp.img` 跑安装器即可：

```bash
ADSP=/usr/lib/rfsa/adsp
dd if=/dev/zero of=/tmp/dsp.img bs=1M count=32 status=none
mkfs.ext4 -F -q /tmp/dsp.img
mkdir -p /tmp/dspmnt && mount -o loop /tmp/dsp.img /tmp/dspmnt
mkdir -p /tmp/dspmnt/cdsp
cp $ADSP/fastrpc_shell_unsigned_3 $ADSP/libc++.so.1 $ADSP/libc++abi.so.1 /tmp/dspmnt/cdsp/
umount /tmp/dspmnt
VELA_NPU_PART=/tmp/dsp.img bash install-vela-npu.sh --force
```

实测（2026-12-02）：**包 26 装成功，全部 NPU 图集校验通过**，
面板显示 `on the NPU`。安装器自带哈希校验，文件不符只会警告不影响使用。

## 更新通道（重要）

插件的「自动检查更新」读 `api.github.com/repos/wann1216/vela-npu/releases/latest`（`main.py` 的 `CN_REPO`），
取该 release 里**第一个 `.zip` 资产**。

因此发新版时必须：**在本仓库发 Release（带 zip 资产）**，而不是只推分支。
本仓库 `main` 分支下另有 NPU 包的发布（`sysfiles-1` 等，没有 zip 资产），
所以发插件版时必须保证插件版是**最新创建的那个 release**，否则更新检查会取到空资产。

版本号规则：`0.15.7-cn3` 这类带 `cnN` 后缀的版本，`_cn_ver()` 会把 `cnN` 解析成数字参与比较
（否则 `cn2` 与 `cn3` 会被当成同一版、永远提示「已是最新」）。
