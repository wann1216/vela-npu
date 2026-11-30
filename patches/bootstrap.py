# -*- coding: utf-8 -*-
"""首次加载时把"非 Vela 自带"的部件补齐，让插件装上就能用。

要补的是三样（都在 assets/system/ 里带着）：
  1. npu-fix/fsr4npud-t8        —— 支持 FSR4NPUD_HVX_THREADS 的 NPU 守护进程（Odin2 Portal 修多线程算错）
  2. systemd/vela-npu-boot.service —— sysext 合并后补启动 vela-npu（sysext 的 unit 进不了开机事务）
  3. systemd/zz-vela-npu-thread2.conf —— vela-npu.service 的 drop-in：固定 2 线程 + 扩到 32 张图

全部是幂等的：内容一致就不动，避免每次都重启守护进程把正在跑的游戏打断。
"""
import json
import os
import shutil
import subprocess

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYS = os.path.join(PLUGIN, "assets", "system")
MARK = "/var/lib/vela-bootstrap.json"

DAEMON_SRC = os.path.join(SYS, "npu-fix", "fsr4npud-t8")
DAEMON_DST = "/var/lib/vela-npu-fix/fsr4npud-t8"
UNIT_SRC = os.path.join(SYS, "systemd", "vela-npu-boot.service")
UNIT_DST = "/etc/systemd/system/vela-npu-boot.service"
DROPIN_SRC = os.path.join(SYS, "systemd", "zz-vela-npu-thread2.conf")
DROPIN_DST = "/etc/systemd/system/vela-npu.service.d/zz-vela-npu-thread2.conf"


def _log(log, msg):
    if log:
        log("bootstrap: " + msg)


def _same(a, b):
    try:
        return os.path.getsize(a) == os.path.getsize(b) and open(a, "rb").read() == open(b, "rb").read()
    except OSError:
        return False


def _put(src, dst, mode=0o644):
    """内容不同才写；返回是否真的写了。"""
    if not os.path.exists(src):
        return False
    if os.path.exists(dst) and _same(src, dst):
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        shutil.copy2(dst, dst + ".bak-" + str(int(os.path.getmtime(dst))))
    shutil.copy2(src, dst)
    os.chmod(dst, mode)
    return True


def _run(args):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=90)
        return r.returncode, (r.stderr or r.stdout or "").strip()[:200]
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def status():
    return {
        "sysext": os.path.exists("/usr/lib64/vela-npu/fsr4npud"),
        "daemon": os.path.exists(DAEMON_DST),
        "unit": os.path.exists(UNIT_DST),
        "dropin": os.path.exists(DROPIN_DST),
        "marker": os.path.exists(MARK),
    }


def ensure_system(log=print, err=None):
    err = err or log
    changed = []

    if _put(DAEMON_SRC, DAEMON_DST, 0o755):
        changed.append("fsr4npud-t8")
    if _put(UNIT_SRC, UNIT_DST, 0o644):
        changed.append("vela-npu-boot.service")
    if _put(DROPIN_SRC, DROPIN_DST, 0o644):
        changed.append("thread2 drop-in")

    if changed:
        _log(log, "已安装: " + ", ".join(changed))
        rc, out = _run(["systemctl", "daemon-reload"])
        if rc:
            _log(err, "daemon-reload 失败: " + out)
        rc, out = _run(["systemctl", "enable", "--now", "vela-npu-boot.service"])
        if rc:
            _log(err, "enable vela-npu-boot 失败: " + out)
        # 只有守护进程或 drop-in 换了才重启，免得打断正在跑的游戏
        if "fsr4npud-t8" in changed or "thread2 drop-in" in changed:
            rc, out = _run(["systemctl", "restart", "vela-npu.service"])
            _log(log if not rc else err, "重启 vela-npu.service " + ("成功" if rc == 0 else "失败: " + out))

    st = status()
    if not st["sysext"]:
        _log(err, "没找到 /usr/lib64/vela-npu/fsr4npud：本机缺少 armada-vela-npu 系统扩展，"
                  "NPU 超分/补帧无法工作。请先升级 Armada OS（该扩展随镜像下发）")
    try:
        os.makedirs(os.path.dirname(MARK), exist_ok=True)
        with open(MARK, "w") as f:
            json.dump({"changed": changed, "status": st, "ts": int(os.path.getmtime(__file__))}, f)
    except OSError:
        pass
    _log(log, "状态 " + json.dumps(st, ensure_ascii=False))
    return st
