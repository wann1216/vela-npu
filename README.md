# Vela NPU 补丁包（Armada OS 掌机）

[Vela](https://github.com/zrprod9-cmyk/vela)（Decky 插件，按游戏做超分）的**可分发包**。
除了插件本体，还带了 Vela 上游没有、但 **NPU 超分与补帧**必须的系统部件，装完即用。

面向 Odin 2 Portal / SM8550 / Adreno 740 / v73 NPU 这类机器。

## 包里多了什么（上游没有）

| 部件 | 装到 | 作用 |
|---|---|---|
| `fsr4npud-t8` | `/var/lib/vela-npu-fix/` | 支持 `FSR4NPUD_HVX_THREADS` 的 NPU 守护进程。原版在这台机器上 **3/4 线程算错**，本版固定 2 线程 |
| `vela-npu-boot.service` | `/etc/systemd/system/` | sysext 合并后**补启动** `vela-npu`。sysext 自带的 unit 进不了开机事务，开机后 NPU 会不可用 |
| `zz-vela-npu-thread2.conf` | `/etc/systemd/system/vela-npu.service.d/` | drop-in：固定 2 线程 + 图清单 22→32，多出来的包括 **Universal NPU Upscaler / FrameGen**，就是给非 FSR 游戏超分和补帧用的 |

`patches/bootstrap.py` 会在插件首次加载时自动安装这三样（**幂等**：逐字节比对，内容没变就不动，
只有守护进程或 drop-in 变了才重启 `vela-npu`，避免打断正在跑的游戏）。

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
INSTALL.md              给人看的说明
install.sh / uninstall.sh
system/npu-fix/         改版 NPU 守护进程
system/systemd/         开机补启 unit + 线程数 drop-in
patches/bootstrap.py    插件内负责自动安装上述部件
```

## 许可

插件本体沿用上游 **GPL-3.0-only**；本包的补丁件同许可。
