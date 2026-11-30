# Vela 插件包（含 NPU 超分 / 补帧所需的系统部件）

这是 `upscale`（Vela）插件的完整可分发包。除了 Vela 本身，还带了**非 Vela 自带**、
但 NPU 超分与补帧必须的部件，装完即用。

## 包里多了什么

| 文件 | 装到哪 | 作用 |
|---|---|---|
| `assets/system/npu-fix/fsr4npud-t8` | `/var/lib/vela-npu-fix/` | 支持 `FSR4NPUD_HVX_THREADS` 的 NPU 守护进程。原版在 Odin2 Portal 上 3/4 线程算错，这个固定 2 线程 |
| `assets/system/systemd/vela-npu-boot.service` | `/etc/systemd/system/` | sysext 合并后补启动 `vela-npu`（sysext 自带的 unit 进不了开机事务，会导致开机后 NPU 不可用） |
| `assets/system/systemd/zz-vela-npu-thread2.conf` | `/etc/systemd/system/vela-npu.service.d/` | drop-in：固定 2 线程 + 图清单 22→32（含 Universal NPU Upscaler / FrameGen 图，就是给非 FSR 游戏超分和补帧用的） |

`py_modules/bootstrap.py` 会在插件第一次加载时自动把这些装好（幂等：内容没变就不动，
不会每次重启守护进程打断游戏）。

## 安装

1. **前提**：系统要有 `armada-vela-npu` 扩展（Armada OS 镜像自带）。
   验证：`ls /usr/lib64/vela-npu/fsr4npud`，有就是正常。
2. Decky → 设置 → 开发者 → **从 zip 安装插件** → 选 `Vela-<version>.zip`。
3. 重启 Decky（或重启掌机），打开 Vela 面板，日志里会看到：
   ```
   bootstrap: 已安装: fsr4npud-t8, vela-npu-boot.service, thread2 drop-in
   bootstrap: 状态 {"sysext": true, "daemon": true, ...}
   ```
4. 进游戏，在 Vela 面板里选「NPU 超分」或「NPU 补帧」。

## 卸载 / 回滚

```bash
sudo rm -f /etc/systemd/system/vela-npu-boot.service
sudo rm -f /etc/systemd/system/vela-npu.service.d/zz-vela-npu-thread2.conf
sudo rm -rf /var/lib/vela-npu-fix
sudo systemctl daemon-reload && sudo systemctl restart vela-npu.service
```

删掉 drop-in 后，`vela-npu.service` 会回到 sysext 自带的原版守护进程与默认线程数。

## 说明

- `assets/system/` 里只放小体积的补丁件（约 200KB），**不含** 300MB 级别的 QNN 运行时
  （那部分由系统扩展 `armada-vela-npu` / `armada-vela-npu-qnn` 提供）。
- 如果你在别的机型上改线程数或图清单，直接改 `zz-vela-npu-thread2.conf` 再重启 `vela-npu` 即可。
