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
    4) 底部更新区 = 「自动检查更新」开关 + 简介（不放手动更新按钮；指向 wann1216/vela-cn）
    5) 「从 Vela 排除此游戏」开关移到面板最上面
    6) 返回值解包：后端 _run 统一包 {ok,data}，而中文版的 cn* 调用用裸 callable 直读
       r.auto/r.list/r.installed —— 全读在信封层（永远 undefined），表现为
       「自动更新开关存不上/一直显示关」「按钮文字更新剩下的 NaN 项」「排除开关不亮」。
       用 _cnUnwrap 解出 data 再交给界面。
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
OLD_LOOP = "    'for u in ' + \" \".join(CN_NPU_URLS) + '; do curl -fsSL \"$u\" -o /tmp/vela-npu.sh && break; done; '"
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
patch(MAIN, [("镜像列表", OLD_URLS, NEW_URLS), ("NPU 包下载提速", [OLD_LOOP, NEW_LOOP_V1], NEW_LOOP_V2)])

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
                SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#64748b" }, children: "汉化与增补：wann1216/vela-cn · 上游：zrprod9-cmyk/vela（GPL-3.0）" })
            ] })'''

TOGGLE = '''            SP_JSX.jsx(VelaToggleRow, {
                label: "自动检查更新",
                description: "每天最多查一次 · 指向 wann1216/vela-cn（你的 GitHub）",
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
            SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#64748b" }, children: "汉化与增补：wann1216/vela-cn · 上游：zrprod9-cmyk/vela（GPL-3.0）" })
        ] })
    }));'''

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
    for name, old in (("按钮版", CNUP_BUTTON), ("原版", CNUP_PRISTINE)):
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

patch_cnupdate(JS)

patch(JS, [("返回值解包（修 NaN/开关不保存）", OLD_CALLS, NEW_CALLS),
           ("禁用按钮 CSS", OLD_CSS_TAIL, NEW_CSS_TAIL),
           ("禁用按钮 class", OLD_CLS, NEW_CLS),
           ("齐全说明", OLD_NOTE, NEW_NOTE),
           ("去掉上游更新区块", OLD_UPSTREAM, NEW_UPSTREAM),
           ("排除开关原位移除", '}) }), renderCnExclude(), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx(DFL.Focusable,',
            '}) }), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx(DFL.Focusable,'),
           ("排除开关移到最上面", 'SP_JSX.jsxs(DFL.PanelSection, { children: [SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx("div", { style: { ...CARD,',
            'SP_JSX.jsxs(DFL.PanelSection, { children: [renderCnExclude(), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx("div", { style: { ...CARD,')])
print("完成")
