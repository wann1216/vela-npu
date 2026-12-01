"""排除列表 + 系统文件补齐（2026-12-01）。

两件事，都放在 Vela 面板里：

1) 排除列表
   把某个游戏从 Vela 里摘出去 —— 移除启动项里所有 Vela token、清掉通用超分/帧生成
   的每游戏状态。用于「这个游戏配了反而更差」的情况，比逐个手动删启动项省事，
   也不会被 Vela 下次 reconcile 又加回来。

2) 系统文件补齐
   NPU 包（package 23）缺几张新图，图层日志里因此反复出现
   `graph ... unavailable -> fell back to ...`，实际跑的是更慢的旧图。
   这里从 GitHub 后台下载缺的 .bin 并安装到 /usr/lib64/vela-npu/。
   安装要 root，走一个白名单 helper（/usr/local/bin/vela-sysfiles-install）
   + sudoers 免密，面板上点一下就装完，不用开终端。

下载是后台线程，前端轮询 progress()。
"""
import json
import hashlib
import os
import shutil
import threading
import time
import urllib.request

# ---------------------------------------------------------------- 系统文件清单
# 非 QAT 的原图比 QAT 版快一截；package 23 里没有，package 25 才有。
# 缺了它们 Vela 会 fallback 到 QAT 版，每帧多 3~4 ms。
SYS_FILES = (
    # (文件名, 字节数, 说明)
    ("qsr_m2x_540_d2s2.bin", 233472, "通用超分 540p→1080p"),
    ("qsr_m2x_360_d2s2.bin", 167936, "通用超分 360p→720p"),
    ("sesr_m11_540_d2s2_fast.bin", 368640, "Ultra 540p 快速版"),
    ("sesr_xl_540_aimet_c64.bin", 823296, "Ultra 540p 高画质"),
    ("mlfi_fused_320_w8a8.bin", 7069696, "帧生成 fused 320"),
)
SYS_REPO = "wann1216/vela-npu"
SYS_TAG = "sysfiles-1"
# /usr 是 composefs + sysext 的只读 overlay，直接 copy 会 EROFS。
# 正确做法：写一个 sysext 扩展目录（在 /var 里，可写，重启后仍生效），
# 再 systemd-sysext refresh 叠加上去。名字取 vela-npu-extra，字典序排在
# armada-vela-npu 之后 → overlay 里优先级更高，能覆盖同名文件。
SYS_INSTALL_DIR = "/usr/lib64/vela-npu"          # 生效位置（只读，仅用于检测）
SYS_EXT_ROOT = "/var/lib/extensions/vela-npu-extra"
SYS_EXT_DIR = SYS_EXT_ROOT + "/usr/lib64/vela-npu"
SYS_EXT_META = SYS_EXT_ROOT + "/usr/lib/extension-release.d/extension-release.vela-npu-extra"
SYS_UNIT_DROPIN = "/etc/systemd/system/vela-npu.service.d/zz-vela-npu-thread2.conf"
SYS_CACHE_DIR = os.path.expanduser("~/.cache/vela-sysfiles")
SYS_HELPER = "/usr/local/bin/vela-sysfiles-install"

# 下载源：GitHub 直链 → 镜像。国内直连 GitHub 常 TLS 断，镜像更稳。
# 2026-12-01 实测（每源 3 次）：直链 3/5、ghproxy.net 2/3、ghfast.top 2/3；
# gh-proxy.com / ghproxy.cc / gh.llkk.cc 全部 0/3（TLS 直接断），已剔除。
SYS_MIRRORS = (
    "https://github.com/{repo}/releases/download/{tag}/{name}",
    "https://ghproxy.net/https://github.com/{repo}/releases/download/{tag}/{name}",
    "https://ghfast.top/https://github.com/{repo}/releases/download/{tag}/{name}",
)
# 每个源重试轮数。单次成功率约六成，三源各试一次整体只有八成能成，
# 用户会随机踩到「下载失败」；3 轮 × 3 源后单文件失败概率 < 0.01%。
SYS_RETRY_ROUNDS = 3

# SHA256 校验（与仓库 SHA256SUMS、release 上文件逐一核对过）。
# 只校验大小挡不住「镜像返回 HTML 错误页」和「CDN 半截缓存」。
SYS_SHA256 = {
    "qsr_m2x_540_d2s2.bin":
        "8fd6d09a4359552958073de1908ca08b2425dc73802577a7102923f6749ebfc0",
    "qsr_m2x_360_d2s2.bin":
        "bea8123d718ebae60b5f52fe26123659e0d00fab0d4172030a10beaf07bdb90b",
    "sesr_m11_540_d2s2_fast.bin":
        "fe9a9c94554427c39fd2a5db7cc3e6c0530dd8a8ddc4edd1a291265051c6e069",
    "sesr_xl_540_aimet_c64.bin":
        "bb26cbc1a3d8bda960db1b9425ef7636c564b890ed3b9757e4adaac6beea7324",
    "mlfi_fused_320_w8a8.bin":
        "058bfedad150ebc915dee0aa1bd13ddf393de32992f67f83b759aa781e65b45f",
}


def _sh(cmd, timeout=120):
    """跑一个系统命令，返回 (rc, 输出)。"""
    import subprocess
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:  # noqa: BLE001
        return 1, str(e)


def _read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else default
    except (OSError, ValueError):
        return default


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


class Extras:
    """排除列表 + 系统文件。方法都是同步的，异步由 main.py 包一层。"""

    def __init__(self, settings_dir, log=print, strip=None):
        self.dir = settings_dir
        self.excl_path = os.path.join(settings_dir, "excluded.json")
        self.state_path = os.path.join(settings_dir, "sysfiles.json")
        self.cache = SYS_CACHE_DIR
        self.log = log
        self.strip = strip          # callable(appid, launch_options) -> new launch_options
        self._lock = threading.Lock()
        self._thread = None
        self._progress = {"phase": "idle", "done": 0, "total": len(SYS_FILES),
                          "current": "", "bytes": 0, "bytes_total": 0,
                          "error": None, "installed": []}

    # ------------------------------------------------ 1) 排除列表
    def excluded(self):
        d = _read_json(self.excl_path, {})
        out = d.get("appids")
        return [str(a) for a in out] if isinstance(out, list) else []

    def is_excluded(self, appid):
        return str(appid) in self.excluded()

    def set_excluded(self, appid, on, launch_options=None):
        """加入/移出排除列表。加入时顺手清掉该游戏的 Vela 启动项与每游戏状态。

        不清的话，下次打开游戏 Vela 的 reconcile 会把 token 加回去，
        面板上就成了「排除了但还在生效」。
        返回新的 launch options 字符串，前端负责写回 Steam。
        """
        appid = str(appid)
        cur = self.excluded()
        if on:
            if appid not in cur:
                cur.append(appid)
            _write_json(self.excl_path, {"appids": cur})
            new_lo = launch_options
            reverted = False
            if self.strip and launch_options is not None:
                try:
                    new_lo = self.strip(appid, launch_options)
                    reverted = new_lo != launch_options
                except Exception as e:  # noqa: BLE001
                    self.log("strip %s failed: %s" % (appid, e))
            self.log("excluded %s (启动项清理: %s)" % (appid, reverted))
            return {"excluded": cur, "appid": appid, "on": True,
                    "launch": new_lo, "reverted": reverted}
        if appid in cur:
            cur.remove(appid)
        _write_json(self.excl_path, {"appids": cur})
        self.log("un-excluded %s" % appid)
        return {"excluded": cur, "appid": appid, "on": False, "launch": launch_options, "reverted": False}

    # ------------------------------------------------ 2) 系统文件
    def _installed(self, name):
        return os.path.isfile(os.path.join(SYS_INSTALL_DIR, name))

    def missing(self):
        return [n for n, _s, _d in SYS_FILES if not self._installed(n)]

    def state(self):
        d = _read_json(self.state_path, {})
        miss = self.missing()
        return {
            "total": len(SYS_FILES),
            "installed": len(SYS_FILES) - len(miss),
            "missing": miss,
            "files": [{"name": n, "bytes": s, "note": dd, "installed": self._installed(n)}
                      for n, s, dd in SYS_FILES],
            "root": os.geteuid() == 0,
            "helper": os.path.isfile(SYS_HELPER),
            "repo": SYS_REPO,
            "updated_at": d.get("updated_at"),
        }

    def progress(self):
        with self._lock:
            return dict(self._progress)

    def _set(self, **kw):
        with self._lock:
            self._progress.update(kw)

    def install(self):
        """后台下载 + 安装，立即返回。前端轮询 progress() 画进度条。"""
        with self._lock:
            if self._thread and self._thread.is_alive():
                return {"started": False, "reason": "busy"}
            miss = self.missing()
            if not miss:
                return {"started": False, "reason": "nothing_missing"}
            if os.geteuid() != 0 and not os.path.isfile(SYS_HELPER):
                return {"started": False, "reason": "no_permission"}
            self._progress = {"phase": "download", "done": 0, "total": len(miss),
                              "current": "", "bytes": 0, "bytes_total": 0,
                              "error": None, "installed": []}
            self._thread = threading.Thread(target=self._worker, args=(miss,), daemon=True)
            self._thread.start()
            return {"started": True, "files": miss}

    def _worker(self, missing):
        os.makedirs(self.cache, exist_ok=True)
        got = []
        try:
            for i, name in enumerate(missing):
                self._set(phase="download", current=name, done=i, bytes=0, bytes_total=0)
                path = os.path.join(self.cache, name)
                if not self._download(name, path):
                    raise RuntimeError("下载失败：" + name)
                got.append(path)

            self._set(phase="install", current="", done=len(missing))
            rc, out = self._install_files(got)
            if rc != 0:
                raise RuntimeError("安装失败 (rc=%d)：%s" % (rc, (out or "").strip()[:200]))

            left = self.missing()
            _write_json(self.state_path, {"updated_at": time.time(),
                                          "installed": [os.path.basename(p) for p in got]})
            self._set(phase="done" if not left else "partial",
                      installed=[os.path.basename(p) for p in got],
                      error=None if not left else "仍有缺件：" + ", ".join(left))
            self.log("sysfiles installed: %s" % ", ".join(os.path.basename(p) for p in got))
        except Exception as e:  # noqa: BLE001
            self._set(phase="error", error=str(e))
            self.log("sysfiles failed: %s" % e)

    def _download(self, name, dest):
        """下载单个文件：多源 + 多轮 + 大小/SHA256 双重校验。

        到 GitHub 的线路是**概率性** TLS 中断（实测直链 3/5、镜像 2/3 成功），
        不是稳定的"通"或"断"。原实现每个源只试一次，5 个文件整套成功的概率
        只有约 80%，用户会随机遇到「下载失败：xxx.bin」。
        这里改成 3 轮 × 3 源轮转，任一成功即止。

        校验两层：字节数（快速挡掉半截传输）+ SHA256（挡掉 HTML 错误页、
        被中间层污染的响应）。镜像返回 200 但内容是错误页时，只有 SHA 拦得住。
        """
        want = dict((n, s) for n, s, _ in SYS_FILES).get(name, 0)
        sha_want = SYS_SHA256.get(name, "")
        tmp = dest + ".part"
        reasons = []
        for rnd in range(SYS_RETRY_ROUNDS):
            for tpl in SYS_MIRRORS:
                url = tpl.format(repo=SYS_REPO, tag=SYS_TAG, name=name)
                host = url.split("/")[2] if "//" in url else url
                try:
                    req = urllib.request.Request(
                        url, headers={"User-Agent": "vela-sysfiles/1"})
                    with urllib.request.urlopen(req, timeout=30) as r, \
                            open(tmp, "wb") as f:
                        total = int(r.headers.get("Content-Length") or 0)
                        n = 0
                        while True:
                            chunk = r.read(262144)
                            if not chunk:
                                break
                            f.write(chunk)
                            n += len(chunk)
                            self._set(bytes=n, bytes_total=total or want)
                    size = os.path.getsize(tmp)
                    if want and size != want:
                        raise IOError("大小不符 %d != %d" % (size, want))
                    if sha_want:
                        h = hashlib.sha256()
                        with open(tmp, "rb") as f:
                            for blk in iter(lambda: f.read(1 << 20), b""):
                                h.update(blk)
                        got = h.hexdigest()
                        if got != sha_want:
                            raise IOError("SHA256 不符 %s != %s"
                                          % (got[:12], sha_want[:12]))
                    os.replace(tmp, dest)
                    if rnd:
                        self.log("download %s ok via %s (round %d)"
                                 % (name, host, rnd + 1))
                    return True
                except Exception as e:  # noqa: BLE001
                    reasons.append("%s/%d: %s" % (host, rnd + 1, e))
                    try:
                        os.unlink(tmp)
                    except OSError:
                        pass
            if rnd + 1 < SYS_RETRY_ROUNDS:
                time.sleep(0.8)   # 给线路一点冷却，立刻重连容易继续被掐
        self.log("download %s failed after %d rounds: %s"
                 % (name, SYS_RETRY_ROUNDS, " | ".join(reasons[-3:])))
        return False

    def _install_files(self, paths):
        """装到系统里。

        /usr 是 composefs + sysext 的只读 overlay，直接 copy 会 EROFS —— 这一点
        踩过坑（面板点了报「Read-only file system」）。正确做法分三步：
          1. 把 .bin 放进 /var/lib/extensions/vela-npu-extra（/var 可写，重启后仍在）
          2. systemd-sysext refresh，把它叠到 /usr 上（字典序靠后 → 优先级更高）
          3. 确保守护进程的 --graphs 白名单里有这些图名，否则不开 socket
        最后重启 vela-npu.service 让守护进程重新读图。
        Decky 是 root 跑的，这些都不需要 sudo。
        """
        if os.geteuid() != 0:
            if os.path.isfile(SYS_HELPER):
                return self._run_helper()
            return 1, "需要 root 权限，但插件不在 root 下运行"

        # 1) 扩展目录 + extension-release
        os.makedirs(SYS_EXT_DIR, exist_ok=True)
        os.makedirs(os.path.dirname(SYS_EXT_META), exist_ok=True)
        if not os.path.isfile(SYS_EXT_META):
            with open(SYS_EXT_META, "w", encoding="utf-8") as f:
                f.write("ID=armada\nVERSION_ID=44\nARCHITECTURE=arm64\n")

        for p in paths:
            name = os.path.basename(p)
            dst = os.path.join(SYS_EXT_DIR, name)
            shutil.copyfile(p, dst)
            os.chmod(dst, 0o644)

        # 2) 叠加到 /usr
        rc, out = _sh(["systemd-sysext", "refresh"])
        if rc != 0:
            return rc, "sysext refresh 失败: " + out

        # 3) 白名单补齐
        wrc, wout = self._ensure_graphs([os.path.basename(p) for p in paths])
        if wrc != 0:
            return wrc, "图白名单更新失败: " + wout

        # 4) 守护进程重新读图
        rc2, out2 = _sh(["systemctl", "restart", "vela-npu.service"])
        if rc2 != 0:
            return rc2, "重启 NPU 服务失败: " + out2
        return 0, "installed %d into sysext" % len(paths)

    def _ensure_graphs(self, names):
        """把新图名加进 drop-in 的 --graphs 列表（幂等）。"""
        if not os.path.isfile(SYS_UNIT_DROPIN):
            return 1, "找不到 " + SYS_UNIT_DROPIN
        try:
            s = open(SYS_UNIT_DROPIN, encoding="utf-8").read()
        except OSError as e:
            return 1, str(e)
        want = [n[:-4] for n in names if n.endswith(".bin")]
        add = [g for g in want if g not in s]
        if not add:
            return 0, "already listed"
        # 挂到 --graph-dir 之前
        marker = " --graph-dir "
        i = s.find(marker)
        if i < 0:
            return 1, "--graph-dir 未找到"
        s = s[:i] + "," + ",".join(add) + s[i:]
        try:
            with open(SYS_UNIT_DROPIN, "w", encoding="utf-8") as f:
                f.write(s)
        except OSError as e:
            return 1, str(e)
        rc, out = _sh(["systemctl", "daemon-reload"])
        return rc, ("added " + ",".join(add)) if rc == 0 else out

    def _run_helper(self):
        import subprocess
        try:
            p = subprocess.run(["sudo", "-n", SYS_HELPER],
                               capture_output=True, text=True, timeout=180)
            return p.returncode, (p.stdout or "") + (p.stderr or "")
        except Exception as e:  # noqa: BLE001
            return 1, str(e)
