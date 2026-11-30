# WorkBuddy 安装指令：Vela（NPU 超分 / 补帧）

> 这份文件是给 **WorkBuddy**（掌机面板里的助手，或电脑上的 WorkBuddy）读的。
> 你在一台 **Armada OS 掌机**上，任务是：把本包里的 Vela 插件和它依赖的系统件完整装好，并验证通过。
> 每步都要看输出再往下走；任何一步失败，按「失败处理」停住并如实报告，不要假装成功。

## 0. 前置检查（只读，不改系统）

```bash
uname -m                                  # 期望 aarch64
test -d /usr/lib64/vela-npu && echo SYSEXT_OK || echo SYSEXT_MISSING
systemctl is-active plugin_loader          # 期望 active（Decky 已装）
id -u                                      # 0 表示 root 直跑；非 0 则下面命令前加 sudo
```

判定：
- `SYSEXT_MISSING` → **停止**。本机没有 `armada-vela-npu` 系统扩展，NPU 超分/补帧无法工作。
  告诉用户：先升级 Armada OS（该扩展随镜像下发），不要继续装。
- `plugin_loader` 不是 active → **停止**。先让用户装好 Decky Loader。

## 1. 安装系统件（自定义 NPU 守护进程 + 开机补启 + 线程数 drop-in）

```bash
sudo install -Dm755 system/npu-fix/fsr4npud-t8 /var/lib/vela-npu-fix/fsr4npud-t8
sudo install -Dm644 system/systemd/vela-npu-boot.service /etc/systemd/system/vela-npu-boot.service
sudo install -Dm644 system/systemd/zz-vela-npu-thread2.conf /etc/systemd/system/vela-npu.service.d/zz-vela-npu-thread2.conf
sudo systemctl daemon-reload
sudo systemctl enable --now vela-npu-boot.service
sudo systemctl restart vela-npu.service
```

校验（三条都要成立）：

```bash
systemctl is-enabled vela-npu-boot.service     # enabled
systemctl is-active vela-npu.service           # active
ls -l /var/lib/vela-npu-fix/fsr4npud-t8        # 文件存在，可执行
```

## 2. 安装 Vela 插件（Decky）

包内 `plugin/Vela-*.zip` 的根目录就是 `upscale/`，直接解到 Decky 插件目录：

```bash
sudo python3 - <<'PY'
import glob, zipfile, os, shutil
z = glob.glob("plugin/Vela-*.zip")[0]
tmp = "/tmp/vela-plugin-unpack"
shutil.rmtree(tmp, ignore_errors=True)
os.makedirs(tmp)
zipfile.ZipFile(z).extractall(tmp)
src = os.path.join(tmp, "upscale")
dst = os.path.expanduser("~deck/homebrew/plugins/upscale") if os.path.isdir("/home/deck") \
      else os.path.expanduser("~/homebrew/plugins/upscale")
if os.path.isdir(dst):
    shutil.move(dst, dst + ".old-" + str(int(__import__("time").time())))
shutil.copytree(src, dst)
print("installed ->", dst)
PY
sudo systemctl restart plugin_loader
```

> 如果用户的插件目录不是 `~/homebrew/plugins`，用 `ls -d /home/*/homebrew/plugins` 先确认再改路径。

## 3. 验证（这一步决定成不成）

```bash
sleep 8
systemctl is-active plugin_loader                                   # active
sudo journalctl -u plugin_loader -n 200 --no-pager | grep -i bootstrap | tail -3
sudo journalctl -u plugin_loader -n 200 --no-pager | grep "Vela ready" | tail -1
systemctl is-active vela-npu vela-npu-setup 2>/dev/null
```

期望看到：

```
bootstrap: 状态 {"sysext": true, "daemon": true, "unit": true, "dropin": true, ...}
Vela ready
```

以及 `vela-npu` / `vela-npu-setup` 都是 active。三条齐全才算成功，缺一条就按下一节排查。

## 4. 失败处理

| 现象 | 处理 |
|---|---|
| `bootstrap: 没找到 /usr/lib64/vela-npu/fsr4npud` | 系统缺 sysext，停手，让用户升级系统 |
| `bootstrap` 一行都没有 | 插件没加载：`journalctl -u plugin_loader` 找 Python 报错，把原文给用户 |
| `vela-npu` 起不来 | `journalctl -u vela-npu -n 50` 看是不是 `/var/lib/vela-npu-fix/fsr4npud-t8` 丢权限，`ls -l` 应为 `-rwxr-xr-x root root` |
| 游戏里 NPU 选项是灰的 | 芯片策略问题：日志里 `Vela device:` 那行应含 `"npu": true, "fsr4": true`；不是则报告芯片型号 |

## 5. 回滚（用户要求时）

```bash
sudo rm -f /etc/systemd/system/vela-npu-boot.service
sudo rm -f /etc/systemd/system/vela-npu.service.d/zz-vela-npu-thread2.conf
sudo rm -rf /var/lib/vela-npu-fix
sudo systemctl daemon-reload
sudo systemctl restart vela-npu.service
```

删掉 drop-in 后系统回到 sysext 自带的原版守护进程与默认线程数。

## 6. 报告格式（给用户）

装完用三句话回：装了什么、验证结果（贴上 `Vela ready` 与 bootstrap 状态行）、还要做什么（进游戏开 Vela 面板选 NPU 超分/补帧）。
