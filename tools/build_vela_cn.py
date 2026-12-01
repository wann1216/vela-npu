import io, json, re

SRC = "vela-new/upscale/dist/index.js"
s = io.open(SRC, encoding="utf-8").read()
zh = json.load(io.open("vela-zh.json", encoding="utf-8"))

# ---------- 1) 词条整体替换为中文 ----------
i = s.index("var en = {")
j = s.index("\n};", i) + 3
lines = ['var en = {']
items = list(zh.items())
for n, (k, v) in enumerate(items):
    comma = "," if n < len(items) - 1 else ""
    v = v.replace('"', '\\"')
    lines.append('\t"%s": "%s"%s' % (k, v, comma))
lines.append('};')
s = s[:i] + "\n".join(lines) + s[j:]

# ---------- 2) 词典之外硬编码的英文 ----------
lits = {
    '"No game open"': '"未打开游戏"',
    '"Loading"': '"加载中"',
    '"● Ready"': '"● 就绪"',
    '"● Service failed"': '"● 服务出错"',
    '"● Not installed"': '"● 未安装"',
    '"● Unavailable"': '"● 不可用"',
    '"Set Steam FPS limit to 120/Off and cap here."': '"把 Steam 帧率上限设为 120 或关闭，再在这里设置上限。"',
    'label: "Upscale"': 'label: "超分"',
    'label: "FrameGen"': 'label: "插帧"',
    'label: "System"': 'label: "系统"',
    '"Restart game"': '"重启游戏"',
}
for a, b in lits.items():
    s = s.replace(a, b)

# ---------- 3) 新接口 ----------
anchor = "const TABS = ["
callables = '''const cnExcludedList = callable("excluded_list");
const cnExcludedSet = callable("excluded_set");
const cnNpuInstall = callable("npu_install");
const cnNpuState = callable("npu_state");
'''
if "cnExcludedList" not in s:
    assert anchor in s
    s = s.replace(anchor, callables + anchor, 1)

# ---------- 4) 追加区块（排除游戏 + 系统文件包） ----------
extras = '''    const [cnEx, setCnEx] = SP_REACT.useState(null);
    const [cnBusy, setCnBusy] = SP_REACT.useState("");
    const [cnMsg, setCnMsg] = SP_REACT.useState("");
    SP_REACT.useEffect(() => {
        let alive = true;
        (async () => {
            try {
                const r = await cnExcludedList();
                if (alive && r && r.ok) setCnEx(r.list || []);
            } catch (e) { /* 忽略 */ }
        })();
        return () => { alive = false; };
    }, [game?.appid]);
    const cnIsExcluded = !!(cnEx && game?.appid && cnEx.includes(String(game.appid)));
    const renderCnExtras = () => (SP_JSX.jsx(DFL.PanelSectionRow, {
        children: SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 6 }, children: [
            SP_JSX.jsxs("div", { style: { fontSize: 11, color: "#94a3b8", textTransform: "uppercase", letterSpacing: 0.6 }, children: ["其他"] }),
            SP_JSX.jsx(VelaBtn, {
                variant: "tile", active: cnIsExcluded, busy: cnBusy === "ex",
                onClick: async () => {
                    if (!game?.appid) { setCnMsg("先打开一个游戏的页面"); return; }
                    setCnBusy("ex");
                    try {
                        const r = await cnExcludedSet(String(game.appid), !cnIsExcluded);
                        if (r && r.ok) { setCnEx(r.list || []); setCnMsg(r.note || ""); }
                        else setCnMsg("操作失败： " + (r && r.error || "未知错误"));
                    } catch (e) { setCnMsg("操作失败：" + String(e)); }
                    finally { setCnBusy(""); }
                },
                children: [SP_JSX.jsx("div", { style: { fontSize: 12.5, fontWeight: 700 }, children: cnIsExcluded ? "已排除此游戏" : "排除此游戏" }),
                           SP_JSX.jsx("div", { style: { fontSize: 10.5, color: "#94a3b8" }, children: cnIsExcluded ? "点一下恢复对它启用 Vela" : "点一下让 Vela 不再管这个游戏" })]
            }),
            SP_JSX.jsx(VelaBtn, {
                variant: "tile", busy: cnBusy === "npu",
                onClick: async () => {
                    setCnBusy("npu"); setCnMsg("正在安装系统文件包…");
                    try {
                        const r = await cnNpuInstall();
                        setCnMsg(r && r.ok ? (r.note || "安装已开始") : ("失败： " + (r && r.error || "未知错误")));
                    } catch (e) { setCnMsg("失败：" + String(e)); }
                    finally { setCnBusy(""); }
                },
                children: [SP_JSX.jsx("div", { style: { fontSize: 12.5, fontWeight: 700 }, children: "安装系统文件包" }),
                           SP_JSX.jsx("div", { style: { fontSize: 10.5, color: "#94a3b8" }, children: "FSR 4 在 NPU 上运行所需的系统扩展（约 145MB）" })]
            }),
            cnMsg ? SP_JSX.jsx("div", { style: { fontSize: 10.5, color: "#cbd5e1" }, children: cnMsg }) : null
        ] })
    }));
'''
anchor2 = "    return (SP_JSX.jsxs(DFL.Focusable, { onButtonDown: onButtonDown,"
if "renderCnExtras =" not in s:
    assert anchor2 in s
    s = s.replace(anchor2, extras + anchor2, 1)

tail = 'renderSystemTab() })] })] }));'
new_tail = 'renderSystemTab() }), renderCnExtras()] })] }));'
if "renderCnExtras()]" not in s:
    assert tail in s, "尾部锚点未命中"
    s = s.replace(tail, new_tail, 1)

io.open(SRC, "w", encoding="utf-8", newline="\n").write(s)
print("已生成中文版 index.js：词条 %d，含排除游戏与系统文件包" % len(zh))
