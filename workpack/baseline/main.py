import asyncio
import json
import subprocess
import urllib.request
import os
import sys
import time

import decky

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "py_modules"))
import anygame  # noqa: E402
import cpuboost  # noqa: E402
import device  # noqa: E402
import gamecfg  # noqa: E402
import gamecheck  # noqa: E402
import gpufloor  # noqa: E402
import profiles  # noqa: E402
import gameutil
import launchopts  # noqa: E402
import latency  # noqa: E402
import learn  # noqa: E402
import live  # noqa: E402
import nofg  # noqa: E402
import npu  # noqa: E402
import npu_extra  # noqa: E402
import presets  # noqa: E402
import report  # noqa: E402
import sgsr3  # noqa: E402
import velakit  # noqa: E402
import updater  # noqa: E402
import upscale  # noqa: E402

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def suggest(scan, s3_status, ag_status):
    """Which branch fits the game: "ingame" (its DLSS / FSR / XeSS -> SGSR 3), "anygame" (our layer) or None."""
    if scan.get("anticheat") or not scan.get("install_dir"):
        return None
    if profiles.static_fsr2(scan.get("appid", "")) and s3_status["available"]:
        return "ingame"  # FSR 2 inside the exe: no input library to find, our interceptor takes it
    if s3_status["available"] and scan.get("inputs"):
        return "ingame"
    if ag_status["available"]:
        return "anygame"
    return "ingame" if s3_status["available"] else None


def carry_settings(settings):
    """0.4.0 renamed the plugin (Upscale -> Vela, folder "upscale" kept). Should Decky name the settings folder after
    the new name, the old folder's files (Gamescope profiles, layer / Engine.ini restore records) come along once."""
    import shutil
    try:
        if os.path.isdir(settings) and os.listdir(settings):
            return
        for old in ("upscale", "Upscale"):
            src = os.path.join(os.path.dirname(settings), old)
            if os.path.normcase(os.path.abspath(src)) != os.path.normcase(os.path.abspath(settings)) and os.path.isdir(src):
                shutil.copytree(src, settings, dirs_exist_ok=True)
                decky.logger.info(f"settings carried over from {src}")
                return
    except OSError as e:
        decky.logger.error(f"settings carry-over: {e}")


IDLE_FULL_EVERY = 30   # V14: passes of the 10 s loop between two full checks of a closed, untouched set-up game (5 min)


# ===== 中文版追加：排除游戏 / 系统文件包 =====
CN_EXCLUDE = os.path.join(os.path.expanduser("~"), ".local", "share", "vela", "exclude.json")
# 实测：gh-proxy.com 0/3（失效，别用）；ghfast.top / ghproxy.net 约 2/3；直连 3/5。
# 下载放在 shell 里做 3 轮 × 3 源轮转，每源再重试 2 次，并校验脚本体积与关键标记。
CN_NPU_URLS = ["https://ghfast.top/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://ghproxy.net/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh"]
CN_NPU_CMD = (
    'set -e; '
    'ADSP=/usr/lib/rfsa/adsp; '
    'if [ ! -e /dev/disk/by-partlabel/dsp_a ] && [ -f "$ADSP/libc++.so.1" ]; then '
    'dd if=/dev/zero of=/tmp/dsp.img bs=1M count=32 status=none; mkfs.ext4 -F -q /tmp/dsp.img; '
    'mkdir -p /tmp/dspmnt; mount -o loop /tmp/dsp.img /tmp/dspmnt; mkdir -p /tmp/dspmnt/cdsp; '
    'cp "$ADSP/fastrpc_shell_unsigned_3" "$ADSP/libc++.so.1" "$ADSP/libc++abi.so.1" /tmp/dspmnt/cdsp/; '
    'sync; umount /tmp/dspmnt; fi; '
    ': > /tmp/vela-npu.sh; '
    'for r in 1 2 3; do for u in ' + " ".join(CN_NPU_URLS) + '; do '
    'curl -fsSL --connect-timeout 15 --max-time 180 --retry 2 --retry-delay 1 "$u" -o /tmp/vela-npu.sh && '
    '[ $(stat -c%s /tmp/vela-npu.sh 2>/dev/null || echo 0) -gt 8000 ] && '
    'grep -q "no dsp partition" /tmp/vela-npu.sh && break 2; done; done; '
    '[ -s /tmp/vela-npu.sh ] || { echo "三个镜像都拿不到安装脚本"; exit 1; }; '
    'VER=$(grep -oE "^VER=[0-9]+" /tmp/vela-npu.sh | head -1 | cut -d= -f2); '
    'IMG="vela-npu-sysext-$VER.raw"; '
    'SHA=$(grep -oE "^IMAGE_SHA256=[0-9a-f]{64}" /tmp/vela-npu.sh | head -1 | cut -d= -f2); '
    '[ -n "$VER" ] && [ -n "$SHA" ] || { echo "安装脚本里找不到包名/校验值"; exit 1; }; '
    'BASE="https://github.com/zrprod9-cmyk/vela/releases/latest/download/$IMG"; '
    'getraw() { f=/tmp/vela-npu.raw; code=0; '
    '  if [ -s "$f" ]; then curl -fL --connect-timeout 10 --max-time 900 --speed-limit 50000 --speed-time 12 -C - -o "$f" "$1$BASE" || code=$?; '
    '  else curl -fL --connect-timeout 10 --max-time 900 --speed-limit 50000 --speed-time 12 -o "$f" "$1$BASE" || code=$?; fi; '
    '  [ $code -eq 33 ] && rm -f "$f"; '
    '  return $code; }; '
    'for r in 1 2 3; do for m in "https://ghfast.top/" "https://ghproxy.net/" ""; do '
    '  getraw "$m" && break 2; done; done; '
    '[ $(stat -c%s /tmp/vela-npu.raw 2>/dev/null || echo 0) -gt 100000000 ] || { echo "三个镜像都拿不到 NPU 包"; exit 1; }; '
    'echo "$SHA  /tmp/vela-npu.raw" | sha256sum -c --status || { echo "NPU 包校验失败"; rm -f /tmp/vela-npu.raw; exit 1; }; '
    'if [ -e /dev/disk/by-partlabel/dsp_a ]; then bash /tmp/vela-npu.sh --force --local /tmp/vela-npu.raw; '
    'else VELA_NPU_PART=/tmp/dsp.img bash /tmp/vela-npu.sh --force --local /tmp/vela-npu.raw; fi'
)


def _cn_read_excluded():
    try:
        with open(CN_EXCLUDE, "r", encoding="utf-8") as f:
            return [str(x) for x in (json.load(f) or {}).get("appids", [])]
    except Exception:
        return []


def _cn_write_excluded(ids):
    os.makedirs(os.path.dirname(CN_EXCLUDE), exist_ok=True)
    tmp = CN_EXCLUDE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"appids": sorted(set(ids))}, f)
    os.replace(tmp, CN_EXCLUDE)


def cn_excluded_list():
    return {"ok": True, "list": _cn_read_excluded()}


def cn_excluded_set(appid, on):
    aid = str(appid or "").strip()
    if not aid:
        return {"ok": False, "error": "缺少 appid"}
    cur = _cn_read_excluded()
    if on:
        if aid not in cur:
            cur.append(aid)
        note = "已排除 %s，重启游戏后 Vela 不再介入" % aid
    else:
        cur = [x for x in cur if x != aid]
        note = "已恢复对 %s 启用" % aid
    _cn_write_excluded(cur)
    return {"ok": True, "list": _cn_read_excluded(), "note": note}


def cn_npu_install():
    """跑上游安装脚本，并按日志判断真实结果（脚本退出码 0 也可能是失败）。"""
    try:
        p = subprocess.run(["bash", "-lc", CN_NPU_CMD], capture_output=True, text=True, timeout=1800)
        out = ((p.stdout or "") + (p.stderr or "")).strip()
        low = out.lower()
        if "no dsp partition" in low:
            return {"ok": False, "error": "本机没有 dsp 分区（/dev/disk/by-partlabel/dsp_a），"
                                          "新版系统文件包装不上。当前 NPU 仍在用旧包工作，不影响使用。"}
        if "failed" in low or p.returncode != 0:
            tail = out[-300:].strip()
            return {"ok": False, "error": "安装失败：%s" % (tail or ("返回码 %d" % p.returncode))}
        return {"ok": True, "note": "系统文件包安装完成（如仍提示缺 NPU，请重启主机）"}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "安装超时（30 分钟），可能卡在下载"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}

# ===== 中文版追加：更新检查（走国内镜像）=====
CN_REPO = "wann1216/vela-npu"   # 插件包发在本仓库的 Release（源码在 vela-cn 分支）
CN_MIRRORS = ["https://ghfast.top/", ""]   # 实测最快；gh-proxy已死、ghproxy慢且拦API
CN_UA = {"User-Agent": "vela-cn-updater"}
CN_PREF = os.path.join(os.path.expanduser("~"), ".local", "share", "vela", "cn-update.json")


def _cn_http(url, timeout=25):
    """按镜像顺序尝试取回字节；空串表示直连。"""
    last = None
    for m in ([""] if "api.github.com" in url else CN_MIRRORS):   # API只走直连
        try:
            req = urllib.request.Request(m + url, headers=CN_UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(), m or "直连"
        except Exception as exc:  # noqa: BLE001
            last = exc
            continue
    raise last if last else RuntimeError("没有可用通道")


def _cn_pref(read=True, **kw):
    data = {"auto": True}
    try:
        with open(CN_PREF, "r", encoding="utf-8") as f:
            data.update(json.load(f) or {})
    except Exception:
        pass
    if not read:
        data.update(kw)
        os.makedirs(os.path.dirname(CN_PREF), exist_ok=True)
        with open(CN_PREF, "w", encoding="utf-8") as f:
            json.dump(data, f)
    return data


def _cn_ver(v):
    """版本比较用：0.15.7-cn2 → [0, 15, 7, 2]。
    末尾的 cnN 后缀必须解析成数字，否则 0.15.7-cn2 与 0.15.7-cn3 会被判成同一版、永远提示无更新。"""
    out = []
    for part in str(v).replace("-", ".").replace("_", ".").split("."):
        if part.isdigit():
            out.append(int(part))
        elif part.startswith("cn") and part[2:].isdigit():
            out.append(int(part[2:]))
    return out


def cn_update_pref(auto=None):
    cur = _cn_pref()
    if auto is None:
        return {"ok": True, "auto": bool(cur.get("auto", True))}
    _cn_pref(read=False, auto=bool(auto))
    return {"ok": True, "auto": bool(auto), "note": "自动检查已%s" % ("开启" if auto else "关闭")}


def cn_chip_pref(chip=None, appid=None, res=None):
    """处理器预设记忆（cn2 增补）：chip=本机处理器档；apps=各游戏由预设设过的输出分辨率。
    分辨率记录让 game_state 的 window_fix 不把它自动重置回全屏。"""
    cur = _cn_pref()
    if chip is None and appid is None:
        return {"ok": True, "chip": str(cur.get("chip") or ""), "apps": cur.get("apps") or {}}
    kw = {}
    if chip is not None:
        kw["chip"] = str(chip)
    if appid is not None and res is not None:
        apps = dict(cur.get("apps") or {})
        apps[str(appid)] = str(res)
        kw["apps"] = apps
    out = _cn_pref(read=False, **kw)
    return {"ok": True, "chip": str(out.get("chip") or ""), "apps": out.get("apps") or {}}


def _cn_preset_win(appid, win):
    """该窗口尺寸是「处理器预设」设的 → 不自动重置回全屏。"""
    try:
        return str((_cn_pref().get("apps") or {}).get(str(appid)) or "") == str(win or "")
    except Exception:  # noqa: BLE001
        return False


def cn_update_check():
    cur = ""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "package.json"), encoding="utf-8") as f:
            cur = json.load(f).get("version", "")
    except Exception:
        pass
    try:
        raw, via = _cn_http("https://api.github.com/repos/%s/releases/latest" % CN_REPO)
        d = json.loads(raw.decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "current": cur, "error": "连不上 GitHub（镜像都试过了）：%s" % type(exc).__name__}
    latest = (d.get("tag_name") or "").lstrip("v")
    asset = ""
    for a in d.get("assets") or []:
        if a.get("name", "").endswith(".zip"):
            asset = a.get("browser_download_url", "")
            break
    return {"ok": True, "current": cur, "latest": latest, "asset": asset, "via": via,
            "notes": (d.get("body") or "")[:300],
            "has_update": bool(latest) and _cn_ver(latest) > _cn_ver(cur)}


def cn_update_apply():
    chk = cn_update_check()
    if not chk.get("ok"):
        return chk
    if not chk.get("has_update"):
        return {"ok": True, "note": "已是最新（%s）" % chk.get("current")}
    asset = chk.get("asset")
    if not asset:
        return {"ok": False, "error": "新版本没有 zip 资源"}
    try:
        raw, via = _cn_http(asset, timeout=180)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "下载失败：%s" % type(exc).__name__}
    try:
        import io as _io
        import zipfile
        here = os.path.dirname(os.path.abspath(__file__))
        z = zipfile.ZipFile(_io.BytesIO(raw))
        names = [n for n in z.namelist() if not n.endswith("/")]
        if not names:
            return {"ok": False, "error": "包里是空的"}
        # 包里有什么就替换什么：代码小包只换代码，全量包含 assets 一起换，
        # 这样上游改了 assets 也能跟上，不会出现代码新版配旧资源。
        here = os.path.dirname(os.path.abspath(__file__))
        n_written = 0
        for n in names:
            rel = n.split("/", 1)[1] if n.split("/")[0] in ("upscale", "Vela", "vela") else n
            if rel.startswith("../") or rel.startswith("/"):
                continue
            dst = os.path.join(here, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(z.read(n))
            n_written += 1
        return {"ok": True, "note": "已更新到 %s（经 %s，%d 个文件），请重载插件" % (chk.get("latest"), via, n_written), "restart": True}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "安装失败：%s" % exc}


# ===== 中文版：系统文件（NPU 模型）安装进度 =====
CN_PKG_ITEMS = [
    ("主扩展包", "ext:armada-vela-npu.raw"),
    ("QNN 运行库", "ext:armada-vela-npu-qnn"),
    ("附加模型包", "ext:vela-npu-extra"),
    ("NPU 监听服务", "svc:vela-npu-listener.service"),
    ("设备节点初始化", "svc:vela-npu-setup.service"),
]
CN_EXT_DIRS = ("/var/lib/extensions", "/run/extensions", "/etc/extensions")


def _cn_svc_active(unit):
    try:
        p = subprocess.run(["systemctl", "is-active", unit], capture_output=True, text=True, timeout=8)
        return p.stdout.strip() in ("active", "exited", "running")
    except Exception:
        return False


def cn_pkg_status():
    items, ok_n = [], 0
    for name, probe in CN_PKG_ITEMS:
        if probe.startswith("svc:"):
            good = _cn_svc_active(probe[4:])
        elif probe.startswith("ext:"):
            name = probe[4:]
            good = any(os.path.exists(os.path.join(d, name)) for d in CN_EXT_DIRS)
        else:
            good = os.path.exists(probe)
        if good:
            ok_n += 1
        items.append({"name": name, "ok": good})
    ver = ""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "package.json"), encoding="utf-8") as f:
            ver = json.load(f).get("version", "")
    except Exception:
        pass
    # 包年代：raw 体积与修改时间只能粗判（无 VERSION 文件）
    pkg = "未知"; npu_alive = False
    try:
        raw = "/var/lib/extensions/armada-vela-npu.raw"
        if os.path.exists(raw):
            mb = os.path.getsize(raw) / 1024 / 1024
            pkg = "包 26" if mb >= 140 else "旧包（%dMB，包 26 需 145MB）" % int(mb)
        p = subprocess.run(["pgrep", "-f", "fsr4npud"], capture_output=True, text=True, timeout=8)
        npu_alive = bool(p.stdout.strip())
    except Exception:
        pass
    adsp = "/usr/lib/rfsa/adsp"
    can_upgrade = os.path.exists("/dev/disk/by-partlabel/dsp_a") or (
        os.path.exists(os.path.join(adsp, "libc++.so.1")) and os.path.exists(os.path.join(adsp, "fastrpc_shell_unsigned_3")))
    return {"ok": True, "version": ver, "installed": ok_n,
            "total": len(CN_PKG_ITEMS), "items": items,
            "pkg": pkg, "npu_alive": npu_alive, "can_upgrade": can_upgrade,
            "complete": ok_n == len(CN_PKG_ITEMS)}


class Plugin:
    async def _main(self):
        home, settings = decky.DECKY_USER_HOME, decky.DECKY_PLUGIN_SETTINGS_DIR
        carry_settings(settings)
        self.up = upscale.Upscaler(settings, home, log=decky.logger.info)
        self.s3 = sgsr3.Sgsr3(os.path.join(ASSETS, "sgsr3"), home, settings, log=decky.logger.info)
        # 0.8.20: the kit reaches the game through vela-launch's overlay, nothing goes into the game folder; the Armada
        # wrapper (plugin.json) when armada-game-launch runs plugin wrappers, else one launcher token in Steam's options;
        # copying into the game folder when bwrap's overlay does not work for a game (sgsr3.overlay_ok)
        try:
            velakit.install_launcher(home, self.s3.kits_dir)
            back = self.s3.kits_reinstall()  # V08: kits an uninstall (or an update) switched off for the launcher
            if back:
                decky.logger.info(f"kits on again after a reinstall: {back}")
            wrap = velakit.wrapper_supported() and velakit.plugin_declares_wrapper(os.path.dirname(os.path.abspath(__file__)))
            self.s3.new_mode = "wrapper" if wrap else "launcher"
        except Exception as e:
            decky.logger.error(f"vela-launch not installed, files are copied into the game folders: {e}")
            self.s3.new_mode = "copy"
        decky.logger.info(f"Vela kit mode for new setups: {self.s3.new_mode}")
        self.ag = anygame.AnyGame(os.path.join(ASSETS, "layer"), home, settings, log=decky.logger.info)
        self.lat = latency.Latency(home, settings, log=decky.logger.info)
        self.cfg = gamecfg.GameCfg(settings, log=decky.logger.info, home=home)
        self.cfg.prefix_of = lambda a: self.s3.scan(a).get("prefix")  # NONSTEAM: a launcher's game has its own prefix
        # 0.5.0: settings the panel changes while the game runs (the fork reads /tmp/vela-live/<appid>.ini)
        self.live = live.Live(settings, log=decky.logger.info)
        self.live.restore_all()
        # 0.8.0: the FSR 4 network on the NPU (our layer assets/npu + the system's fsr4npud, py_modules/npu.py)
        # 0.8.16: the chip (device-tree / socinfo) decides whether the NPU and FSR 4 Fast are offered at all
        self.dev = device.detect()
        self.v79_dirs = device.V79_DIRS + (os.path.join(ASSETS, "npu", "v79"),)
        self.v81_dirs = device.V81_DIRS + (os.path.join(ASSETS, "npu", "v81"),)
        self.chip = device.policy(self.dev, self.v79_dirs, self.v81_dirs)
        decky.logger.info(f"Vela device: {device.state(self.dev, self.chip)}")
        self.npu = npu.Npu(os.path.join(ASSETS, "npu"), home, settings, log=decky.logger.info, chip=self.chip)
        try:
            self.npu.sync_manifest()
        except (OSError, ValueError) as e:
            decky.logger.error(f"npu: layer manifest: {e}")
        self.npu_extra = npu_extra.NpuExtra(os.path.join(ASSETS, "npu"), home, settings, log=decky.logger.info, chip=self.chip)
        try:
            self.npu_extra.sync_manifests()
            self.npu_extra.ensure_live()
        except (OSError, ValueError) as e:
            decky.logger.error(f"npu_extra: layer manifests: {e}")
        # NOFG (owner 2026-11-15): frame generation is out of Vela (the lp0 layer, anyfsr4.py, moved to _removed). Once, for a game
        # an older build left with the layer: its live file back, the layer manifest moved aside; Steam's launch options back when the
        # panel shows the game (launch_pending -> launch_fix). Its upscaler settings (Vela's kit, the NPU layer) stay.
        self.nofg = nofg.NoFg(os.path.join(ASSETS, "anyfsr4"), home, settings, log=decky.logger.info)
        try:
            left = self.nofg.start(gameutil.running_appids())
            if left:
                decky.logger.info(f"frame generation removed: Steam's launch options of {left} go back when the panel shows them")
        except (OSError, ValueError) as e:
            decky.logger.error(f"nofg: {e}")
        # 0.8.2: GPU floor while a game Vela upscales runs (py_modules/gpufloor.py: Armada has no per-game GPU minimum)
        self.floor = gpufloor.GpuFloor(settings, log=decky.logger.info)
        # 0.8.3: "CPU for the game": cpu7's cap raised inside Balanced while a chosen game runs (py_modules/cpuboost.py)
        self.cpu = cpuboost.CpuBoost(settings, log=decky.logger.info)
        # 0.8.16: "Report a problem" -- the run's logs in one anonymised zip, sent to our relay only on "Send"
        self.rep = report.Reporter(settings, home, os.path.dirname(os.path.abspath(__file__)), s3=self.s3, npu=self.npu,
                                   live=self.live, log=decky.logger.info,
                                   plugin_log_dir=getattr(decky, "DECKY_PLUGIN_LOG_DIR", None))
        # 0.8.9: what the game allows (gamecheck.py); 0.8.13: the model by hand, the window pick (presets.py)
        self.check = gamecheck.GameCheck(settings, log=decky.logger.info)
        # the update check: GitHub's latest Vela release, once a day at most (py_modules/updater.py)
        self.upd = updater.Updater(settings, os.path.dirname(os.path.abspath(__file__)), log=decky.logger.info,
                                   ssl_context=report.ssl_context)
        # 0.8.15: the panel lost the window pick, the stretch, the render pick, the NPU toggle, the NPU mode and the advanced
        # section; the clocks they left go back to Vela's defaults once (no control for them any more)
        self._win_restart = set()  # games whose Steam window the panel put back to 1920x1080 while they ran
        try:
            self._clocks_default()
        except Exception:
            decky.logger.exception("clocks to defaults")
        # 0.8.9: LL / FG / their frame limit are out of the panel; a game that had them gets them off now (ini, FG DLL,
        # Engine.ini); its Steam launch options (OPTI_SGSRFG=1) are cleaned when the panel shows the game (only the frontend
        # can write them): llfg_pending
        try:
            self._llfg_migrate()
        except Exception:
            decky.logger.exception("LL/FG off")
        await asyncio.to_thread(self.up.restore_steam_filter)  # once: Steam's own Gamescope filter back (upscale.py)
        # 0.8.13: the training captures (frames for Vela AI) and their back-button chord left with Vela AI
        aio = asyncio.get_event_loop()
        self.loop = aio.create_task(self._reconcile_loop())
        self.cpu_loop = aio.create_task(self._cpuboost_loop())
        self.update_loop = aio.create_task(self._update_loop())
        decky.logger.info("Vela ready")

    async def _reconcile_loop(self):
        # undo that waits for a game to quit (UE4 rewrites Engine.ini on exit, Wine writes user.reg on exit) also
        # happens with the panel closed, before the game can be started again
        while True:
            await asyncio.sleep(10)
            try:
                # 0.5.4: our dxgi.dll in each closed game Vela is on in follows the plugin's build
                running = await asyncio.to_thread(gameutil.running_appids)  # read only: no lock
                await self._step(self.floor.reconcile, running)
                await self._step(self.cpu.reconcile, running)  # also the restore after a crash (no game runs)
                async with self._lk():  # V05: the same dicts are changed by panel calls in worker threads
                    self.rep.observe(running)  # 0.8.16: how long each run lasted (the bad-run question)
                if getattr(self, "nofg", None) is not None:  # NOFG: a run that had the older build's layer has ended: its live file back
                    await self._step(self.nofg.reconcile, running)
                # 0.8.26 (GitHub #3): the game of a launcher's shortcut is learned from the running game, also with the panel closed
                await self._step(self._learn_all, running)
                await self._step(self._mirror_live, running)  # 0.8.26 (GitHub #4): live settings under a hidden id
                # V04 (audit 2026-11-09): the live files in /tmp again when something removed them while the plugin runs
                await self._step(self.live.ensure)
                if getattr(self, "npu_extra", None) is not None:
                    await self._step(self.npu_extra.ensure_live)
                if self.up.reset_pending:  # Gamescope was not up at plugin start
                    await self._step(self.up.restore_steam_filter)
                # V14 (audit 2026-11-09): the full check of a closed set-up game (the last run's log kept, every kit file
                # compared, the 1546-line ini rebuilt with ~36 passes, the game folder walked again when the 120 s scan cache
                # is old) ran for EVERY set-up game on EVERY 10 s pass, for ever. Now: once at plugin start, once when the game
                # leaves the running set (its log must be kept before the next start overwrites it), and every IDLE_FULL_EVERY
                # passes; in between a few stats per game (kit_unchanged) and the full check only when a file changed.
                self._pass = getattr(self, "_pass", 0) + 1
                done = self.__dict__.setdefault("_idle_done", set())
                for appid in list(self.up.cfg.get("sgsr3", [])):
                    if appid in running:
                        done.discard(appid)
                        continue
                    if appid not in done or self._pass % IDLE_FULL_EVERY == 0:
                        # 0.8.13: the last run's log first (the next launch overwrites it), then the DLL update
                        kept = await self._step(self.s3.keep_runs, appid, False)
                        await self._report_run_end(appid, kept)
                        await self._step(self.s3.refresh_dll, appid)
                        done.add(appid)
                    elif not await self._step(self.s3.kit_unchanged, appid):
                        await self._step(self.s3.refresh_dll, appid)
                if self.lat.has_pending() or self.ag.has_pending() or self.cfg.has_pending():
                    # V14: the pass's own list of running games (cfg.has_pending is true whenever a state file exists, so this
                    # was a second /proc scan on every pass)
                    await self._step(self.lat.reconcile, running)
                    await self._step(self.ag.reconcile, running)
                    await self._step(self.cfg.reconcile, running)
            except Exception:
                decky.logger.exception("reconcile failed")

    async def _update_loop(self):
        # the automatic update check; Updater.check asks GitHub only when it is on and the last check is a day old
        await asyncio.sleep(60)
        while True:
            try:
                await asyncio.to_thread(self.upd.check)
            except Exception:
                decky.logger.exception("update check")
            await asyncio.sleep(3600)

    async def _report_run_end(self, appid, kept):
        # 0.8.16: a run just ended (its log was kept): when it looks bad the panel asks once (opt-in, never sent alone)
        if not kept:
            return
        try:
            entry = await self._step(self.rep.on_run_end, appid, kept)
            if entry:
                await decky.emit("vela_report_prompt", entry)
        except Exception:
            decky.logger.exception("report: run end")

    async def _cpuboost_loop(self):
        # the temperature / battery / powerd guard of a raised cpu7 cap: sysfs reads only (no /proc scan) while applied
        while True:
            await asyncio.sleep(2)
            try:
                # V14: the guard has work only while a cap is applied (_clocks_default switches every game's boost off at
                # each start): no worker thread every 2 s for nothing
                if not (getattr(self.cpu, "data", None) or {}).get("applied"):
                    continue
                await self._step(self.cpu.guard, gameutil.running_appids)
            except Exception:
                decky.logger.exception("cpu boost guard")

    def _clocks_default(self):
        """0.8.15: the GPU minimum-frequency and "CPU for the game" controls left the panel: every game's GPU floor goes back to Vela's
        default (gpufloor.VELA_GPU_MIN_MHZ, set up with the game) and the CPU boost off."""
        running = gameutil.running_appids()
        for appid, g in list(self.floor.data["games"].items()):
            if g.get("mhz") != gpufloor.VELA_GPU_MIN_MHZ:
                self.floor.set_mhz(appid, gpufloor.VELA_GPU_MIN_MHZ, running)
        for appid in list(self.cpu.data["games"]):
            self.cpu.set_mode(appid, "off", running)

    def _uninstall_sync(self):
        s3 = getattr(self, "s3", None)
        kits = s3.kits_uninstall() if s3 else []
        gone = [n for n in ("npu", "npu_extra") if getattr(self, n, None) is not None and getattr(self, n).manifest_out()]
        copy = []
        for appid in list(getattr(getattr(self, "up", None), "cfg", {}).get("sgsr3", [])) if s3 else []:
            try:
                if s3.install_mode(appid) == "copy":
                    copy.append(appid)
            except Exception:  # noqa: BLE001 - an unreadable game folder must not stop the uninstall
                pass
        return {"kits_off": kits, "manifests_removed": gone, "copy_setups_left": copy}

    async def _uninstall(self):
        """V08 (audit 2026-11-09): Decky calls this after _unload when the plugin is removed (and when it is updated: the old
        one is uninstalled first). Before, there was no _uninstall: every set-up game kept starting with Vela's kit while the
        NPU layer's library was gone (FSR 4 on the GPU: slower, hotter), the two layer manifests pointed into the removed
        plugin folder, and no panel was left to switch anything off. Now every overlay kit is switched off for the launcher
        (the games start as without Vela) and the manifests are taken out; _main switches the kits on again when the plugin
        comes back. Files of copy setups stay in the game folders (only the panel's Off restores a game's own files); they
        are named in the log."""
        try:
            async with self._lk():
                out = await asyncio.to_thread(self._uninstall_sync)
            decky.logger.info(f"Vela uninstalled: kits off {out['kits_off']}, layer manifests removed {out['manifests_removed']}, "
                              f"copy setups left in their game folders {out['copy_setups_left']}")
        except Exception:
            decky.logger.exception("uninstall")

    async def _unload(self):
        for t in ("loop", "cpu_loop", "update_loop"):
            if getattr(self, t, None):
                getattr(self, t).cancel()
        if getattr(self, "floor", None):
            self.floor.release()
        if getattr(self, "cpu", None):
            self.cpu.release()
        decky.logger.info("Vela unloading")

    def _lk(self):
        """V05 (audit 2026-11-09): ONE lock for everything that reads a state file, changes it and writes it back: each step of
        the 10 s loop, the 2 s CPU guard and every panel call. Before, the loop ran each step in a worker thread and every
        panel call ran in another: the loop inside refresh_dll while the player pressed Off wrote OptiScaler.ini and state.json
        again into a game whose backup was just removed (the next pass put Vela's DLLs back over the game's own files); two
        calls read one JSON state and the first wrote its old copy back; Reporter.observe ran on the event-loop thread and in
        panel threads on the same dicts. Made on first use (an asyncio.Lock belongs to the running loop)."""
        lk = getattr(self, "_lock", None)
        if lk is None:
            lk = self._lock = asyncio.Lock()
        return lk

    async def _step(self, fn, *args):
        """One step of a background loop, in a worker thread, under the lock (a panel call waits for one step at most)."""
        async with self._lk():
            return await asyncio.to_thread(fn, *args)

    async def _run(self, fn, *args, lock=True):
        """A panel call in a worker thread, under the lock. lock=False: calls that only talk to the network and keep their
        own lock (the update check / download, sending a report): a slow server must not hold the panel and the loop."""
        try:
            if lock:
                async with self._lk():
                    data = await asyncio.to_thread(fn, *args)
            else:
                data = await asyncio.to_thread(fn, *args)
            json.dumps(data)  # an answer Decky cannot send gets no reply at all: the panel would wait for ever (0.8.21)
            return {"ok": True, "data": data}
        except Exception as e:
            decky.logger.exception(f"{fn.__name__} failed")
            return {"ok": False, "error": str(e) or e.__class__.__name__}

    def _sync_gamescope(self, appid, s3_on, ag_on):
        # the game's frame arrives at the panel resolution already: Gamescope must not upscale it again
        self.up.set_sgsr3(appid, s3_on or ag_on)

    LEARN_EVERY = 5  # seconds between two looks at a running shortcut's processes (one look is ~10 ms)

    def _learn_all(self, running):
        for appid in running:
            if sgsr3.is_shortcut(appid):
                self._learn(appid, running)

    def _learn(self, appid, running, now=None):
        """0.8.26 (GitHub #3, from indiesaudi's PR): a non-Steam shortcut that runs now, whose game its launcher's config does
        not give (Xodus Nexus, a store client in a Proton prefix, a launcher Vela cannot read): where its game is, read from the
        game's own process (learn.py). Kept per shortcut; the scan uses it from then on. A game the shortcut or a readable
        launcher config already names is never touched."""
        appid = str(appid)
        self._handoff = getattr(self, "_handoff", {})
        self._run_ids = getattr(self, "_run_ids", {})  # appid -> the id the running game reads its live file by (memory only)
        if not sgsr3.is_shortcut(appid) or appid not in running:
            self._handoff.pop(appid, None)
            self._run_ids.pop(appid, None)
            return None
        now = time.time() if now is None else now
        seen = getattr(self, "_learn_seen", {})
        if now - seen.get(appid, 0) < self.LEARN_EVERY:
            return None
        self._learn_seen = {**seen, appid: now}
        try:
            game = sgsr3.shortcut_game(self.s3.home, appid)
            sc = sgsr3.shortcut_entry(self.s3.home, appid)
            sig = sgsr3.shortcut_sig(sc)
            own = [os.path.dirname(sc["exe"]), sc["start_dir"]] if sc else []
            if not sgsr3.learn_kind(game):
                if game and game["launcher"] and game["dir"]:
                    # 0.8.26 (GitHub #4): a game its launcher's config names (Heroic): nothing is learned, but the id its runtime
                    # gives the game (SteamAppId=0) is kept while it runs, when the running game is inside the config's folder
                    obs = learn.observe(appid, own_dirs=own)
                    if obs["status"] == "found" and obs.get("run_id") and sgsr3._inside(obs["install_dir"], game["dir"]):
                        self._run_ids[appid] = obs["run_id"]
                return None
            obs = learn.observe(appid, own_dirs=own)
            store = self.s3.learned
            before = dict(store.entry(appid) or {})
            if obs["status"] == "found":
                self._handoff[appid] = bool(obs.get("handoff"))
                if obs.get("run_id"):
                    self._run_ids[appid] = obs["run_id"]
                markers = None
                on_disk = os.path.join(obs["install_dir"], obs["exe"])
                if obs.get("running_exe") and learn.pe_machine(on_disk) is None and not before.get("markers"):
                    # the launcher keeps the exe encrypted on disk: the graphics API is read from the copy that runs
                    markers = self.check.reader(obs["running_exe"])
                store.record(appid, obs, sig=sig, markers=markers)
            elif obs["status"] == "other":
                store.record(appid, obs, sig=sig)
            if dict(store.entry(appid) or {}) != before:
                self.s3.cache.pop(appid, None)  # the next scan sees the game
            return obs
        except Exception as e:  # never in the way of the panel
            decky.logger.error(f"learn {appid}: {e}")
            return None

    def _game_cfg(self, appid):
        """The settings-file entries of a game Vela is on in: its profile's, and DirectX 12 for a launcher's Unreal game."""
        out = gamecfg.entries(profiles.game_cfg(appid)) + gamecfg.entries(self.s3.dx12_cfg(appid))
        return out or None

    def _mirror_live(self, running):
        """0.8.26 (GitHub #4, mirror from indiesaudi's PR): a running launcher game whose runtime hides the shortcut's appid
        (Heroic: SteamAppId=0) reads /tmp/vela-live/<that id>.ini. While it runs, its live file is kept under that id too, with
        the panel closed as well; the copy goes when the game stops."""
        on = set()
        for appid in running:
            rid = getattr(self, "_run_ids", {}).get(str(appid))
            if sgsr3.is_shortcut(appid) and rid and rid != str(appid) and self.live.get(appid):
                self.live.mirror(appid, rid)
                on.add(str(appid))
        self.live.unmirror(keep=on)

    def _game_state(self, appid, window=None, launch=None):
        """window: Steam's resolution override for the game as the panel read it (GetResolutionOverrideForApp; None = not
        read): the steps say when it is not the window the mode needs (0.8.11)."""
        if getattr(self, "chip", None) is not None:
            if device.refresh(self, self.v79_dirs, self.v81_dirs, log=decky.logger.info):  # 0.8.21: NPU part installed while the plugin runs
                if getattr(self, "npu_extra", None) is not None:
                    try:
                        self.npu_extra.sync_manifests()
                    except (OSError, ValueError) as e:
                        decky.logger.error(f"npu_extra: layer manifests: {e}")
        running = gameutil.running_appids()
        self._learn(appid, running)  # 0.8.26: a launcher's shortcut that runs: where its game is (the scan below uses it)
        self._mirror_live(running)
        if getattr(self, "rep", None):
            self.rep.observe(running)
        self.lat.reconcile(running)
        self.ag.reconcile(running)
        self.cfg.reconcile(running)
        if isinstance(launch, str):  # V03: Steam's options as the panel read them when it opened (None: not read this time)
            self._launch_seen = {**getattr(self, "_launch_seen", {}), appid: launch}
        # V03 (audit 2026-11-09): a log older than this run's start is the previous run's: not shown as this run's state
        started = gameutil.run_started(appid) if appid in running else None
        s3 = self.s3.status(appid, run_since=started)
        s3["game_cfg"] = self.cfg.status(appid)
        s3["live"] = self.live.get(appid)
        s3["npu"] = self.npu.status(appid)
        # 0.8.2: games Vela was on in before 0.8.2 get the floor on the first look
        if s3["installed"] and not self.floor.known(appid):
            self.floor.enable(appid)
        elif not s3["installed"] and self.floor.status(appid)["on"]:
            self.floor.disable(appid, running)  # Vela gone from the game folder (reinstall, verify)
        self.floor.reconcile(running)
        s3["gpu_floor"] = self.floor.status(appid)
        self.cpu.reconcile(running)
        s3["cpu_boost"] = self.cpu.status(appid)
        scan = s3["scan"]
        ag = self.ag.status(appid, scan, appid in running)
        lat = self.lat.status(appid, scan, appid in running)
        # the game folder is the truth (the game may have been reinstalled or verified); keep Gamescope in step
        nx = getattr(self, "npu_extra", None)
        nx_st = nx.status(appid, running=(appid in running), launch_options=getattr(self, "_launch_seen", {}).get(appid)) if nx is not None else None
        self._sync_gamescope(appid, s3["installed"], ag["installed"] or bool(nx_st and nx_st.get("sr") != "off"))
        if s3["installed"]:
            kept = self.s3.keep_runs(appid, appid in running)
            if kept:
                try:
                    self.rep.on_run_end(appid, kept)
                except Exception:
                    decky.logger.exception("report: run end")
            # 0.8.16: the profile's game settings (its upscaler on, the output at the full screen) in a game that is
            # on, also one set up before its profile had them; a file the game has not written yet waits for its first run
            cfg = self._game_cfg(appid)
            if cfg:
                self.cfg.ensure(appid, scan.get("install_dir"), cfg, appid in running)
                s3["game_cfg"] = self.cfg.status(appid)
        out = {"appid": appid, "running": appid in running, "scan": scan, "sgsr3": s3, "anygame": ag,
               "latency": lat, "suggest": suggest(scan, s3, ag), "npu_extra": nx_st,
               # PANELWHY: how long this run has been going (None: not running / unknown); the panel's waiting card uses it
               "run_secs": max(0, int(time.time() - started)) if started else None}
        out.update(self._model_state(appid, out, window))
        try:
            out["report"] = self.rep.panel(appid) if getattr(self, "rep", None) else None  # UPX1: this game's question only
        except Exception:
            decky.logger.exception("report: panel")
            out["report"] = None
        chip = getattr(self, "chip", None)
        if chip is not None:  # 0.8.16: device: {soc, gpu, npu_arch, ...}
            out["device"] = device.state(self.dev, chip)
        return out

    # ---- 0.8.16: "Report a problem" (py_modules/report.py) ----

    def _report_prepare(self, appid, reason, text, launch_options, game_name, log_name):
        running = appid in gameutil.running_appids()
        try:
            gs = self._game_state(appid)
            gs.pop("report", None)
        except Exception as e:
            gs = {"error": str(e)}
        return self.rep.build(appid, reason, text or "", launch_options, gs, game_name, log_name or None, running,
                              "prompt" if log_name else "button")

    async def report_prepare(self, appid, reason, text, launch_options, game_name, log_name=None):
        return await self._run(self._report_prepare, str(appid), str(reason), text, launch_options, game_name, log_name)

    async def report_send(self, local_id):
        return await self._run(self.rep.send, str(local_id), lock=False)

    async def report_dismiss(self, key, never=False):
        return await self._run(self.rep.dismiss, str(key), bool(never))

    async def report_saved(self):
        return await self._run(self.rep.saved)

    # ---- GPU floor setting (py_modules/gpufloor.py, GPF1: off by default) ----

    async def gpu_floor_opt(self, on=None):
        """None: the setting as it is; True / False: the floor on / off for every game Vela is on in."""
        if on is None:
            return {"opt_in": bool(self.floor.data.get("opt_in"))}
        return await self._run(self.floor.set_opt_in, bool(on), gameutil.running_appids())

    # ---- updates (py_modules/updater.py) ----

    async def cn_pkg_status(self):
        return await self._run(cn_pkg_status)

    # ===== 中文版：更新检查 =====
    async def cn_update_state(self):
        return await self._run(cn_update_pref)

    async def cn_update_auto(self, on):
        return await self._run(cn_update_pref, bool(on))

    async def cn_chip_pref(self, chip=None, appid=None, res=None):
        return await self._run(cn_chip_pref, chip, appid, res)

    async def cn_update_check(self):
        return await self._run(cn_update_check, lock=False)

    async def cn_update_apply(self):
        return await self._run(cn_update_apply, lock=False)

    # ===== 中文版：排除游戏 / 系统文件包 =====
    async def excluded_list(self):
        return await self._run(cn_excluded_list)

    async def excluded_set(self, appid, on):
        self._cn_note = "exclude"
        return await self._run(cn_excluded_set, appid, bool(on))

    async def npu_install(self):
        return await self._run(cn_npu_install, lock=False)

    async def update_state(self, auto=True):
        """The panel opens: the cached answer, after the automatic check when it is due (auto)."""
        return await self._run(self.upd.check if auto else self.upd.state, lock=False)

    async def update_check(self):
        """The panel's "Check now": ask GitHub at once, also when the automatic check is off."""
        return await self._run(self.upd.check, True, lock=False)

    async def update_enable(self, on):
        return await self._run(self.upd.set_enabled, bool(on), lock=False)

    async def update_prepare(self):
        """The player pressed Update: the checked zip URL and its sha256 for Decky's install-from-URL."""
        return await self._run(self.upd.prepare, lock=False)

    # ---- 0.8.13: the model by hand ----

    def _check(self, appid, scan, s3, ag, launch_options=None):
        # 0.8.13: no any-game layer (ag_assets=False): a game without DLSS / FSR / XeSS is "Not supported"
        # NOFG (owner 2026-11-15): again so -- kind "any" (0.8.22's layer for a game without an upscaler input) is gone with frame
        # generation; Vela replaces a game's own upscaler only
        v = self.check.check(scan, static=bool(profiles.static_fsr2(appid)),
                             s3_assets=os.path.isfile(os.path.join(ASSETS, "sgsr3", "OptiScaler.dll")),
                             ag_assets=False, appid=appid, launch_options=launch_options, observed=(s3 or {}).get("api"))
        if v.get("kind") == "sgsr2":  # DX11FSR: a 0.8.22 verdict of a DirectX 11 game; its models are FSR 4's now
            v = {**v, "kind": "fsr4", "dx11_only": True}
        if s3.get("installed") and v["kind"] not in presets.KINDS and v["reason"] != "anticheat":
            # installed by hand / an older version: keep what is in the folder
            v = {**v, "kind": "static" if s3.get("static_fsr2") else "fsr4", "reason": None}
        return v

    def _anf_offered(self, s3, chip):
        """ANF: the plugin's DLL has it, this chip may (SM8550 / SM8650, v73 graphs), the NPU is ready and the system package carries an ANF
        family (package 18 or newer). SM8650 (v73 graphs on the V75 runtime): also the installer's check file says every family
        installed passed its output-hash check on this unit; a failed family, or no file, hides ANF. Anything else: not in the panel at all."""
        if not s3.get("anf_available") or chip is None or not chip.get("anf") or not chip.get("fsr4", True):
            return False
        st = s3.get("npu")
        svc = (st or {}).get("service") or {}
        if not (presets.npu_ready(st) and svc.get("anf_graphs")):
            return False
        if chip.get("anf_check"):
            chk = svc.get("anf_check") or {}
            return bool(chk.get("ok") and not chk.get("bad") and set(svc["anf_graphs"]) <= set(chk["ok"]))
        return True

    def _models(self, kind, s3, vulkan=False, appid=None):
        # VK1: vulkan = a native Vulkan game (gamecheck verdict "vulkan"): FSR 4 is offered there too (DLSS path)
        chip = getattr(self, "chip", None)
        models = presets.models_for(kind, s3.get("fsr4_available"), s3.get("fsr3_available"), s3.get("dittosr_available"),
                                    vulkan=vulkan, anf=self._anf_offered(s3, chip))
        if chip is not None and not chip["fsr4fast"]:  # 0.8.16: FSR 4 Fast is tuned for the A740 + v73 NPU
            models = [(m, ok and m != "fsr4fast") for m, ok in models]
        if chip is not None and not chip.get("fsr4", True):  # no FSR 4 at all without a supported NPU
            models = [(m, ok and m not in presets.FSR4_MODELS) for m, ok in models]
        return models

    def _chip_off(self, m):
        """Why the chip (not the build) takes model m away: "chip_no_fsr4" (the panel words it), else None."""
        chip = getattr(self, "chip", None)
        if chip is not None and not chip.get("fsr4", True) and m in presets.FSR4_MODELS:
            return "chip_no_fsr4"
        return None

    def _default_model(self, kind, s3, npu_st, vulkan=False, appid=None):
        """presets.default_model, but never a model this chip does not offer (0.8.16: without the NPU and FSR 4 Fast
        the cheap GPU path is FSR 3, then SGSR 2)."""
        model = presets.default_model(kind, s3.get("fsr4_available"), npu_st)
        ok = dict(self._models(kind, s3, vulkan, appid))
        if not ok.get(model):
            model = next((m for m in ("fsr3", "sgsr2") if ok.get(m)), model)
        return model

    def _model_state(self, appid, gs, window=None):
        s3, ag = gs["sgsr3"], gs["anygame"]
        v = self._check(appid, gs["scan"], s3, ag, getattr(self, "_launch_seen", {}).get(appid))
        on = bool(s3.get("installed"))
        npu_st = s3.get("npu")
        models = self._models(v["kind"], s3, bool(v.get("vulkan")), appid)
        win = presets.window_size(window)
        out = {"check": v, "models": [{"id": m, "ok": ok, "why": None if ok else self._chip_off(m)} for m, ok in models],
               "model": "off", "plan": None, "hint": None,
               # 0.8.16: what apply_model "auto" would set up (None: Vela cannot set this game up)
               "auto_model": self._default_model(v["kind"], s3, npu_st, bool(v.get("vulkan")), appid),
               "window": win, "window_fix": False,
               # a launcher's shortcut (Xodus Nexus ...): the game folder Vela saw it run (the panel names it; picking a model
               # confirms a folder that carried no id of its own), and whether an already open launcher started this run
               "learned": ({"folder": gs["scan"]["learned"]["folder"], "confirmed": gs["scan"]["learned"]["confirmed"]}
                           if gs["scan"].get("learned") else None),
               "handoff": bool(getattr(self, "_handoff", {}).get(str(appid))),
               "layer_on": bool(ag.get("installed")),  # 0.8.12's any-game layer: the panel turns it off
               "launch_fix": self._launch_pending(appid, s3),
               "not_in_launch": self._not_in_launch(appid, s3, bool(gs.get("running")))}
        if not gs["running"]:
            self._win_restart.discard(appid)
        # PANELWHY: a DirectX 11 game: whether its own Steam launch entries offer DX12 (the panel's hint)
        out["dx12_choice"] = bool(v.get("dx11_only")) and sgsr3.has_dx12_entry(self.s3.api_args(appid))
        # a native Vulkan game with a DLSS-path model picked: the player picks DLSS in the game's own graphics settings
        out["vk_dlss"] = False
        if on and v["kind"] in presets.KINDS:
            lv = self._live_migrate(appid, v["kind"], s3, npu_st)
            p = presets.plan(v["kind"], lv)
            # 0.8.15: the window is always the full screen; the panel puts Steam's override back to Default
            out["window_fix"] = win is not None and win != presets.SCREEN and not _cn_preset_win(appid, win)
            st = {"running": gs["running"], "log": s3.get("log"), "npu": npu_st,
                  "window_restart": appid in self._win_restart,
                  "dx12_choice": sgsr3.has_dx12_entry(self.s3.api_args(appid)), "dx11_only": bool(v.get("dx11_only"))}
            out["dx12_choice"] = st["dx12_choice"]
            out.update({"model": p["model"], "plan": p, "hint": presets.hint(p, st)})
            out["vk_dlss"] = bool(v.get("vulkan")) and p["model"] in presets.VK_DLSS_MODELS
            chip = getattr(self, "chip", None)
            if chip is not None and not chip["npu"] and p["model"] in presets.NPU_MODELS and                     (out["hint"] is None or str(out["hint"].get("id", "")).startswith("npu_")):
                # 0.8.16: no "install Vela NPU" on a chip the NPU graphs are not built for; the panel prints an
                # unknown hint id as it is, so the id is the sentence
                out["hint"] = {"id": chip["note"], "code": "chip_no_npu", "soc": self.dev.get("soc") or "",
                               "chip": self.dev.get("machine") or self.dev.get("gpu") or ""}  # the panel words it
        o = s3.get("opts") or {}
        nx_fg = bool(getattr(self, "npu_extra", None) and (self.npu_extra.read(appid) or {}).get("fg"))
        out["llfg_on"] = appid in self.up.cfg.get("llfg_pending", []) or \
            (not nx_fg and bool(self.lat.wanted(appid).get("on"))) or \
            bool(s3.get("installed") and (o.get("fg") or (not nx_fg and o.get("latency")) or o.get("fps", "off") != "off"))
        return out

    def _live_migrate(self, appid, kind, s3, npu_st):
        """0.8.15, silently: the live values of a set-up game as the panel sets them now -- a model of its own (an old
        Vela AI / SR setting: FSR 4 in RE4, SGSR 2 elsewhere), FSR 4 on the NPU and exact whenever the NPU is ready (an old
        NPU off / fast setting goes), no ratio / npukick (live.py drops them), and OptiScaler.ini without our
        UpscaleRatioOverride (the render size is the game's DLSS / FSR preset again)."""
        lv = s3.get("live") or {}
        model = presets.plan(kind, lv)["model"] if lv.get("model") in presets.MODELS else presets.legacy_model(kind == "static")
        if self._chip_off(model):  # a game set to FSR 4 before (or by an old setting) gets this chip's model
            model = self._default_model(kind, s3, npu_st)
        want = presets.live_wanted(model, npu_st)
        if any(lv.get(k) != v for k, v in want.items()):
            lv = self.live.set(appid, want)
        s3["live"] = lv
        if kind != "static" and (s3.get("opts") or {}).get("ratio", "game") != "game":
            self.s3.set_ini(appid, {"mode": "custom", "ratio": "game", "res": "auto"})
            decky.logger.info(f"{appid}: OptiScaler.ini UpscaleRatioOverride off (the game's preset sets the render)")
        return lv

    # ---- 0.8.9: Vela LL / Vela FG removed; what they left in a game goes off exactly as their off-switches did ----

    def _llfg_active(self, appid):
        st = self.s3.status(appid)
        o = st.get("opts") or {}
        nx_fg = bool(getattr(self, "npu_extra", None) and (self.npu_extra.read(appid) or {}).get("fg"))
        return (not nx_fg and bool(self.lat.wanted(appid).get("on"))) or \
            bool(st["installed"] and (o.get("fg") or (not nx_fg and o.get("latency")) or o.get("fps", "off") != "off"))

    def _llfg_pending(self, appid, add):
        with self.up.lock:
            p = set(self.up.cfg.get("llfg_pending", []))
            p = p | {appid} if add else p - {appid}
            if sorted(p) != self.up.cfg.get("llfg_pending", []):
                self.up.cfg["llfg_pending"] = sorted(p)
                self.up._save()

    def _llfg_off(self, appid, launch_options):
        """LL off (UE4 Engine.ini back, latency.py), FG / LL / frame limit off in OptiScaler.ini, the FG DLL out, the
        launch options without OPTI_SGSRFG=1 (None: the backend's own record; the panel sends Steam's real ones)."""
        running = gameutil.running_appids()
        scan = self.s3.scan(appid, fresh=True)
        if self.lat.read(appid) is not None or self.lat.wanted(appid).get("on"):
            self.lat.set(appid, False, "off", scan, appid in running)
        st = self.s3.status(appid)
        if st["installed"]:
            res = self._s3_enable(appid, {**st["opts"], "fg": False, "latency": False, "fps": "off"}, launch_options, None)
            if launch_options is not None:
                launch_options = res["launch_options"]
        if launch_options is not None:
            self._llfg_pending(appid, False)
        return {"launch_options": launch_options}

    def _llfg_migrate(self):
        # V15 (audit 2026-11-09): once. LL / FG left the panel in 0.8.9, yet every plugin start asked s3.status of every set-up
        # game on the event loop (a cold folder walk, an md5 of the kit DLL, up to 2 MB of log each): with 15 games on an SD
        # card the panel sat on "Loading" until all walks ended. No game can get LL / FG again, so one clean pass is enough.
        if self.up.cfg.get("llfg_migrated"):
            return
        games = set(self.up.cfg.get("sgsr3", []))
        try:
            d = os.path.dirname(self.lat._state_path("0"))
            games |= {f[:-5] for f in os.listdir(d) if f.endswith(".json")}
        except OSError:
            pass
        for appid in sorted(games):
            if self._llfg_active(appid):
                self._llfg_off(appid, None)
                self._llfg_pending(appid, True)
        with self.up.lock:
            self.up.cfg["llfg_migrated"] = True
            self.up._save()

    async def llfg_off(self, appid, launch_options):
        return await self._run(self._llfg_off, str(appid), launch_options)

    def _launch_keep(self, appid, launch_options, vk=None):
        """0.8.15: the launch options of a game Vela is set up in, as they are meant to be: the NPU layer's tokens in
        (whenever the layer is in the plugin and the system component is installed; a console without them gets none) and no
        VELA_FSR2_ALGO (0.8.13 / 0.8.14 wrote =ai after Vela AI had left). The states of sgsr3 / npu forget the token too,
        so the undo (exact restore) still matches. Returns the options to set (None stays None)."""
        launch = launch_options
        if launch is not None and self.s3.launch_legacy(appid):
            # 0.8.17: a setup of an older Vela gets the record of Vela's own tokens; options it never edited since get
            # back what the older Vela took out of the player's (sgsr3.migrate_launch). The layer's tokens first out
            # (exact), in again below
            if (self.npu.read(appid) or {}).get("on"):
                launch = self.npu.disable(appid, launch)
            launch = self.s3.migrate_launch(appid, launch)
        self.npu.rewrite_state(appid, sgsr3.drop_legacy_env)
        self.s3.rewrite_launch_set(appid, sgsr3.drop_legacy_env)
        launch = sgsr3.drop_legacy_env(launch)
        # 0.8.15: a game whose Steam launch entries pass their own API flag gets no -dx12 from Vela (UE: "-d3d12, -d3d11
        # ... mutually exclusive" when our -dx12 meets the DX11 entry's -dx11); the npu state remembers it too. 0.8.17:
        # only the -dx12 Vela added goes, a flag the player has is his
        if self.s3.drop_our_dx12(appid):
            ours = {"args": [sgsr3.DX12_ARG]}
            launch = launchopts.remove(launch, ours)
            self.npu.rewrite_state(appid, lambda t: launchopts.remove(t, ours))
        if self.npu.ready():
            return self.npu.enable(appid, launch, vk)  # vk: the Vulkan GPU-spoof tokens of an allow-listed game (None: as they are)
        return self.npu.disable(appid, launch)

    def _launch_pending(self, appid, s3):
        """Whether Steam's launch options of this game still need _launch_keep (the panel calls launch_fix once when it
        shows the game): the layer's tokens are not in, or VELA_FSR2_ALGO is in what Vela recorded."""
        nf = getattr(self, "nofg", None)
        if nf is not None and nf.launch_pending(appid, gameutil.running_appids()):
            return True  # NOFG: an older build's lp0 layer (frame generation, FSR 4 for any game): launch_fix takes it out
        if not s3.get("installed"):
            return False
        if self.s3.migrate_pending(appid) and appid not in gameutil.running_appids():
            return True  # 0.8.20: a copy setup moves to the overlay
        if self.s3.stub_move_pending(appid) and appid not in gameutil.running_appids():
            return True  # RSL: an overlay setup of a launcher-stub game moves to the game folder
        if self.s3.launch_legacy(appid):
            return True  # 0.8.17: set up by an older Vela, no record of its own tokens yet
        if self._launch_lost(appid):
            return True  # V03: Steam's options lost what Vela put in (pasted over, reset): launch_fix puts it back
        st = self.npu.read(appid) or {}
        if self.npu.ready() and not st.get("on"):
            return True
        if self.s3.dx12_fix_pending(appid):
            return True
        return any(sgsr3.LEGACY_ENV.search(t) for t in (st.get("launch_prev"), st.get("launch_set"),
                                                        self.s3.launch_set(appid)) if isinstance(t, str))

    def _not_in_launch(self, appid, s3, running):
        """V03c (audit 2026-11-09): the game is set up but Vela is not in its launch, and launch_fix cannot mend it:
        "wrapped": an overlay setup in launcher mode whose Steam options wrap %command% in a shell command (no launcher can
        stand in front, V02); "left_out": vela-launch left the kit out of the run that is going on (its launch.log says why).
        None otherwise. The panel shows a neutral existing text for both until the owner picks the wording (NIGHT/QUESTIONS.md)."""
        if not s3.get("installed"):
            return None
        seen = getattr(self, "_launch_seen", {}).get(appid)
        if isinstance(seen, str) and self.s3.install_mode(appid) == "launcher" and launchopts.wrapped_cmd(seen) \
                and velakit.LAUNCHER_TOKEN not in launchopts.words(seen):
            return "wrapped"
        if s3.get("kit_missing"):
            return "left_out"  # KIT1: vela-launch refuses an incomplete kit on every launch: the panel says so also while idle
        runs = running if isinstance(running, bool) else appid in running   # the game's own flag, or the set of running games
        if runs and self.s3.left_out(appid, gameutil.run_started(appid)):
            return "left_out"
        return None

    def _launch_lost(self, appid):
        """V03 (audit 2026-11-09): the game is set up, and Steam's launch options as the panel last read them no longer carry
        what Vela put in: the launcher token (an overlay setup in launcher mode) or the NPU layer's tokens (a copy setup).
        The game then starts without Vela while the panel says On. Options not read yet, or options that wrap %command% in a
        shell command (V02: no launcher can stand in front): False."""
        seen = getattr(self, "_launch_seen", {}).get(appid)
        if not isinstance(seen, str):
            return False
        have = launchopts.words(seen)
        if self.s3.install_mode(appid) == "launcher":
            return velakit.LAUNCHER_TOKEN not in have and not launchopts.wrapped_cmd(seen)
        st = self.npu.read(appid) or {}
        if st.get("on") and seen != st.get("launch_set"):
            return any(t not in have for t in st.get("tokens") or ())
        return False

    def _launch_fix(self, appid, launch_options):
        """V03: also puts back what Steam's options lost (_launch_lost).
        The panel's one-time migration of a game set up by an older Vela (0.8.15): see _launch_keep. 0.8.20: a game set
        up by copying into its folder moves to the overlay while it is closed (_overlay_migrate)."""
        nf = getattr(self, "nofg", None)
        if launch_options is not None and nf is not None and nf.launch_pending(appid, gameutil.running_appids()):
            # NOFG (owner 2026-11-15, frame generation out of Vela): the older build's layer out of Steam's options, byte for byte when
            # nobody edited them (else exactly its tokens); not while the game runs. FSR 4 for any game (NOFSR) had the NPU layer's
            # tokens on top: they go first, so each restores exactly. Then the kit's own fix (its upscaler stays as it is).
            if (nf.read(appid) or {}).get("on") and (self.npu.read(appid) or {}).get("on"):
                launch_options = self.npu.disable(appid, launch_options)
            launch_options = nf.launch_fix(appid, launch_options)
        if launch_options is None or not self.s3.status(appid)["installed"]:
            return {"launch_options": launch_options}  # Steam's options not read: nothing to rewrite
        if self.s3.migrate_pending(appid) and appid not in gameutil.running_appids():
            return {"launch_options": self._overlay_migrate(appid, launch_options)}
        if self.s3.stub_move_pending(appid) and appid not in gameutil.running_appids():
            return {"launch_options": self._copy_migrate(appid, launch_options)}
        mode = self._kit_mode(appid, None, launch_options)
        if mode is None:
            return {"launch_options": self._launch_keep(appid, launch_options)}
        kit = self._launch_keep(appid, self.s3.kit_options(appid))
        return {"launch_options": self._kit_out(appid, launch_options, kit, mode)}

    def _kit_mode(self, appid, model, launch_options):
        """The overlay mode ("wrapper" / "launcher") the launch options of this change go through, None: Steam's options
        as before (a copy setup, the any-game layer, Off of a game not set up)."""
        m = self.s3.install_mode(appid)
        if m:
            return None if m == "copy" else m
        if model == "off" or self.ag.status(appid, self.s3.scan(appid)).get("installed"):
            return None
        m = self.s3.setup_mode(appid, launch_options)
        return None if m == "copy" else m

    def _kit_out(self, appid, launch_options, kit_options, mode):
        """After an overlay change: Vela's own options into the kit (vela-launch applies them), and Steam's options: the
        launcher token in while Vela is on and exactly out after Off (launcher mode), the player's as they are (wrapper)."""
        on = self.s3.install_mode(appid) is not None
        if on:
            self.s3.set_kit_options(appid, kit_options)
        if mode != "launcher":
            return launch_options
        return self.s3.steam_options(appid, launch_options, on)

    def _overlay_migrate(self, appid, launch_options):
        """A copy setup to the overlay (game closed): the game's files come back from the backup (md5-checked: a failed
        check raises and the game stays as it is), Vela's tokens leave Steam's options exactly, then the same options go
        into the kit. The live model (/tmp/vela-live) is not touched."""
        st = self.s3.read_state(self.s3.where(appid)) or {}
        npu_on = bool((self.npu.read(appid) or {}).get("on"))
        launch = self.npu.disable(appid, launch_options) if npu_on else launch_options
        res = self.s3.disable(appid, launch)
        launch = res["launch_options"]
        mode = self.s3.setup_mode(appid, launch)
        if mode == "copy":  # the overlay stopped working in the meantime: set up as before
            r = self.s3.enable(appid, st.get("opts"), launch, res.get("resolution"), mode="copy")
            return self.npu.enable(appid, r["launch_options"]) if npu_on else r["launch_options"]
        try:
            r = self.s3.enable(appid, st.get("opts"), self.s3.kit_options(appid), res.get("resolution"), mode=mode)
        except Exception as e:
            # V09 (audit 2026-11-09): the copy setup is already gone (s3.disable above). Raising here left the game Off with
            # Vela's copy-mode tokens in Steam's options for ever (the panel writes nothing after an error). The copy setup
            # goes back as it was; when that fails too the answer is the options without Vela's tokens (the truth: Off).
            decky.logger.exception(f"move to the overlay failed for {appid}: {e}")
            try:
                r = self.s3.enable(appid, st.get("opts"), launch, res.get("resolution"), mode="copy")
                return self.npu.enable(appid, r["launch_options"]) if npu_on else r["launch_options"]
            except Exception:
                decky.logger.exception(f"the copy setup of {appid} could not be put back either: Vela is off for it")
                return launch
        kit = self.npu.enable(appid, r["launch_options"]) if npu_on else r["launch_options"]
        if isinstance(st.get("launch_prev"), str) and st.get("launch_prev") == st.get("launch_set"):
            # the record took Vela's own options for the player's, so the restore gave Vela's tokens back
            launch = sgsr3.drop_kit_env(launch, kit)
        self.s3.log(f"sgsr3: {appid}: moved from the game folder to the overlay ({mode})")
        return self._kit_out(appid, launch, kit, mode)

    def _copy_migrate(self, appid, launch_options):
        """RSL: an overlay setup of a game Steam starts through a launcher stub (PlayRDR2.exe ...) into the game folder
        (game closed): the kit goes off (nothing was in the game folder), Steam's options lose exactly the launcher token
        (launcher mode; the wrapper mode never edited them), then the same choices are set up the copy way (backup,
        restore on Off). A copy setup that fails leaves the game Off with the options as they were before Vela."""
        st = self.s3.read_state(self.s3.where(appid)) or {}
        mode = self.s3.install_mode(appid)
        npu_on = bool((self.npu.read(appid) or {}).get("on"))
        kit = self.s3.kit_options(appid)
        kit = self.npu.disable(appid, kit) if npu_on else kit
        res = self.s3.disable(appid, kit)
        launch = self._kit_out(appid, launch_options, res["launch_options"], mode)
        try:
            r = self.s3.enable(appid, st.get("opts"), launch, res.get("resolution"), mode="copy")
        except Exception as e:
            decky.logger.exception(f"move to the game folder failed for {appid}: {e}")
            return launch
        self.s3.log(f"sgsr3: {appid}: moved from the overlay ({mode}) to the game folder: Steam starts it through a launcher stub")
        return self.npu.enable(appid, r["launch_options"]) if npu_on else r["launch_options"]

    def _launch_fix_seen(self, appid, launch_options):
        out = self._launch_fix(appid, launch_options)
        if isinstance(out.get("launch_options"), str):  # V03: what Steam's options are after the fix (the panel sets them)
            self._launch_seen = {**getattr(self, "_launch_seen", {}), appid: out["launch_options"]}
        return out

    async def launch_fix(self, appid, launch_options):
        return await self._run(self._launch_fix_seen, str(appid), launch_options)

    def _apply_model(self, appid, model, launch_options, resolution):
        """0.8.20: in an overlay setup the modules edit the kit's own options instead of Steam's (_kit_out)."""
        if launch_options is None:
            raise RuntimeError(sgsr3.NOT_READ)
        mode = self._kit_mode(appid, model, launch_options)
        if mode is None:
            return self._apply_model_opts(appid, model, launch_options, resolution)
        # the kit's options are what is edited, but the API check reads the PLAYER's (Steam's) options: -force-vulkan is in
        # those, not in the kit's (found on the console 2026-11-24: the check saw the kit's options and never the switch)
        res = self._apply_model_opts(appid, model, self.s3.kit_options(appid), resolution, mode, steam_options=launch_options)
        res["launch_options"] = self._kit_out(appid, launch_options, res["launch_options"], mode)
        return res

    def _apply_model_opts(self, appid, model, launch_options, resolution, mode=None, steam_options=None):
        """The model picked by hand: fsr4, fsr3, dittosr, sgsr2 or "off". The first pick puts the files in (resolution =
        Steam's override as it is, for the undo); a change in a game that is on is live (model=) plus the NPU layer in
        the launch options. FSR 4 gets the NPU when it is ready (picking it again keeps the choice);
        FSR 3 / SGSR 2 keep the layer's tokens (0.8.15: the live key alone turns the NPU off). Returns the launch options for the frontend to set and Steam's override (None =
        leave it)."""
        if launch_options is None:
            # 0.8.17: the panel could not read Steam's options (null): nothing is set up, switched or undone on a guess
            # (0.8.16 then wrote its own options over the player's, and Off put back "")
            raise RuntimeError(sgsr3.NOT_READ)
        scan = self.s3.scan(appid, fresh=True)
        s3 = self.s3.status(appid)
        ag = self.ag.status(appid, scan, appid in gameutil.running_appids())
        model = presets.RETIRED_MODELS.get(model, model)  # 0.8.15: a stale panel's fsr4lite is fsr4; fsr4lite is never written
        if model == "off":
            res = {"launch_options": launch_options, "resolution": None}
            if s3["installed"]:
                res = self._s3_disable(appid, launch_options)
            elif ag["installed"]:
                res = self._ag_disable(appid, launch_options)
            return {"launch_options": res["launch_options"], "resolution": res.get("resolution"), "model": "off"}
        if model not in presets.MODELS and model != "auto":
            raise ValueError(f"unknown model {model}")
        if ag["installed"]:
            raise RuntimeError("the old any-game layer is on for this game: pick «Off» first")
        if getattr(self, "npu", None):
            s3["npu"] = self.npu.status(appid)
        v = self._check(appid, scan, s3, ag, steam_options if isinstance(steam_options, str) else launch_options)
        if v["kind"] not in presets.KINDS:
            raise RuntimeError(f"not supported: {v['reason']}")
        if model == "auto":  # 0.8.16: the device's best model for this game (presets.default_model)
            model = self._default_model(v["kind"], s3, s3.get("npu"), bool(v.get("vulkan")), appid)
        if not dict(self._models(v["kind"], s3, bool(v.get("vulkan")), appid)).get(model):
            raise RuntimeError(f"{model} is not available for this game")
        override = None
        if not s3["installed"]:
            # If Universal NPU SR was active (e.g. Control DX11 fallback), disable it cleanly before enabling built-in FSR/DLSS
            nx = getattr(self, "npu_extra", None)
            if nx is not None and (nx.read(appid) or {}).get("sr", "off") != "off":
                launch_options = nx.apply(appid, launch_options, sr="off")
            # 0.8.15: no ratio override: the game's own DLSS / FSR preset sets the render
            opts = {**s3["opts"], "mode": "custom", "model": "auto", "res": "auto", "algo": "student", "ratio": "game"}
            res = self._s3_enable(appid, opts, launch_options, resolution, mode)
            launch = res["launch_options"]
            override = res.get("resolution")
        else:
            launch = launch_options
        # 0.8.15: FSR 4 always on the NPU when it is ready, exact; the layer's tokens stay in the launch options of a
        # set-up game whatever the model, so FSR 3 -> FSR 4 needs no restart
        try:
            # the Vulkan GPU spoof: every native Vulkan game, only while a DLSS-path model is the pick (presets.VK_DLSS_MODELS)
            vk = bool(v.get("vulkan")) and model in presets.VK_DLSS_MODELS
            launch = self._launch_keep(appid, launch, vk)
            self.live.set(appid, presets.live_wanted(model, self.npu.status(appid)))
        except Exception:
            # V09 (audit 2026-11-09): a FIRST setup that fails here (for example /tmp full: the live file) had its files in
            # and its state written, but the panel writes no launch options after an error: the panel showed On and nothing
            # ran. The setup just made is taken out again, so the error leaves the game as it was: Off.
            if not s3["installed"]:
                try:
                    self._s3_disable(appid, launch)
                except Exception:
                    decky.logger.exception(f"undo of the failed first setup of {appid}")
            raise
        # the window is always the full screen (resolution = Steam's override as the panel read it)
        win = presets.window_size(resolution)
        if win is not None and win != presets.SCREEN:
            override = "Default"
            if appid in gameutil.running_appids():
                self._win_restart.add(appid)
        return {"launch_options": launch, "resolution": override, "model": model}

    async def apply_model(self, appid, model, launch_options, resolution):
        if str(appid) in _cn_read_excluded():
            return {"ok": True, "skipped": True, "note": "该游戏已排除，Vela 不介入"}
        res = await self._run(self._apply_model, str(appid), str(model), launch_options, resolution)
        if str(model) != "off" and sgsr3.is_shortcut(appid):
            self.s3.learned.confirm(appid)  # the player set Vela up for the game the panel named
            self.s3.cache.pop(str(appid), None)
        return res

    def _apply_npu_extra(self, appid, launch_options, sr=None, fg=None, fg_mult=None, fg_cap=None):
        if launch_options is None:
            raise RuntimeError(sgsr3.NOT_READ)
        nx = getattr(self, "npu_extra", None)
        if nx is None:
            raise RuntimeError("npu_extra is not initialized")
        new_launch = nx.apply(appid, launch_options, sr=sr, fg=fg, fg_mult=fg_mult, fg_cap=fg_cap)
        if isinstance(new_launch, str):
            self._launch_seen = {**getattr(self, "_launch_seen", {}), appid: new_launch}
        running = appid in gameutil.running_appids()
        st = nx.status(appid, running=running, launch_options=new_launch)
        scan = self.s3.scan(appid)
        s3_st = self.s3.status(appid)
        s3_on = bool(s3_st.get("installed"))
        ag_on = bool(self.ag.status(appid, scan).get("installed"))
        if fg is not None:
            # Auto Low-Latency Stack for FrameGen (-37..-47 ms): UE r.OneFrameThreadLag=0 + Reflex/LatencyFleX
            try:
                self.lat.set(appid, bool(fg), "off", scan, running=running)
            except Exception as e:
                decky.logger.info(f"npu_extra: auto low-latency Engine.ini skipped for {appid}: {e}")
            if s3_on:
                try:
                    self.s3.set_ini(appid, {**(s3_st.get("opts") or {}), "latency": bool(fg)})
                except Exception as e:
                    decky.logger.info(f"npu_extra: auto low-latency OptiScaler.ini skipped for {appid}: {e}")
        self._sync_gamescope(appid, s3_on, ag_on or st["sr"] != "off")
        resolution = None
        if sr is not None and not s3_on:
            # Auto-Resolution for Universal NPU SR: Steam Gamescope boots the game directly at the
            # exact target input size (960x540 or 1280x720) while VELA_NPUSR upscales straight to
            # 1920x1080 full-screen — no manual Windowed-mode dance needed!
            if st["sr"] in ("performance", "ultra"):
                resolution = "960x540"
            elif st["sr"] == "quality":
                resolution = "1280x720"
            else:
                resolution = "Default"
        return {"launch_options": new_launch, "npu_extra": st, "resolution": resolution}

    async def apply_npu_sr(self, appid, mode, launch_options):
        return await self._run(self._apply_npu_extra, str(appid), launch_options, str(mode), None, None)

    async def apply_npu_fg(self, appid, on, launch_options, mult=None, cap=None):
        return await self._run(
            self._apply_npu_extra, str(appid), launch_options, None, bool(on),
            None if mult is None else int(mult),
            None if cap is None else int(cap),
        )

    def _fix_conflict(self, appid, tokens, launch_options):
        appid = str(appid)
        cleaned = self.npu_extra.remove_conflict(appid, launch_options, tokens)
        if isinstance(cleaned, str):
            self._launch_seen = {**getattr(self, "_launch_seen", {}), appid: cleaned}
        return {"launch_options": cleaned}

    async def fix_conflict(self, appid, tokens, launch_options):
        return await self._run(self._fix_conflict, str(appid), list(tokens or []), launch_options)

    def _window_fix(self, appid):
        """0.8.15: the panel puts Steam's window of a set-up game back to the full screen (an old window pick of 720p / 900p
        or Steam's own setting). A running game takes it at its next start: the hint then says to restart it."""
        # V06 (audit 2026-11-09): only for a game Vela is set up in. It answered "Default" for ANY appid: a stale window_fix
        # flag of the game shown before reset another game's Steam resolution
        if not self.s3.status(appid).get("installed"):
            return {"resolution": None}
        if appid in gameutil.running_appids():
            self._win_restart.add(appid)
        return {"resolution": "Default"}

    async def window_fix(self, appid):
        return await self._run(self._window_fix, str(appid))

    def _s3_enable(self, appid, opts, launch_options, resolution, mode=None):
        if self.ag.status(appid, self.s3.scan(appid)).get("installed"):
            raise RuntimeError("the layer upscale is on for this game: switch it off first")
        want = self.lat.wanted(appid)
        # the NPU layer's tokens sit on top of SGSR 3's: off before, on again after, so each restores exactly
        # (0.8.17: Steam's options not read: neither changes them, sgsr3 keeps its record)
        npu_on = bool((self.npu.read(appid) or {}).get("on")) and launch_options is not None
        if npu_on:
            launch_options = self.npu.disable(appid, launch_options)
        res = self.s3.enable(appid, {**(opts or {}), "latency": want["on"], "fps": want["fps"]}, launch_options,
                             resolution, mode)
        if npu_on:
            res["launch_options"] = self.npu.enable(appid, res["launch_options"])
        self._sync_gamescope(appid, True, False)
        cfg = self._game_cfg(appid)
        if cfg:
            self.cfg.enable(appid, res["status"]["scan"].get("install_dir"), cfg, appid in gameutil.running_appids())
        self.floor.enable(appid)
        self.floor.reconcile(gameutil.running_appids())
        return res

    def _s3_disable(self, appid, launch_options):
        # V09 (audit 2026-11-09): the NPU layer's state goes only after s3.disable is through. It was dropped first; when
        # s3.disable then raised ("restore check failed") the retry no longer knew the layer's tokens and left them in the
        # player's launch options for good.
        npu_on = bool((self.npu.read(appid) or {}).get("on"))
        launch = self.npu.disable(appid, launch_options, dry=True) if npu_on else launch_options
        res = self.s3.disable(appid, launch)
        if npu_on:
            self.npu.disable(appid, launch_options)
            self.live.set(appid, {"npu": None})
        self.floor.disable(appid, gameutil.running_appids())
        self._sync_gamescope(appid, False, False)
        self.cfg.disable(appid, appid in gameutil.running_appids())
        return res

    def _ag_disable(self, appid, launch_options):
        scan = self.s3.scan(appid)
        res = self.ag.disable(appid, launch_options, scan, appid in gameutil.running_appids())
        self._sync_gamescope(appid, False, False)
        return res

    async def game_state(self, appid, window=None, launch=None):
        # V05: the panel polls every 1.5 s; while a long call holds the lock the polls for the same game share ONE waiting
        # call (they would pile up behind the lock and run one after the other when it is free)
        key = (str(appid), None if window is None else str(window), launch if isinstance(launch, str) else None)
        wait = self.__dict__.setdefault("_gs_wait", {})
        t = wait.get(key)
        if t is None or t.done():
            for k in [k for k, v in wait.items() if v.done()]:
                wait.pop(k, None)
            t = wait[key] = asyncio.ensure_future(self._run(self._game_state, *key))
        return await asyncio.shield(t)
