#!/usr/bin/env python3
"""在 Vela 0.15.7-cn2 上恢复我们此前的定制优化（幂等）。

用法：python3 vela_restore_patch.py <plugin_dir>
  <plugin_dir> 默认为 /var/home/armada/homebrew/plugins/Vela
改动：
  后端 main.py  —— 系统文件安装镜像去失效源 + 3 轮重试 + 脚本完整性校验
  前端 dist/index.js —— 禁用按钮在 gamepad 焦点下保持灰色；补齐状态说明
"""
import os
import sys

PLUGIN = sys.argv[1] if len(sys.argv) > 1 else "/var/home/armada/homebrew/plugins/Vela"
MAIN = os.path.join(PLUGIN, "main.py")
JS = os.path.join(PLUGIN, "dist", "index.js")


def patch(path, pairs):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    orig = s
    for tag, old, new in pairs:
        if new and new in s:
            print(f"  [skip] {tag}: 已应用")
            continue
        if old not in s:
            if not new:
                print(f"  [skip] {tag}: 已应用")
                continue
            raise SystemExit(f"  [FAIL] {tag}: 找不到锚点，请检查插件版本")
        s = s.replace(old, new, 1)
        print(f"  [ok]   {tag}")
    if s != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(s)


print("后端:", MAIN)
old_urls = '''CN_NPU_URLS = ["https://ghfast.top/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://gh-proxy.com/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh"]'''
new_urls = '''# 实测：gh-proxy.com 0/3（失效，别用）；ghfast.top / ghproxy.net 约 2/3；直连 3/5。
# 下载放在 shell 里做 3 轮 × 3 源轮转，每源再重试 2 次，并校验脚本体积与关键标记。
CN_NPU_URLS = ["https://ghfast.top/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://ghproxy.net/https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh",
               "https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh"]'''
old_loop = "    'for u in ' + \" \".join(CN_NPU_URLS) + '; do curl -fsSL \"$u\" -o /tmp/vela-npu.sh && break; done; '"
new_loop = ("    ': > /tmp/vela-npu.sh; '\n"
            "    'for r in 1 2 3; do for u in ' + \" \".join(CN_NPU_URLS) + '; do '\n"
            "    'curl -fsSL --connect-timeout 15 --max-time 180 --retry 2 --retry-delay 1 \"$u\" -o /tmp/vela-npu.sh && '\n"
            "    '[ $(stat -c%s /tmp/vela-npu.sh 2>/dev/null || echo 0) -gt 8000 ] && '\n"
            "    'grep -q \"no dsp partition\" /tmp/vela-npu.sh && break 2; done; done; '\n"
            "    '[ -s /tmp/vela-npu.sh ] || { echo \"三个镜像都拿不到安装脚本\"; exit 1; }; '")
patch(MAIN, [("镜像列表", old_urls, new_urls), ("下载重试", old_loop, new_loop)])

print("前端:", JS)
old_css_tail = "`;\nfunction VelaBtn("
new_css_tail = """.vela-btn.vela-disabled, .vela-btn.vela-disabled.gpfocus, .vela-btn.vela-disabled:focus, .vela-btn.vela-disabled.vela-focused {
  background: rgba(255, 255, 255, 0.06) !important;
  color: #64748b !important;
  opacity: 0.45 !important;
  border-color: rgba(255, 255, 255, 0.11) !important;
  box-shadow: none !important;
  transform: none !important;
}
`;
function VelaBtn("""
old_cls = '''        active ? "vela-active" : "",
        focused ? "vela-focused" : "",'''
new_cls = '''        active ? "vela-active" : "",
        focused ? "vela-focused" : "",
        disabled ? "vela-disabled" : "",'''
old_note = 'children: done ? "无需操作" : "从 GitHub 获取（经国内镜像，约 145MB）"'
new_note = 'children: done ? "无需操作（按钮变灰属正常）" : "从 GitHub 获取（经国内镜像，约 145MB）"'
old_upstream = "SP_JSX.jsx(UpdateSection, { up: up }), "
new_upstream = ""
old_cnupdate = '''    const renderCnUpdate = () => (SP_JSX.jsx(DFL.PanelSectionRow, {
        children: SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 3, marginTop: 12, opacity: 0.75 }, children: [
            SP_JSX.jsx("div", { style: { fontSize: 11, fontWeight: 700, color: "#cbd5e1" }, children: "Vela 中文版 v" + VERSION }),
            SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#94a3b8" }, children: "骁龙掌机按游戏超分：用 FSR 4（NPU）/ FSR 3 / SGSR 2 替代游戏自带的 DLSS / FSR，画面与帧数自己选。" }),
            SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#64748b" }, children: "汉化与增补：wann1216/vela-cn · 上游：zrprod9-cmyk/vela（GPL-3.0）" })
        ] })
    }));'''
new_cnupdate = '''    const renderCnUpdate = () => (SP_JSX.jsx(DFL.PanelSectionRow, {
        children: SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 6, marginTop: 12 }, children: [
            SP_JSX.jsx(VelaToggleRow, {
                label: "自动检查更新",
                description: "每天最多查一次 · 指向 wann1216/vela-cn（你的 GitHub）",
                checked: cnUpdAutoOn,
                onChange: async (v) => {
                    setCnUpdAutoOn(!!v);
                    try { await cnUpdAuto(!!v); } catch (e) { /* 忽略 */ }
                }
            }),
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
        ] })
    }));'''
patch(JS, [("禁用按钮 CSS", old_css_tail, new_css_tail),
           ("禁用按钮 class", old_cls, new_cls),
           ("齐全说明", old_note, new_note),
           ("去掉上游更新区块", old_upstream, new_upstream),
           ("底部更新开关+按钮", old_cnupdate, new_cnupdate)])
print("完成")
