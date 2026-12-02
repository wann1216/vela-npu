#!/usr/bin/env python3
"""在 Vela 0.15.7-cn2 上恢复/定制面板（幂等）。

用法：python3 vela_restore_patch.py <plugin_dir>
  <plugin_dir> 默认为 /var/home/armada/homebrew/plugins/Vela

改动：
  后端 main.py  —— NPU 安装脚本下载：去掉失效镜像 gh-proxy.com，3 轮 × 3 源重试 + 完整性校验
  前端 dist/index.js（6 项）：
    1) 禁用按钮灰态（.vela-disabled !important，防手柄聚焦被 gpfocus 刷白）
    2) 系统文件卡片齐全文案补「按钮变灰属正常」
    3) 删掉指向上游 zrprod9-cmyk/vela 的 UpdateSection（点更新会覆盖中文版）
    4) 底部更新区 = 「自动检查更新」开关 + 简介（不放手动更新按钮；指向 wann1216/vela-npu 的 Release）
    5) 「从 Vela 排除此游戏」开关移到面板最上面
    6) 返回值解包：后端 _run 统一包 {ok,data}，而中文版的 cn* 调用用裸 callable 直读
       r.auto/r.list/r.installed —— 全读在信封层（永远 undefined），表现为
       「自动更新开关存不上/一直显示关」「按钮文字更新剩下的 NaN 项」「排除开关不亮」。
       用 _cnUnwrap 解出 data 再交给界面。
    7) 处理器预设（v3）：识别本机处理器（device.py 的 soc）自动预选模板，四方块保留用于
       选模板（865=30帧/720p、8 Gen 2=60帧/720p、8 Gen 3=60帧/1080p、Q8=60帧/1080p），
       「套用模板」收成一个按钮。打开新游戏且设置「原封未动」（分辨率 Default/Native 且
       帧率上限为 0）时自动套用一次，手动调过的不覆盖。帧率=FG Base FPS Cap、
       分辨率=Steam 每游戏分辨率覆盖；预设分辨率不再被 window_fix 自动重置回全屏；
       芯片选择记住为本机默认。
重复执行会跳过已应用的改动；插件每次更新后重跑一遍。
"""
import os
import sys

PLUGIN = sys.argv[1] if len(sys.argv) > 1 else "/var/home/armada/homebrew/plugins/Vela"
MAIN = os.path.join(PLUGIN, "main.py")
JS = os.path.join(PLUGIN, "dist", "index.js")


def _write(path, s):
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)


def patch(path, pairs):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    orig = s
    for tag, old, new in pairs:
        olds = old if isinstance(old, (list, tuple)) else [old]
        if new and new in s:
            print(f"  [skip] {tag}: 已应用")
            continue
        hit = next((o for o in olds if o in s), None)
        if hit is None:
            if not new:
                print(f"  [skip] {tag}: 已应用")
                continue
            raise SystemExit(f"  [FAIL] {tag}: 找不到锚点，请检查插件版本")
        s = s.replace(hit, new, 1)
        print(f"  [ok]   {tag}")
    if s != orig:
        _write(path, s)


# ---- 后端：NPU 安装脚本下载 ----
OLD_URLS = '''CN_NPU_URLS = ["https://ghfast.top/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://gh-proxy.com/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh"]'''
NEW_URLS = '''# 实测：gh-proxy.com 0/3（失效，别用）；ghfast.top / ghproxy.net 约 2/3；直连 3/5。
# 下载放在 shell 里做 3 轮 × 3 源轮转，每源再重试 2 次，并校验脚本体积与关键标记。
CN_NPU_URLS = ["https://ghfast.top/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://ghproxy.net/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh"]'''
# 注意：锚点必须连默认安装那两行一起吃掉。V1/V2 的替换文本里已经重写了这两行，
# 只锚 for 循环那一行的话，从原版重建会多出两条 --force 残留（历史上掌机是手改的，所以没暴露）。
OLD_LOOP_HEAD = "    'for u in ' + \" \".join(CN_NPU_URLS) + '; do curl -fsSL \"$u\" -o /tmp/vela-npu.sh && break; done; '"
OLD_LOOP_TAIL = ("\n    'if [ -e /dev/disk/by-partlabel/dsp_a ]; then bash /tmp/vela-npu.sh --force; '\n"
                 "    'else VELA_NPU_PART=/tmp/dsp.img bash /tmp/vela-npu.sh --force; fi'")
OLD_LOOP = OLD_LOOP_HEAD + OLD_LOOP_TAIL
NEW_LOOP_V1 = ("    ': > /tmp/vela-npu.sh; '\n"
               "    'for r in 1 2 3; do for u in ' + \" \".join(CN_NPU_URLS) + '; do '\n"
               "    'curl -fsSL --connect-timeout 15 --max-time 180 --retry 2 --retry-delay 1 \"$u\" -o /tmp/vela-npu.sh && '\n"
               "    '[ $(stat -c%s /tmp/vela-npu.sh 2>/dev/null || echo 0) -gt 8000 ] && '\n"
               "    'grep -q \"no dsp partition\" /tmp/vela-npu.sh && break 2; done; done; '\n"
               "    '[ -s /tmp/vela-npu.sh ] || { echo \"三个镜像都拿不到安装脚本\"; exit 1; }; '\n"
               "    'if [ -e /dev/disk/by-partlabel/dsp_a ]; then bash /tmp/vela-npu.sh --force; '\n"
               "    'else VELA_NPU_PART=/tmp/dsp.img bash /tmp/vela-npu.sh --force; fi'")
# v2：141.8MB 的 NPU 包也走镜像轮转 + 断点续传 + 卡死弃源，校验 sha256 后 --local 装，
# 不再依赖安装脚本里那条直连 GitHub 的 curl（线路抖动时干等）。
NEW_LOOP_V2 = ("    ': > /tmp/vela-npu.sh; '\n"
               "    'for r in 1 2 3; do for u in ' + \" \".join(CN_NPU_URLS) + '; do '\n"
               "    'curl -fsSL --connect-timeout 15 --max-time 180 --retry 2 --retry-delay 1 \"$u\" -o /tmp/vela-npu.sh && '\n"
               "    '[ $(stat -c%s /tmp/vela-npu.sh 2>/dev/null || echo 0) -gt 8000 ] && '\n"
               "    'grep -q \"no dsp partition\" /tmp/vela-npu.sh && break 2; done; done; '\n"
               "    '[ -s /tmp/vela-npu.sh ] || { echo \"三个镜像都拿不到安装脚本\"; exit 1; }; '\n"
               "    'VER=$(grep -oE \"^VER=[0-9]+\" /tmp/vela-npu.sh | head -1 | cut -d= -f2); '\n"
               "    'IMG=\"vela-npu-sysext-$VER.raw\"; '\n"
               "    'SHA=$(grep -oE \"^IMAGE_SHA256=[0-9a-f]{64}\" /tmp/vela-npu.sh | head -1 | cut -d= -f2); '\n"
               "    '[ -n \"$VER\" ] && [ -n \"$SHA\" ] || { echo \"安装脚本里找不到包名/校验值\"; exit 1; }; '\n"
               "    'BASE=\"https://github.com/zrprod9-cmyk/vela/releases/latest/download/$IMG\"; '\n"
               "    'getraw() { f=/tmp/vela-npu.raw; code=0; '\n"
               "    '  if [ -s \"$f\" ]; then curl -fL --connect-timeout 10 --max-time 900 --speed-limit 50000 --speed-time 12 -C - -o \"$f\" \"$1$BASE\" || code=$?; '\n"
               "    '  else curl -fL --connect-timeout 10 --max-time 900 --speed-limit 50000 --speed-time 12 -o \"$f\" \"$1$BASE\" || code=$?; fi; '\n"
               "    '  [ $code -eq 33 ] && rm -f \"$f\"; '\n"
               "    '  return $code; }; '\n"
               "    'for r in 1 2 3; do for m in \"https://ghfast.top/\" \"https://ghproxy.net/\" \"\"; do '\n"
               "    '  getraw \"$m\" && break 2; done; done; '\n"
               "    '[ $(stat -c%s /tmp/vela-npu.raw 2>/dev/null || echo 0) -gt 100000000 ] || { echo \"三个镜像都拿不到 NPU 包\"; exit 1; }; '\n"
               "    'echo \"$SHA  /tmp/vela-npu.raw\" | sha256sum -c --status || { echo \"NPU 包校验失败\"; rm -f /tmp/vela-npu.raw; exit 1; }; '\n"
               "    'if [ -e /dev/disk/by-partlabel/dsp_a ]; then bash /tmp/vela-npu.sh --force --local /tmp/vela-npu.raw; '\n"
               "    'else VELA_NPU_PART=/tmp/dsp.img bash /tmp/vela-npu.sh --force --local /tmp/vela-npu.raw; fi'")
print("后端:", MAIN)
patch(MAIN, [("镜像列表", OLD_URLS, NEW_URLS), ("NPU 包下载提速", [OLD_LOOP, OLD_LOOP_HEAD, NEW_LOOP_V1], NEW_LOOP_V2)])

# ---- 前端 ----
print("前端:", JS)
OLD_CSS_TAIL = "`;\nfunction VelaBtn("
NEW_CSS_TAIL = """.vela-btn.vela-disabled, .vela-btn.vela-disabled.gpfocus, .vela-btn.vela-disabled:focus, .vela-btn.vela-disabled.vela-focused {
  background: rgba(255, 255, 255, 0.06) !important;
  color: #64748b !important;
  opacity: 0.45 !important;
  border-color: rgba(255, 255, 255, 0.11) !important;
  box-shadow: none !important;
  transform: none !important;
}
`;
function VelaBtn("""
OLD_CLS = '''        active ? "vela-active" : "",
        focused ? "vela-focused" : "",'''
NEW_CLS = '''        active ? "vela-active" : "",
        focused ? "vela-focused" : "",
        disabled ? "vela-disabled" : "",'''
OLD_NOTE = 'children: done ? "无需操作" : "从 GitHub 获取（经国内镜像，约 145MB）"'
NEW_NOTE = 'children: done ? "无需操作（按钮变灰属正常）" : "从 GitHub 获取（经国内镜像，约 145MB）"'
OLD_UPSTREAM = "SP_JSX.jsx(UpdateSection, { up: up }), "
NEW_UPSTREAM = ""

INTRO = '''            SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 3, opacity: 0.75 }, children: [
                SP_JSX.jsx("div", { style: { fontSize: 11, fontWeight: 700, color: "#cbd5e1" }, children: "Vela 中文版 v" + VERSION }),
                SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#94a3b8" }, children: "骁龙掌机按游戏超分：用 FSR 4（NPU）/ FSR 3 / SGSR 2 替代游戏自带的 DLSS / FSR，画面与帧数自己选。" }),
                SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#64748b" }, children: "汉化与增补：wann1216/vela-npu · 上游：zrprod9-cmyk/vela（GPL-3.0）" })
            ] })'''

TOGGLE = '''            SP_JSX.jsx(VelaToggleRow, {
                label: "自动检查更新",
                description: "每天最多查一次 · 指向 wann1216/vela-npu 的 Release",
                checked: cnUpdAutoOn,
                onChange: async (v) => {
                    setCnUpdAutoOn(!!v);
                    try { await cnUpdAuto(!!v); } catch (e) { /* 忽略 */ }
                }
            }),'''

HEAD = '''    const renderCnUpdate = () => (SP_JSX.jsx(DFL.PanelSectionRow, {
        children: SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 6, marginTop: 12 }, children: [
'''
TAIL = '''        ] })
    }));'''

CNUP_NEW = HEAD + TOGGLE + "\n" + INTRO + "\n" + TAIL

# 状态一：cn2 原版（只有简介）
CNUP_PRISTINE = '''    const renderCnUpdate = () => (SP_JSX.jsx(DFL.PanelSectionRow, {
        children: SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 3, marginTop: 12, opacity: 0.75 }, children: [
            SP_JSX.jsx("div", { style: { fontSize: 11, fontWeight: 700, color: "#cbd5e1" }, children: "Vela 中文版 v" + VERSION }),
            SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#94a3b8" }, children: "骁龙掌机按游戏超分：用 FSR 4（NPU）/ FSR 3 / SGSR 2 替代游戏自带的 DLSS / FSR，画面与帧数自己选。" }),
            SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#64748b" }, children: "汉化与增补：wann1216/vela-npu · 上游：zrprod9-cmyk/vela（GPL-3.0）" })
        ] })
    }));'''
# 兼容：cn2 时代页脚写的是 vela-cn（旧包安装的状态），锚点按旧文案再备一份
CNUP_PRISTINE_CN2 = CNUP_PRISTINE.replace(
    "汉化与增补：wann1216/vela-npu", "汉化与增补：wann1216/vela-cn")

# 状态二：本补丁上一版（开关 + 手动更新按钮）
CNUP_BUTTON = HEAD + TOGGLE + '''
            SP_JSX.jsx(VelaBtn, {
                variant: "action", busy: cnBusy === "upd",
                onClick: async () => {
                    setCnBusy("upd");
                    try {
                        const r = await cnUpdCheck();
                        if (!r || !r.ok) {
                            toaster.toast({ title: "检查失败", body: String((r && r.error) || "网络不通"), duration: 5000 });
                        }
                        else if (r.has_update) {
                            const a = await cnUpdApply();
                            toaster.toast({ title: a && a.ok ? "已更新到 v" + r.latest : "更新失败", body: String((a && (a.note || a.error)) || ""), duration: 8000 });
                        }
                        else {
                            toaster.toast({ title: "已是最新", body: "当前 v" + r.current, duration: 4000 });
                        }
                    }
                    catch (e) { toaster.toast({ title: "更新失败", body: String(e), duration: 5000 }); }
                    finally { setCnBusy(""); }
                },
                children: [SP_JSX.jsx("div", { style: { fontSize: 12, fontWeight: 700, color: "#fff" }, children: "检查更新（有新版自动安装）" }),
                           SP_JSX.jsx("div", { style: { fontSize: 10, color: "#94a3b8" }, children: "当前 v" + VERSION + " · 汉化与增补：wann1216/vela-cn · 上游：zrprod9-cmyk/vela（GPL-3.0）" })]
            })
''' + TAIL


def patch_cnupdate(path):
    """两种来源状态（cn2 原版简介 / 上一版按钮版）都收敛到「开关 + 简介」。"""
    with open(path, encoding="utf-8") as f:
        s = f.read()
    if CNUP_NEW in s:
        print("  [skip] 底部更新区（开关+简介）: 已应用")
        return
    for name, old in (("按钮版", CNUP_BUTTON), ("原版", CNUP_PRISTINE), ("原版-cn2页脚", CNUP_PRISTINE_CN2)):
        if old in s:
            _write(path, s.replace(old, CNUP_NEW, 1))
            print(f"  [ok]   底部更新区（开关+简介，自{name}）")
            return
    raise SystemExit("  [FAIL] 底部更新区：找不到锚点，请检查插件版本")


OLD_CALLS = '''const cnExcludedList = callable("excluded_list");
const cnExcludedSet = callable("excluded_set");
const cnNpuInstall = callable("npu_install");
const cnPkgStatus = callable("cn_pkg_status");
const cnNpuState = callable("npu_state");
const cnUpdState = callable("cn_update_state");
const cnUpdAuto = callable("cn_update_auto");
const cnUpdCheck = callable("cn_update_check");
const cnUpdApply = callable("cn_update_apply");'''
NEW_CALLS = '''// 后端 _run 统一返回 {ok:true,data}；中文版这组调用原来用裸 callable 直读 r.auto/r.list，
// 全读在信封层（undefined）——开关存不上、按钮显示 NaN 项。这里统一解出 data。
const _cnUnwrap = (name) => {
    const fn = callable(name);
    return async (...args) => {
        const r = await fn(...args);
        return (r && r.data !== undefined) ? r.data : r;
    };
};
const cnExcludedList = _cnUnwrap("excluded_list");
const cnExcludedSet = _cnUnwrap("excluded_set");
const cnNpuInstall = _cnUnwrap("npu_install");
const cnPkgStatus = _cnUnwrap("cn_pkg_status");
const cnNpuState = _cnUnwrap("npu_state");
const cnUpdState = _cnUnwrap("cn_update_state");
const cnUpdAuto = _cnUnwrap("cn_update_auto");
const cnUpdCheck = _cnUnwrap("cn_update_check");
const cnUpdApply = _cnUnwrap("cn_update_apply");'''

# ---- 7) 处理器预设（2026-12-02）：收起式区块，点开一排处理器方块，一点套用「帧率上限 + 输出分辨率」 ----
# 865=30帧/720p，8 Gen 2=60帧/720p，8 Gen 3=60帧/1080p，Q8=60帧/1080p（用户给定档位）。
# 落点（研究定稿）：帧率=FG 的 Base FPS Cap（fg_cap，0/30/40/45/60，applyNpuFg 通道，
# 保留插帧开关与倍数只改上限）；分辨率=Steam 每游戏分辨率覆盖（SetAppResolutionOverride，
# 1080p 档写 "Default"=原生全屏）。预设记录写 cn-update.json（chip + apps），
# 并让 game_state 的 window_fix 不再把预设分辨率自动重置回全屏。
CHIP_PREF_FN = '''def cn_chip_pref(chip=None, appid=None, res=None):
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


def cn_update_check():'''

CHIP_METHOD = '''    async def cn_chip_pref(self, chip=None, appid=None, res=None):
        return await self._run(cn_chip_pref, chip, appid, res)

    async def cn_update_check(self):'''

patch(MAIN, [("处理器预设后端", "def cn_update_check():", CHIP_PREF_FN),
             ("处理器预设方法", "    async def cn_update_check(self):", CHIP_METHOD),
             ("预设分辨率不被重置",
              '            out["window_fix"] = win is not None and win != presets.SCREEN',
              '            out["window_fix"] = win is not None and win != presets.SCREEN and not _cn_preset_win(appid, win)')])

CHIP_CALLABLE = '''const cnUpdApply = _cnUnwrap("cn_update_apply");
const cnChipPref = _cnUnwrap("cn_chip_pref");'''

CHIP_HOOKS_OLD = '''    const [cnPkg, setCnPkg] = SP_REACT.useState(null);
    SP_REACT.useEffect(() => {
        (async () => { try { const r = await cnUpdState(); if (r && r.ok) setCnUpdAutoOn(!!r.auto); } catch (e) {} })();
    }, []);'''
CHIP_HOOKS_NEW = '''    const [cnPkg, setCnPkg] = SP_REACT.useState(null);
    const [cnChipOpen, setCnChipOpen] = SP_REACT.useState(false);
    const [cnChipSel, setCnChipSel] = SP_REACT.useState("");
    const [cnChipMsg, setCnChipMsg] = SP_REACT.useState("");
    SP_REACT.useEffect(() => {
        (async () => {
            try { const r = await cnUpdState(); if (r && r.ok) setCnUpdAutoOn(!!r.auto); } catch (e) {}
            try { const c = await cnChipPref(); if (c && c.chip) setCnChipSel(String(c.chip)); } catch (e) {}
        })();
    }, []);'''

CHIP_UI = '''    // ---- 处理器预设（cn2 增补）：收起式，点开一排处理器方块 ----
    const CN_CHIPS = [
        { key: "865", name: "865", sub: "30 帧 · 720p", res: "1280x720", cap: 30 },
        { key: "8gen2", name: "8 Gen 2", sub: "60 帧 · 720p", res: "1280x720", cap: 60 },
        { key: "8gen3", name: "8 Gen 3", sub: "60 帧 · 1080p", res: "Default", cap: 60 },
        { key: "q8", name: "Q8", sub: "60 帧 · 1080p", res: "Default", cap: 60 }
    ];
    const cnChipAuto = (soc) => {
        const s = String(soc || "").toUpperCase();
        if (s.indexOf("SM8550") >= 0 || s.indexOf("QCS8550") >= 0) return "8gen2";
        if (s.indexOf("SM8650") >= 0) return "8gen3";
        if (s.indexOf("SM8750") >= 0 || s.indexOf("SM8850") >= 0) return "q8";
        return "865";
    };
    const cnChipApply = async (c) => {
        setCnChipSel(c.key);
        setCnBusy("chip");
        setCnChipMsg("");
        try {
            await cnChipPref(c.key, game && game.appid ? String(game.appid) : null,
                             game && game.appid ? c.res : null);
            if (!game || !game.appid) {
                setCnChipMsg("已记住 " + c.name + "（" + c.sub + "）为本机默认；打开游戏页面点方块即可套用");
                return;
            }
            await setOverride(c.res);
            const nxv = (gs && gs.npu_extra) || {};
            await toggleNpuFg(!!nxv.fg, nxv.fg_mult ?? 2, c.cap);
            setCnChipMsg("已套用 " + c.name + "：" + c.sub + "（输出分辨率下次启动游戏生效）");
        } catch (e) {
            setCnChipMsg(String(e));
        } finally {
            setCnBusy("");
        }
    };
    const renderCnChip = () => {
        const sel = cnChipSel || cnChipAuto(gs && gs.device && gs.device.soc);
        return (SP_JSX.jsx(DFL.PanelSectionRow, {
            children: SP_JSX.jsxs("div", { style: { ...CARD, padding: "7px 9px", marginBottom: 6 }, children: [
                SP_JSX.jsx(VelaBtn, {
                    variant: "action", onClick: () => setCnChipOpen(!cnChipOpen),
                    children: SP_JSX.jsxs("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", width: "100%" }, children: [
                        SP_JSX.jsx("span", { style: { fontSize: 12, fontWeight: 700, color: "#fff" }, children: "处理器预设" }),
                        SP_JSX.jsx("span", { style: { fontSize: 10, color: "#94a3b8" }, children: (cnChipOpen ? "▾ 收起" : "▸ 点开选择") + (sel ? " · " + ((CN_CHIPS.find((x) => x.key === sel) || {}).name || "") : "") })
                    ] })
                }),
                cnChipOpen ? (SP_JSX.jsxs("div", { style: { display: "flex", gap: 5, marginTop: 7 }, children: CN_CHIPS.map((c) => (SP_JSX.jsx(VelaBtn, {
                    variant: "tile", active: sel === c.key, busy: cnBusy === "chip",
                    onClick: () => void cnChipApply(c),
                    style: { flex: "1 1 0", minWidth: 0, padding: "7px 1px", textAlign: "center" },
                    children: SP_JSX.jsxs("div", { style: { lineHeight: 1.35 }, children: [
                        SP_JSX.jsx("div", { style: { fontSize: 11, fontWeight: 700, color: sel === c.key ? "#fff" : "#cbd5e1" }, children: c.name }),
                        SP_JSX.jsx("div", { style: { fontSize: 9, color: "#94a3b8" }, children: c.sub })
                    ] })
                }, c.key))) })) : null,
                cnChipOpen ? (SP_JSX.jsx("div", { style: { fontSize: 9.5, color: "#64748b", marginTop: 5, lineHeight: 1.5 }, children: "点方块套用到当前游戏（帧率上限 + 输出分辨率，分辨率下次启动生效），并记住为本机默认。" })) : null,
                cnChipMsg ? (SP_JSX.jsx("div", { style: { fontSize: 10, color: "#7dd3fc", marginTop: 5 }, children: cnChipMsg })) : null
            ] })
        }));
    };
    const renderCnExclude = () => ('''

# v2（2026-12-02 定稿）：识别本机处理器自动套用模板，只留一个按钮（不再展开四方块）。
# 打开新游戏且「原封未动」（分辨率仍是 Default/Native 且帧率上限为 0）时自动套用一次；
# 手动调过的设置不覆盖。按钮可手动再套。
CHIP_HOOKS_V2 = '''    const [cnPkg, setCnPkg] = SP_REACT.useState(null);
    const [cnChipSel, setCnChipSel] = SP_REACT.useState("");
    const [cnChipMsg, setCnChipMsg] = SP_REACT.useState("");
    const [cnChipAutoDone] = SP_REACT.useState(() => ({}));
    SP_REACT.useEffect(() => {
        (async () => {
            try { const r = await cnUpdState(); if (r && r.ok) setCnUpdAutoOn(!!r.auto); } catch (e) {}
            try { const c = await cnChipPref(); if (c && c.chip) setCnChipSel(String(c.chip)); } catch (e) {}
        })();
    }, []);
    SP_REACT.useEffect(() => {
        try {
            if (!game || !game.appid || !gs || busy) return;
            const appid = String(game.appid);
            if (cnChipAutoDone[appid]) return;
            const nxv = gs.npu_extra || {};
            const capTouched = Number(nxv.fg_cap || 0) > 0;
            const rs = String(res || "").toLowerCase();
            const resTouched = rs !== "" && rs !== "default" && rs !== "native";
            cnChipAutoDone[appid] = true;
            if (capTouched || resTouched) return;
            const sel = cnChipSel || cnChipAuto(gs.device && gs.device.soc);
            void cnChipApply(CN_CHIPS.find((x) => x.key === sel) || CN_CHIPS[1], true);
        } catch (e) { /* 忽略 */ }
    }, [game && game.appid, gs]);'''

CHIP_UI_V2 = '''    // ---- 处理器预设（v2）：识别本机处理器自动套用模板，只留一个按钮 ----
    const CN_CHIPS = [
        { key: "865", name: "865", sub: "30 帧 · 720p", res: "1280x720", cap: 30 },
        { key: "8gen2", name: "8 Gen 2", sub: "60 帧 · 720p", res: "1280x720", cap: 60 },
        { key: "8gen3", name: "8 Gen 3", sub: "60 帧 · 1080p", res: "Default", cap: 60 },
        { key: "q8", name: "Q8", sub: "60 帧 · 1080p", res: "Default", cap: 60 }
    ];
    const cnChipAuto = (soc) => {
        const s = String(soc || "").toUpperCase();
        if (s.indexOf("SM8550") >= 0 || s.indexOf("QCS8550") >= 0) return "8gen2";
        if (s.indexOf("SM8650") >= 0) return "8gen3";
        if (s.indexOf("SM8750") >= 0 || s.indexOf("SM8850") >= 0) return "q8";
        return "865";
    };
    const cnChipApply = async (c, auto) => {
        setCnChipSel(c.key);
        setCnBusy("chip");
        setCnChipMsg("");
        try {
            await cnChipPref(c.key, game && game.appid ? String(game.appid) : null,
                             game && game.appid ? c.res : null);
            if (!game || !game.appid) {
                setCnChipMsg("已记住 " + c.name + "（" + c.sub + "）；打开游戏页面会自动套用");
                return;
            }
            await setOverride(c.res);
            const nxv = (gs && gs.npu_extra) || {};
            await toggleNpuFg(!!nxv.fg, nxv.fg_mult ?? 2, c.cap);
            setCnChipMsg((auto ? "已自动套用 " : "已套用 ") + c.name + "：" + c.sub + "（输出分辨率下次启动生效）");
        } catch (e) {
            setCnChipMsg(String(e));
        } finally {
            setCnBusy("");
        }
    };
    const renderCnChip = () => {
        const sel = cnChipSel || cnChipAuto(gs && gs.device && gs.device.soc);
        const tpl = CN_CHIPS.find((x) => x.key === sel) || CN_CHIPS[1];
        return (SP_JSX.jsx(DFL.PanelSectionRow, {
            children: SP_JSX.jsxs("div", { style: { ...CARD, padding: "7px 9px", marginBottom: 6 }, children: [
                SP_JSX.jsx(VelaBtn, {
                    variant: "action", busy: cnBusy === "chip",
                    onClick: () => void cnChipApply(tpl, false),
                    children: SP_JSX.jsxs("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", width: "100%" }, children: [
                        SP_JSX.jsx("span", { style: { fontSize: 12, fontWeight: 700, color: "#fff" }, children: "套用本机预设" }),
                        SP_JSX.jsx("span", { style: { fontSize: 10, color: "#94a3b8" }, children: tpl.name + " · " + tpl.sub })
                    ] })
                }),
                SP_JSX.jsx("div", { style: { fontSize: 9.5, color: "#64748b", marginTop: 5, lineHeight: 1.5 }, children: "已识别本机处理器（" + tpl.name + "）：打开新游戏自动套用该模板（只动没调过的设置）；点按钮可手动再套一次。" }),
                cnChipMsg ? (SP_JSX.jsx("div", { style: { fontSize: 10, color: "#7dd3fc", marginTop: 5 }, children: cnChipMsg })) : null
            ] })
        }));
    };
    const renderCnExclude = () => ('''

patch_cnupdate(JS)

patch(JS, [("返回值解包（修 NaN/开关不保存）", OLD_CALLS, NEW_CALLS),
           ("禁用按钮 CSS", OLD_CSS_TAIL, NEW_CSS_TAIL),
           ("禁用按钮 class", OLD_CLS, NEW_CLS),
           ("齐全说明", OLD_NOTE, NEW_NOTE),
           ("去掉上游更新区块", OLD_UPSTREAM, NEW_UPSTREAM),
           ("排除开关原位移除", '}) }), renderCnExclude(), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx(DFL.Focusable,',
            '}) }), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx(DFL.Focusable,')])

# 处理器预设（前端）——放在解包补丁之后：CHIP_CALLABLE 的锚点是 _cnUnwrap 版调用行。
# v3（2026-12-02 定稿）：v1 的四方块保留（点方块=选模板），「套用模板」收成一个按钮；
# 识别本机处理器自动预选 + 新游戏「原封未动」自动套用（保持 v2 行为）。
CHIP_HOOKS_V3 = CHIP_HOOKS_V2.replace(
    '    const [cnChipSel, setCnChipSel]',
    '    const [cnChipOpen, setCnChipOpen] = SP_REACT.useState(false);\n    const [cnChipSel, setCnChipSel]', 1)

CHIP_UI_V3 = '''    // ---- 处理器预设（v3）：四方块选模板 + 一个「套用模板」按钮 ----
    const CN_CHIPS = [
        { key: "865", name: "865", sub: "30 帧 · 720p", res: "1280x720", cap: 30 },
        { key: "8gen2", name: "8 Gen 2", sub: "60 帧 · 720p", res: "1280x720", cap: 60 },
        { key: "8gen3", name: "8 Gen 3", sub: "60 帧 · 1080p", res: "Default", cap: 60 },
        { key: "q8", name: "Q8", sub: "60 帧 · 1080p", res: "Default", cap: 60 }
    ];
    const cnChipAuto = (soc) => {
        const s = String(soc || "").toUpperCase();
        if (s.indexOf("SM8550") >= 0 || s.indexOf("QCS8550") >= 0) return "8gen2";
        if (s.indexOf("SM8650") >= 0) return "8gen3";
        if (s.indexOf("SM8750") >= 0 || s.indexOf("SM8850") >= 0) return "q8";
        return "865";
    };
    const cnChipApply = async (c, auto) => {
        setCnChipSel(c.key);
        setCnBusy("chip");
        setCnChipMsg("");
        try {
            await cnChipPref(c.key, game && game.appid ? String(game.appid) : null,
                             game && game.appid ? c.res : null);
            if (!game || !game.appid) {
                setCnChipMsg("已记住 " + c.name + "（" + c.sub + "）；打开游戏页面会自动套用");
                return;
            }
            await setOverride(c.res);
            const nxv = (gs && gs.npu_extra) || {};
            await toggleNpuFg(!!nxv.fg, nxv.fg_mult ?? 2, c.cap);
            setCnChipMsg((auto ? "已自动套用 " : "已套用 ") + c.name + "：" + c.sub + "（输出分辨率下次启动生效）");
        } catch (e) {
            setCnChipMsg(String(e));
        } finally {
            setCnBusy("");
        }
    };
    const renderCnChip = () => {
        const autoKey = cnChipAuto(gs && gs.device && gs.device.soc);
        const sel = cnChipSel || autoKey;
        const tpl = CN_CHIPS.find((x) => x.key === sel) || CN_CHIPS[1];
        const autoName = (CN_CHIPS.find((x) => x.key === autoKey) || {}).name || "";
        return (SP_JSX.jsx(DFL.PanelSectionRow, {
            children: SP_JSX.jsxs("div", { style: { ...CARD, padding: "7px 9px", marginBottom: 6 }, children: [
                SP_JSX.jsx(VelaBtn, {
                    variant: "action", onClick: () => setCnChipOpen(!cnChipOpen),
                    children: SP_JSX.jsxs("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", width: "100%" }, children: [
                        SP_JSX.jsx("span", { style: { fontSize: 12, fontWeight: 700, color: "#fff" }, children: "处理器预设" }),
                        SP_JSX.jsx("span", { style: { fontSize: 10, color: "#94a3b8" }, children: (cnChipOpen ? "▾ 收起" : "▸ 点开选择") + " · " + tpl.name })
                    ] })
                }),
                cnChipOpen ? (SP_JSX.jsxs("div", { style: { display: "flex", gap: 5, marginTop: 7 }, children: CN_CHIPS.map((c) => (SP_JSX.jsx(VelaBtn, {
                    variant: "tile", active: sel === c.key,
                    onClick: () => {
                        setCnChipSel(c.key);
                        setCnChipMsg("已选择 " + c.name + "（" + c.sub + "）；点「套用模板」应用到本游戏");
                        try { void cnChipPref(c.key); } catch (e) { /* 忽略 */ }
                    },
                    style: { flex: "1 1 0", minWidth: 0, padding: "7px 1px", textAlign: "center" },
                    children: SP_JSX.jsxs("div", { style: { lineHeight: 1.35 }, children: [
                        SP_JSX.jsx("div", { style: { fontSize: 11, fontWeight: 700, color: sel === c.key ? "#fff" : "#cbd5e1" }, children: c.name }),
                        SP_JSX.jsx("div", { style: { fontSize: 9, color: "#94a3b8" }, children: c.sub })
                    ] })
                }, c.key))) })) : null,
                cnChipOpen ? (SP_JSX.jsx("div", { style: { marginTop: 7 }, children: SP_JSX.jsx(VelaBtn, {
                    variant: "action", busy: cnBusy === "chip",
                    onClick: () => void cnChipApply(tpl, false),
                    children: SP_JSX.jsxs("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", width: "100%" }, children: [
                        SP_JSX.jsx("span", { style: { fontSize: 12, fontWeight: 700, color: "#fff" }, children: "套用模板" }),
                        SP_JSX.jsx("span", { style: { fontSize: 10, color: "#94a3b8" }, children: tpl.name + " · " + tpl.sub })
                    ] })
                }) })) : null,
                cnChipOpen ? (SP_JSX.jsx("div", { style: { fontSize: 9.5, color: "#64748b", marginTop: 5, lineHeight: 1.5 }, children: "已识别本机处理器（" + autoName + "）。方块=选模板；点「套用模板」应用到当前游戏；新游戏自动套用（只动没调过的设置）。" })) : null,
                cnChipMsg ? (SP_JSX.jsx("div", { style: { fontSize: 10, color: "#7dd3fc", marginTop: 5 }, children: cnChipMsg })) : null
            ] })
        }));
    };
    const renderCnExclude = () => ('''

# 「排除开关置顶 + 预设挂载」是同一段文本的两处插入，合并成一对多锚点收敛
# （分开打会互相破坏"已应用"检测）：老补丁只置顶版 / cn2 原版 都能到定稿。
OLD_MOUNT_EXCL = 'SP_JSX.jsxs(DFL.PanelSection, { children: [renderCnExclude(), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx("div", { style: { ...CARD,'
OLD_MOUNT_PRISTINE = 'SP_JSX.jsxs(DFL.PanelSection, { children: [SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx("div", { style: { ...CARD,'
NEW_MOUNT_FULL = 'SP_JSX.jsxs(DFL.PanelSection, { children: [renderCnExclude(), renderCnChip(), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx("div", { style: { ...CARD,'
patch(JS, [("处理器预设 callable", "const cnUpdApply = _cnUnwrap(\"cn_update_apply\");", CHIP_CALLABLE),
           ("处理器预设状态+加载", [CHIP_HOOKS_V2, CHIP_HOOKS_NEW, CHIP_HOOKS_OLD], CHIP_HOOKS_V3),
           ("处理器预设区块", [CHIP_UI_V2, CHIP_UI, "    const renderCnExclude = () => ("], CHIP_UI_V3),
           ("排除开关置顶+预设挂载", [OLD_MOUNT_EXCL, OLD_MOUNT_PRISTINE], NEW_MOUNT_FULL)])
print("完成")
