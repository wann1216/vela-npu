const manifest = {"name":"Vela"};
const API_VERSION = 2;
const internalAPIConnection = window.__DECKY_SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED_deckyLoaderAPIInit;
if (!internalAPIConnection) {
    throw new Error('[@decky/api]: Failed to connect to the loader as as the loader API was not initialized. This is likely a bug in Decky Loader.');
}
let api$1;
try {
    api$1 = internalAPIConnection.connect(API_VERSION, manifest.name);
}
catch {
    api$1 = internalAPIConnection.connect(1, manifest.name);
    console.warn(`[@decky/api] Requested API version ${API_VERSION} but the running loader only supports version 1. Some features may not work.`);
}
if (api$1._version != API_VERSION) {
    console.warn(`[@decky/api] Requested API version ${API_VERSION} but the running loader only supports version ${api$1._version}. Some features may not work.`);
}
const callable = api$1.callable;
const addEventListener = api$1.addEventListener;
const removeEventListener = api$1.removeEventListener;
const toaster = api$1.toaster;
const useQuickAccessVisible = api$1.useQuickAccessVisible;
const definePlugin = (fn) => {
    return (...args) => {
        return fn(...args);
    };
};

var DefaultContext = {
  color: undefined,
  size: undefined,
  className: undefined,
  style: undefined,
  attr: undefined
};
var IconContext = SP_REACT.createContext && /*#__PURE__*/SP_REACT.createContext(DefaultContext);

var _excluded = ["attr", "size", "title"];
function _objectWithoutProperties(e, t) { if (null == e) return {}; var o, r, i = _objectWithoutPropertiesLoose(e, t); if (Object.getOwnPropertySymbols) { var n = Object.getOwnPropertySymbols(e); for (r = 0; r < n.length; r++) o = n[r], -1 === t.indexOf(o) && {}.propertyIsEnumerable.call(e, o) && (i[o] = e[o]); } return i; }
function _objectWithoutPropertiesLoose(r, e) { if (null == r) return {}; var t = {}; for (var n in r) if ({}.hasOwnProperty.call(r, n)) { if (-1 !== e.indexOf(n)) continue; t[n] = r[n]; } return t; }
function _extends() { return _extends = Object.assign ? Object.assign.bind() : function (n) { for (var e = 1; e < arguments.length; e++) { var t = arguments[e]; for (var r in t) ({}).hasOwnProperty.call(t, r) && (n[r] = t[r]); } return n; }, _extends.apply(null, arguments); }
function ownKeys(e, r) { var t = Object.keys(e); if (Object.getOwnPropertySymbols) { var o = Object.getOwnPropertySymbols(e); r && (o = o.filter(function (r) { return Object.getOwnPropertyDescriptor(e, r).enumerable; })), t.push.apply(t, o); } return t; }
function _objectSpread(e) { for (var r = 1; r < arguments.length; r++) { var t = null != arguments[r] ? arguments[r] : {}; r % 2 ? ownKeys(Object(t), true).forEach(function (r) { _defineProperty(e, r, t[r]); }) : Object.getOwnPropertyDescriptors ? Object.defineProperties(e, Object.getOwnPropertyDescriptors(t)) : ownKeys(Object(t)).forEach(function (r) { Object.defineProperty(e, r, Object.getOwnPropertyDescriptor(t, r)); }); } return e; }
function _defineProperty(e, r, t) { return (r = _toPropertyKey(r)) in e ? Object.defineProperty(e, r, { value: t, enumerable: true, configurable: true, writable: true }) : e[r] = t, e; }
function _toPropertyKey(t) { var i = _toPrimitive(t, "string"); return "symbol" == typeof i ? i : i + ""; }
function _toPrimitive(t, r) { if ("object" != typeof t || !t) return t; var e = t[Symbol.toPrimitive]; if (void 0 !== e) { var i = e.call(t, r); if ("object" != typeof i) return i; throw new TypeError("@@toPrimitive must return a primitive value."); } return ("string" === r ? String : Number)(t); }
function Tree2Element(tree) {
  return tree && tree.map((node, i) => /*#__PURE__*/SP_REACT.createElement(node.tag, _objectSpread({
    key: i
  }, node.attr), Tree2Element(node.child)));
}
function GenIcon(data) {
  return props => /*#__PURE__*/SP_REACT.createElement(IconBase, _extends({
    attr: _objectSpread({}, data.attr)
  }, props), Tree2Element(data.child));
}
function IconBase(props) {
  var elem = conf => {
    var attr = props.attr,
      size = props.size,
      title = props.title,
      svgProps = _objectWithoutProperties(props, _excluded);
    var computedSize = size || conf.size || "1em";
    var className;
    if (conf.className) className = conf.className;
    if (props.className) className = (className ? className + " " : "") + props.className;
    return /*#__PURE__*/SP_REACT.createElement("svg", _extends({
      stroke: "currentColor",
      fill: "currentColor",
      strokeWidth: "0"
    }, conf.attr, attr, svgProps, {
      className: className,
      style: _objectSpread(_objectSpread({
        color: props.color || conf.color
      }, conf.style), props.style),
      height: computedSize,
      width: computedSize,
      xmlns: "http://www.w3.org/2000/svg"
    }), title && /*#__PURE__*/SP_REACT.createElement("title", null, title), props.children);
  };
  return IconContext !== undefined ? /*#__PURE__*/SP_REACT.createElement(IconContext.Consumer, null, conf => elem(conf)) : elem(DefaultContext);
}

// THIS FILE IS AUTO GENERATED
function LuScanEye (props) {
  return GenIcon({"attr":{"viewBox":"0 0 24 24","fill":"none","stroke":"currentColor","strokeWidth":"2","strokeLinecap":"round","strokeLinejoin":"round"},"child":[{"tag":"path","attr":{"d":"M3 7V5a2 2 0 0 1 2-2h2"},"child":[]},{"tag":"path","attr":{"d":"M17 3h2a2 2 0 0 1 2 2v2"},"child":[]},{"tag":"path","attr":{"d":"M21 17v2a2 2 0 0 1-2 2h-2"},"child":[]},{"tag":"path","attr":{"d":"M7 21H5a2 2 0 0 1-2-2v-2"},"child":[]},{"tag":"circle","attr":{"cx":"12","cy":"12","r":"1"},"child":[]},{"tag":"path","attr":{"d":"M18.944 12.33a1 1 0 0 0 0-.66 7.5 7.5 0 0 0-13.888 0 1 1 0 0 0 0 .66 7.5 7.5 0 0 0 13.888 0"},"child":[]}]})(props);
}

// serial.ts - V06 / V07 / V16 (audit 2026-11-09): how the panel orders its own calls. Pure (no React, no Decky): tests/panel_serial_test.cjs
// runs it under Node.
//
// Before: (V06a) `run` tested `busy` from the render's closure, so two one-time fixes scheduled in one render both saw false, both read
// the same Steam launch options and both wrote them: the last write dropped the other's edit. (V07) every step of the sharpness slider
// read the options and called the backend on its own; a second step read the options from before the first step's write, and the backend
// took its NEW record out of the OLD text (the old LP_SHARP stayed as "the player's"). (V16) setInterval started a new state poll every
// 1.5 s whether or not the last one had come back.
/** One queue: each job starts after every job queued before it has ended (rejected ones included). busy(): a job runs or waits. */
function makeSerial() {
    let tail = Promise.resolve();
    let depth = 0;
    return {
        run(fn) {
            depth++;
            const p = tail.then(fn, fn);
            tail = p.then(() => { depth--; }, () => { depth--; });
            return p;
        },
        busy() { return depth > 0; },
    };
}
/** A poll chain: `load` now, then again `gapMs` after the previous one RETURNED (never two at once). Returns stop(). */
function makePoll(load, gapMs, timers = { set: (fn, ms) => setTimeout(fn, ms), clear: (t) => clearTimeout(t) }) {
    let stopped = false;
    let timer = null;
    const tick = async () => {
        try {
            await load();
        }
        catch { /* the panel shows its own error; the chain goes on */ }
        if (!stopped)
            timer = timers.set(tick, gapMs);
    };
    tick();
    return () => { stopped = true; if (timer !== null)
        timers.clear(timer); };
}

var off_title = "Off";
var not_in_build = "not in this Vela build";
var other_upscaler = "fallback upscaler";
var game_fsr2 = "the game's FSR 2";
var not_supported = "Vela does not work here";
var steam_fsr1 = "Steam's own FSR 1 is there: Quick Access → Performance → Scaling Filter. It works when the game's resolution is below 1080p";
var en = {
	"model.note.fsr4": "AMD 神经网络 · 画质最佳",
	"model.note.fsr4fast": "AMD 神经网络 · 速度翻倍",
	"model.note.anf": "Adreno 神经融合（高通）跑在 NPU 上 · 介于 SGSR 2 与 FSR 4 之间",
	"model.note.fsr3": "不使用神经网络",
	"model.note.dittosr": "不使用神经网络 · 画面锐利，速度与 SGSR 2 相当",
	"model.note.sgsr2": "负载最轻",
	"model.note.off": "不启用 Vela · 与 Steam 原生启动一致",
	"model.why.chip_no_fsr4": "FSR 4 需要骁龙 8 Gen 2 或更新的 NPU；请改用 FSR 3、DittoSR 或 SGSR 2",
	"t.loading": "加载中…",
	"t.noGame": "请在库中打开某个游戏的页面，或先启动游戏。Vela 需要为每个游戏单独开启。",
	"t.sectionModel": "模型",
	"t.sectionPicture": "画面",
	"pic.auto": "自动",
	"pic.sharp": "界面锐利",
	"pic.fps": "帧数优先",
	"pic.balanced": "均衡",
	"pic.auto.note": "由渲染层为本游戏自动选择模式",
	"pic.sharp.note": "界面与特效以 {o} 渲染：最锐利，速度稍慢",
	"pic.balanced.note": "特效按窗口尺寸、界面按 {o}：文字清晰，帧数更高",
	"pic.fps.note": "全部走 FSR 4：帧数最高，小字可能发虚",
	"pic.restart": "自动模式在游戏重新启动后生效",
	"t.pickHint": "选一个模型即可，其余交给 Vela。",
	"t.busy": "应用中…",
	"speed.fsr4": "想要更高帧数或更锐利画面——改游戏内的 DLSS / FSR 模式",
	"speed.sgsr2": "想要更高帧数或更锐利画面——改游戏内的 DLSS / FSR 模式",
	"speed.static": "想要更高帧数或更锐利画面——改游戏内的 FSR 2 模式",
	"reason.anticheat": "该游戏使用反作弊，会拦截 Vela 的文件",
	"reason.not_installed": "该游戏未安装",
	"reason.non_steam": "Vela 找不到这个非 Steam 游戏的目录：请在快捷方式属性的「目标」里指向游戏自身的 exe，「起始位置」指向其目录",
	"reason.opengl": "该游戏使用 OpenGL；需要 DirectX 11 或 12",
	"reason.vulkan_native": "该游戏使用 Vulkan；需要 DirectX 11 或 12",
	"reason.no_inputs": "该游戏没有 DLSS、FSR 或 XeSS，无可替换项",
	"reason.start_once": "Vela 尚未见过该快捷方式对应的游戏运行：请先启动游戏，运行中再打开 Vela",
	"reason.launcher": "该快捷方式启动的是启动器而非单个游戏，请改用游戏本身的快捷方式",
	"reason.x86": "这是 32 位游戏；Vela 需要 64 位游戏",
	"learned.folder": "游戏目录：{folder}",
	"learned.confirm": "Vela 在游戏运行时找到了此目录。确认是这款游戏后再选模型。",
	"learned.launcherOpen": "启动器当时已打开，Vela 的设置没能作用于本次运行。请关闭启动器，从 Steam 直接启动游戏。",
	"reason.no_exe": "这是 Linux 游戏；需要 Windows 游戏",
	"reason.godot": "这是 Godot 游戏：其 FSR 2 内建于引擎，Vela 无法替换",
	"menu.fsr": "选择 {fsr}",
	"menu.fsr_dlss": "选择 {fsr} 或 DLSS",
	"menu.dlss": "选择 DLSS",
	"menu.dlss_xess": "选择 DLSS 或 XeSS",
	"menu.xess": "选择 XeSS（若有 FSR 也可）",
	"menu.any": "选择 DLSS 或 FSR——菜单里有哪个就选哪个",
	"hint.restart_window": "重启游戏——窗口将变为 1920×1080",
	"hint.dx12_choice": "启动时请选择 DX12 选项",
	"hint.npu_missing_layer": "此版 Vela 未包含 NPU 层",
	"hint.npu_install": "要在 NPU 上使用 FSR 4，请安装「Vela NPU」（只需一次，需要 sudo 密码）：桌面模式 → Konsole → {cmd}",
	"hint.npu_update_up": "要让渲染更新快 3 倍，请安装「Vela NPU」（包 19）：桌面模式 → Konsole → {cmd}",
	"hint.npu_update_sizes": "此游戏的渲染分辨率需要更新的「Vela NPU」。请更新（包 19）：桌面模式 → Konsole → {cmd}",
	"hint.npu_qnn": "「Vela NPU」安装不完整（缺少高通 QNN 库）：请重新执行安装脚本（需要 sudo 密码）：{cmd}",
	"hint.npu_service": "NPU 服务未运行——请重启主机",
	"hint.npu_failed": "NPU 服务出错——请重启主机。若仍不行，请重新安装「Vela NPU」：{cmd}",
	"hint.npu_unknown": "NPU 服务无响应，Vela 读不到其状态——请重启主机。若仍不行，请重新安装「Vela NPU」：{cmd}",
	"hint.game_res": "游戏当前输出 {got}——请在游戏设置中改为 {res}",
	"hint.chip_v79": "骁龙 8 Elite：FSR 4 只能走 GPU（v79 无 NPU 图），FSR 4 Fast 不可用",
	"hint.chip_other": "芯片 {chip}：FSR 4 需要骁龙 8 Gen 2 或更新的 NPU；请改用 FSR 3、DittoSR 或 SGSR 2",
	"hint.chip_unknown": "未知芯片",
	"st.off": "已关闭",
	"st.onIdle": "已开启 · {m}",
	"st.onIdleSub": "在游戏启动时生效",
	"st.nextStart": "重启游戏以应用 Vela",
	"st.nextStartSub": "Vela 是在游戏已运行时才开启的。请关闭并重新启动一次游戏——之后模型可实时切换。",
	"st.filesChanged": "游戏文件已变更",
	"st.filesChangedSub": "请先选「关闭」，再重新选择模型",
	"st.notConnected": "Vela 未能连接到游戏。请重启游戏",
	"st.launchWrapped": "该游戏的启动选项与 Vela 不兼容",
	"st.works": "已生效",
	"st.onNpu": "运行于 NPU",
	"st.onGpu": "运行于 GPU",
	"st.waiting": "{m} · 等待首帧",
	"st.waitingSub": "在游戏菜单中出现属于正常。若游戏已运行——{what}",
	"st.waitingFsr2": "请在画质设置中开启 FSR 2",
	"st.waitingMenu": "请在画质设置中 {hint}",
	"st.switching": "{from} → {to}，几秒后切换完成",
	"st.failed": "{want} 未能启动——实际运行的是 {runs}",
	"st.notOffered": "模型「{key}」已不存在——实际运行 {runs}。请重新选择模型",
	"st.fsr3FailedSub": "游戏目录中没有 amd_fidelityfx_dx12.dll，或 FFX 拒绝运行",
	"st.dittosrFailedSub": "DittoSR 的 DLL 未能加载，或它拒绝了该游戏",
	"st.layer": "Vela Any 渲染层已从 Vela 中移除",
	"st.layerOff": "正在关闭渲染层…",
	"st.layerRunning": "请关闭游戏——Vela 将在其后关闭渲染层",
	"npu_reason.nolayer": "游戏内没有 Vela NPU 层——请重启游戏",
	"npu_reason.nodaemon": "Vela NPU 服务无响应",
	"npu_reason.size": "NPU 无法处理该帧尺寸",
	"npu_reason.busy": "NPU 正忙",
	"npu_reason.timeout": "NPU 未及时响应",
	"npu_reason.other": "NPU 错误（{r}）",
	"rp.button": "反馈问题",
	"rp.title": "向开发者反馈",
	"rp.reason.crash": "游戏崩溃",
	"rp.reason.fsr": "FSR 不工作",
	"rp.reason.image": "画面异常",
	"rp.reason.slow": "卡顿",
	"rp.reason.other": "其他",
	"rp.textLabel": "发生了什么（可选）",
	"rp.collect": "收集报告",
	"rp.collecting": "正在收集…",
	"rp.files": "报告包含 {n} 个文件，{kb} KB（已移除文件名、路径、Steam ID、IP）：",
	"rp.send": "发送",
	"rp.sending": "发送中…",
	"rp.cancel": "取消",
	"rp.sent": "报告已发送：{id}。联系我们时请附上此编号。",
	"rp.notConfigured": "发送功能尚未配置。报告已保存：{path}",
	"rp.rateLimited": "每小时最多 3 份——请在 {min} 分钟后重试。报告已保存。",
	"rp.failed": "未能发送（{why}）。报告已保存，可再次发送。",
	"rp.retry": "重新发送",
	"rp.askTitle": "游戏异常退出",
	"rp.ask": "要向开发者发送报告吗？",
	"rp.askYes": "好，查看报告",
	"rp.askNo": "不用",
	"rp.askNever": "不再询问",
	"rp.toast": "游戏异常退出。打开 Vela 可发送报告。",
	"rp.why.gpu_hang": "GPU 挂起",
	"rp.why.gpu_faults": "GPU 报错",
	"rp.why.fsr4_fallback": "FSR 4 未启动",
	"rp.why.sgsr2_instead": "实际跑的是 SGSR 2 而非 FSR 4",
	"rp.why.fsr3_fallback": "FSR 3 未启动",
	"rp.why.dittosr_fallback": "DittoSR 未启动",
	"rp.why.npu_fallback": "NPU 未工作",
	"rp.why.npu_fallbacks": "NPU 跳帧",
	"rp.why.npu_errors": "NPU 报错",
	"rp.why.short_run": "游戏在前几分钟就退出了",
	"rp.why.safe_off": "FSR 4 自行关闭",
	"up.available": "有新版 Vela {v}",
	"up.update": "更新",
	"up.preparing": "正在校验下载…",
	"up.confirm": "请在 Decky 的窗口中确认更新。之后 Vela 会重新加载。",
	"up.title": "更新",
	"up.auto": "检查更新",
	"up.autoDesc": "每天向 GitHub 查询一次最新版本号，只取版本号，不上传任何个人信息。",
	"up.checkNow": "立即检查",
	"up.checking": "检查中…",
	"up.latest": "已是最新版本（{v}）",
	"up.err.network": "无法连接 GitHub",
	"up.err.github": "GitHub 未响应（错误 {code}），请稍后再试",
	"up.err.bad_answer": "GitHub 返回了 Vela 无法解析的内容",
	"up.err.no_zip": "新版本尚未提供 Vela 压缩包",
	"up.err.no_checksum": "新版本没有校验文件，Vela 不会安装",
	"up.err.hash_mismatch": "下载内容与校验值不符，未安装任何文件",
	"up.err.bad_zip": "下载内容不是 Vela 插件，未安装任何文件",
	"up.err.not_newer": "没有更新的版本",
	"up.err.no_decky": "Decky 无法启动安装",
	"up.err.other": "检查更新失败：{why}",
	"hint.dx11_run": "Vela 的超分器在 DirectX 11 下未能启动。请换一个模型，或在游戏画质设置中改用 DirectX 12 后重启游戏",
	"hint.out_format": "FSR 4 无法输出该游戏的图像格式：请选择 FSR 3 或 SGSR 2",
	"st.dx11": "游戏以 DirectX 11 运行，Vela 超分器未启动。",
	"sharp.label": "锐化",
	"sharp.off": "关闭",
	"sharp.note": "FSR 4 之后应用 AMD RCAS · 默认 {d} · 实时生效",
	"st.fellBack": "{want} 在此游戏中无法启动，实际运行 {runs}。",
	"st.lastFellBack": "上次运行：{want} 无法在此游戏启动，实际运行 {runs}。",
	"fb.why.depth_format": "其深度缓冲格式 {want} 不支持。",
	"fb.why.mv_format": "其运动矢量格式 {want} 不支持。",
	"fb.why.colour_format": "其图像格式 {want} 不支持。",
	"fb.why.output_format": "其输出图像格式 {want} 无法写入。",
	"fb.why.no_depth": "它未提供深度缓冲，而 {want} 需要。",
	"fb.why.unknown": "请发送报告，我们来看看。",
	"st.neverAsked": "游戏从未按 Vela 使用的输入请求超分。",
	"st.neverAskedSub": "请在游戏设置中改用其他超分（DLSS、FSR 3 或 XeSS）。",
	"vk.dlss": "请在游戏画质设置中选择 DLSS。Vela 会把自己伪装成 NVIDIA 显卡，因此游戏会提供该选项。",
	"dx11.dx12Entry": "Steam 也可以用 DirectX 12 启动该游戏：启动时选择该选项。",
	"npu_extra.head": "插帧",
	"npu_extra.fg.label": "FSR 4 插帧",
	"npu_extra.fg.desc": "已启用",
	"npu_extra.fg.descLiveOff": "已关闭",
	"npu_extra.fg.needPkg": "需要 Vela NPU v21+",
	"npu_extra.fg.mult2": "均衡",
	"npu_extra.fg.mult3": "帧数最高",
	"npu_extra.fg.activeLive": "已启用（{mult}）",
	"npu_extra.fg.active": "已启用（{mult}）",
	"npu_extra.fg.onIdle": "就绪（{mult}）",
	"npu_extra.fg.restartOn": "重启游戏一次以启用",
	"npu_extra.fg.restartOnSub": "请关闭并重新启动一次游戏。",
	"npu_extra.fg.restartOff": "重启游戏以关闭",
	"npu_extra.fg.restartOffSub": "请关闭并重新启动游戏。",
	"npu_extra.fg.topRestart": "重启游戏",
	"npu_extra.st.ready": "就绪",
	"npu_extra.st.readySub": "请配置超分或插帧。",
	"npu_extra.st.sr": "NPU 超分",
	"npu_extra.st.fg": "插帧 {mult}",
	"npu_extra.st.running": "已启用",
	"npu_extra.st.idle": "就绪",
	"npu_extra.sr.head": "超分",
	"npu_extra.sr.note": "请把游戏分辨率设为 1280×720 或 960×540。",
	"npu_extra.sr.off": "关闭",
	"npu_extra.sr.quality": "画质",
	"npu_extra.sr.qualityNote": "720p · 最佳",
	"npu_extra.sr.ultra": "均衡",
	"npu_extra.sr.ultraNote": "540p · 锐利",
	"npu_extra.sr.perf": "性能",
	"npu_extra.sr.perfNote": "540p · 快速",
	"npu_extra.sr.needPkg": "需要 Vela NPU v21+",
	"npu_extra.sr.active": "已启用",
	"npu_extra.sr.onIdle": "就绪",
	"npu_extra.sr.restartOn": "重启游戏以应用",
	"npu_extra.sr.restartOnSub": "请关闭并重新启动游戏。",
	"npu_extra.sr.restartOff": "重启游戏以关闭",
	"npu_extra.sr.restartOffSub": "请关闭并重新启动游戏。",
	"npu_extra.sr.topRestart": "重启游戏"
};

// Vela 0.8.13: every text of the panel in one place. The backend sends ids (presets.py, gamecheck.py); the words are here.
// 0.8.16: the texts live in
// src/i18n/en.json, English only; the panel no longer follows Steam's language. tests/test_strings.py checks the keys,
// the {placeholders} and that no Cyrillic reaches the panel (en.json, strings.ts, index.tsx, dist/index.js).
// 0.8.15: one screen — the game, what runs now, four model buttons. "The plugin itself just lets
// you change the model in the game in real time"; speed = the game's own DLSS / FSR preset; no second upscale.
const NAME = "Vela";
// = package.json "version" (build_zip.py refuses a zip where they differ)
const VERSION = "0.15.7-cn2";
// the public installer of the Vela NPU system part (REL/repo/npu, release asset of the same tag); zrprod9-cmyk = the GitHub
// account, set by tools/set_release_repo.py before the public build
const NPU_INSTALL_CMD = "curl -fsSL https://github.com/zrprod9-cmyk/vela/releases/latest/download/install-vela-npu.sh | sudo sh";
// one text: {name} placeholders filled from p
function t(key, p = {}) {
    const s = en[key] ?? key;
    return s.replace(/\{(\w+)\}/g, (m, k) => (k in p ? String(p[k]) : m));
}
const has = (key) => key in en;
// a dynamic key (backend id) or the fallback text
const tOr = (key, fallback, p) => has(key) ? t(key, p) : fallback;
const MODEL_IDS = ["fsr4", "fsr4fast", "anf", "fsr3", "dittosr", "sgsr2"]; // NOFSR (2026-11-11): «FSR 4 · any game» out
const MODEL_NAME = {
    fsr4: "FSR 4", fsr4fast: "FSR 4 Fast", anf: "ANF", fsr3: "FSR 3", dittosr: "DittoSR", sgsr2: "SGSR 2",
};
const MODEL_TAG = {
    off: "Native",
    fsr4: "NPU · Best",
    fsr4fast: "NPU · Fast",
    anf: "NPU · Light",
    fsr3: "GPU",
    dittosr: "GPU",
    sgsr2: "GPU · Light",
};
// ---- the game check (gamecheck.verdict): why a game cannot be upscaled
const reasonText = (r) => r ? tOr(`reason.${r}`, r) : "";
// which item to pick in the game's graphics menu (= py_modules/sgsr3.py menu_hint, the same English words as the fallback)
function menuHint(inputs, fallback) {
    if (!inputs)
        return fallback;
    const fsr = inputs.filter((i) => i.startsWith("FSR"));
    if (fsr.length)
        return t(inputs.includes("DLSS") ? "menu.fsr_dlss" : "menu.fsr", { fsr: fsr[0] });
    if (inputs.includes("DLSS"))
        return t(inputs.includes("XeSS") ? "menu.dlss_xess" : "menu.dlss");
    if (inputs.includes("XeSS"))
        return t("menu.xess");
    return t("menu.any");
}
// ---- the one thing to do (presets.hint ids; main.py chip_no_npu)
function hintText(h) {
    const px = (s) => (s ?? "").replace("x", "×");
    if (h.code === "chip_no_npu") {
        // 0.8.16: the id is the backend's sentence (an older panel prints it as it is); the words come from here
        return h.soc === "SM8750" ? t("hint.chip_v79") : t("hint.chip_other", { chip: h.chip || t("hint.chip_unknown") });
    }
    if (h.id === "game_res")
        return t("hint.game_res", { got: px(h.got), res: px(h.res) });
    return tOr(`hint.${h.id}`, h.id, { cmd: NPU_INSTALL_CMD });
}
// why FSR 4's network is on the GPU (the fork's "Vela NPU: fallback <reason>")
const npuReason = (r) => tOr(`npu_reason.${r ?? ""}`, t("npu_reason.other", { r: r ?? "?" }));
// ---- 0.8.16: «Report a problem» (py_modules/report.py)
const REPORT_REASONS = ["crash", "fsr", "image", "slow", "other"];
const reportWhy = (w) => tOr(`rp.why.${w}`, w);
// ---- updates (py_modules/updater.py UpdateError codes; "network:<why>", "github:<code>")
function updateError(e) {
    const m = String(e ?? "");
    if (!m)
        return "";
    const [code, rest] = [m.split(":")[0], m.slice(m.indexOf(":") + 1)];
    if (code === "network")
        return t("up.err.network");
    if (code === "github")
        return t("up.err.github", { code: rest });
    return tOr(`up.err.${code}`, t("up.err.other", { why: m }));
}

// PANELWHY (0.8.23): the status card of the panel, out of index.tsx so it runs under Node in tests
// (tests/test_panelwhy.py compiles this file and strings.ts and checks the card for each state).
// The card tells the last run's truth: what really ran, and in plain words why the picked model did not.
const GREEN = "#50c060", YELLOW = "#e0b040", RED = "#e05050", GREY = "#888", WAIT = "#8fb8e8";
// PANELWHY: a run this long that never sent a frame through the game's upscaler is not "in the menu" any more
const WAIT_LONG_S = 300;
const px = (s) => (s ?? "?").replace(/x/, "×");
// what the log says runs: fsr2 = the game's own FSR 2 (RE4 interceptor), anything else unknown = an older DLL's fallback
const runName = (m) => !m ? t("other_upscaler") : m === "fsr2" ? t("game_fsr2") : MODEL_NAME[m] ?? t("other_upscaler");
const FSR4 = ["fsr4", "fsr4fast"];
// PANELWHY: the reason FSR 4 did not start, one plain line (an unknown or missing id: "send a report")
const fellBackWhy = (why, want) => tOr(`fb.why.${why ?? "unknown"}`, t("fb.why.unknown"), { want });
function statusOf(gs) {
    const s3 = gs.sgsr3, c = gs.check;
    if (gs.layer_on)
        return { dot: YELLOW, text: t("st.layer"), sub: gs.running ? t("st.layerRunning") : t("st.layerOff") };
    if (c.kind === "none") {
        const nx = gs.npu_extra;
        const blocked = ["anticheat", "not_installed"].includes(c.reason ?? "");
        if (nx && !blocked) {
            const srOn = nx.sr !== "off";
            const fgOn = !!nx.fg;
            const mult = (nx.fg_mult ?? 2) >= 3 ? "3×" : "2×";
            if (srOn || fgOn) {
                const parts = [];
                if (srOn)
                    parts.push(t("npu_extra.st.sr"));
                if (fgOn)
                    parts.push(t("npu_extra.st.fg", { mult }));
                return { dot: GREEN, text: parts.join(" + "), sub: gs.running ? t("npu_extra.st.running") : t("npu_extra.st.idle") };
            }
            if (nx.sr_ready || nx.fg_ready) {
                return { dot: GREY, text: t("npu_extra.st.ready"), sub: t("npu_extra.st.readySub") };
            }
        }
        return { dot: GREY, text: t("not_supported"), sub: reasonText(c.pending ?? c.reason) };
    }
    if (!s3.installed)
        return { dot: GREY, text: t("st.off") }; // NOFG (2026-11-15): no frame-generation / any-game status any more
    if (s3.intact === false)
        return { dot: RED, text: t("st.filesChanged"), sub: t("st.filesChangedSub") };
    // V03c: set up, but Vela is not in this game's launch (options that wrap %command% in a shell command, or the launcher left the
    // kit out of the running game). Never "On" / "Works". The wording is the owner's (2026-11-10, NIGHT/QUESTIONS.md answer 3):
    // the two proposals as written, in English here (the panel is English only)
    if (gs.not_in_launch)
        return { dot: YELLOW, text: t(gs.not_in_launch === "wrapped" ? "st.launchWrapped" : "st.notConnected") };
    const want = s3.live?.model ?? gs.model;
    const wantName = MODEL_NAME[want] ?? want;
    const L = s3.log;
    const isStatic = !!s3.static_fsr2;
    const runs = L ? (isStatic && !L.sgsr3 ? t("game_fsr2") : runName(L.mode)) : "";
    // the FSR 4 that fell back (FSR 4 or FSR 4 Fast): the log's, else the one picked
    const failedName = MODEL_NAME[L?.sgsr2_instead ?? ""] ?? wantName;
    if (!gs.running) {
        // PANELWHY: after the run, the card keeps the last run's truth while an FSR 4 is still the pick (the next run tries again)
        if (L?.fsr4_fallback && FSR4.includes(want))
            return { dot: YELLOW, text: t("st.onIdle", { m: wantName }), sub: t("st.lastFellBack", { want: failedName, runs }),
                why: fellBackWhy(L.fsr4_why, failedName) };
        return { dot: GREEN, text: t("st.onIdle", { m: wantName }), sub: t("st.onIdleSub") };
    }
    if (!L)
        return { dot: YELLOW, text: t("st.nextStart"), sub: t("st.nextStartSub") };
    const sizes = L.render && L.output ? `${px(L.render)} → ${px(L.output)}` : undefined;
    // the chosen model could not run: the one short reason the log gives
    if (L.not_offered)
        return { dot: YELLOW, text: t("st.notOffered", { key: L.not_offered, runs }), sub: sizes };
    // PANELWHY: FSR 4 fell back: what runs instead, then why in plain words
    if (L.fsr4_fallback)
        return { dot: YELLOW, text: t("st.fellBack", { want: failedName, runs }), sub: fellBackWhy(L.fsr4_why, failedName), why: sizes };
    if (L.sgsr2_fallback)
        return { dot: YELLOW, text: t("st.failed", { want: wantName, runs }), sub: sizes };
    if (L.fsr3_fallback)
        return { dot: YELLOW, text: t("st.failed", { want: MODEL_NAME.fsr3, runs }), sub: sizes, why: t("st.fsr3FailedSub") };
    if (L.dittosr_fallback)
        return { dot: YELLOW, text: t("st.failed", { want: MODEL_NAME.dittosr, runs }), sub: sizes, why: t("st.dittosrFailedSub") };
    // the last run was DirectX 11 in a game that has DirectX 12: no upscaler of Vela's started (the hint says what to switch).
    // PANELWHY / DX11FSR: a DirectX 11 game (dx11_only) runs Vela's models in DX11: there it is the waiting state below
    if (!L.sgsr3 && L.api === "dx11" && !c.dx11_only)
        return { dot: YELLOW, text: t("st.dx11") };
    // no frame through the game's upscaler yet (its menu): waiting, not an error
    if (!L.sgsr3) {
        // PANELWHY: still nothing after a long run: the game uses an upscaler input Vela does not take
        if (!isStatic && (gs.run_secs ?? 0) >= WAIT_LONG_S)
            return { dot: YELLOW, text: t("st.neverAsked"), sub: t("st.neverAskedSub") };
        const what = isStatic ? t("st.waitingFsr2") : t("st.waitingMenu", { hint: menuHint(gs.scan?.inputs, s3.menu_hint) });
        return { dot: WAIT, text: t("st.waiting", { m: wantName }), sub: t("st.waitingSub", { what }) };
    }
    const model = runName(L.mode);
    if (L.mode && MODEL_NAME[L.mode] && want !== L.mode)
        return { dot: GREEN, text: t("st.switching", { from: model, to: wantName }), sub: sizes };
    const npuSvc = s3.npu?.service;
    const npuLayer = s3.npu?.layer;
    const npuDead = (npuSvc?.unit_state === "failed" && !npuSvc?.running) || npuLayer?.daemon === false ||
        (npuLayer != null && npuLayer.jobs === 0 && npuSvc?.running === false);
    if (L.mode === "anf") {
        // ANF's network runs on the NPU; until the NPU answers (the first frames) SGSR 2 draws, which the log shows as another mode
        if (npuDead)
            return { dot: YELLOW, text: `${t("st.works")} · ${model} ${t("st.onGpu")}`, sub: sizes, why: npuReason("nodaemon") };
        return s3.live?.npu ? { dot: GREEN, text: `${t("st.works")} · ${model} ${t("st.onNpu")}`, sub: sizes } : { dot: GREEN, text: `${t("st.works")} · ${model} ${t("st.onGpu")}`, sub: sizes };
    }
    if (L.mode === "fsr4" || L.mode === "fsr4fast") {
        const n = L.npu;
        if (n?.state === "on") {
            if (npuDead)
                return { dot: YELLOW, text: `${t("st.works")} · ${model} ${t("st.onGpu")}`, sub: sizes, why: npuReason("nodaemon") };
            return { dot: GREEN, text: `${t("st.works")} · ${model} ${t("st.onNpu")}`, sub: sizes };
        }
        if (n?.state === "fallback")
            return { dot: YELLOW, text: `${t("st.works")} · ${model} ${t("st.onGpu")}`, sub: sizes, why: npuReason(n.reason) };
        // the provider reports the NPU at the first frame it upscales: before it, FSR 4 is set up and waits
        if (s3.live?.npu && n?.state !== "off" && !npuDead)
            return { dot: WAIT, text: t("st.waiting", { m: model }), sub: sizes };
    }
    return { dot: GREEN, text: `${t("st.works")} · ${model} ${t("st.onGpu")}`, sub: sizes };
}

function wrap(name) {
    const fn = callable(name);
    return async (...args) => {
        const r = await fn(...args);
        if (!r.ok)
            throw new Error(r.error);
        return r.data;
    };
}
const api = {
    game: wrap("game_state"),
    applyModel: wrap("apply_model"),
    applyNpuSr: wrap("apply_npu_sr"),
    applyNpuFg: wrap("apply_npu_fg"),
    fixConflict: wrap("fix_conflict"),
    llfgOff: wrap("llfg_off"),
    launchFix: wrap("launch_fix"),
    windowFix: wrap("window_fix"),
    reportPrepare: wrap("report_prepare"),
    reportSend: wrap("report_send"),
    reportDismiss: wrap("report_dismiss"),
    updateState: wrap("update_state"),
    updateCheck: wrap("update_check"),
    updateEnable: wrap("update_enable"),
    updatePrepare: wrap("update_prepare"),
};
// one-time fixes of a game set up by an older Vela, once per game while the plugin is loaded
let llfgFixed = "";
const serial = makeSerial();
let launchSeen = null;
let launchKept = "";
let layerFixed = "";
let windowFixed = "";
let srTokensFixed = "";
// ---- Steam helpers --------------------------------------------------------------------------------------------------
const isShortcut = (appid) => Number(appid) >= 2 ** 31 || Number(appid) < 0;
function setLaunchOptions(appid, o) {
    if (isShortcut(appid))
        SteamClient.Apps.SetShortcutLaunchOptions(Number(appid), o);
    else
        SteamClient.Apps.SetAppLaunchOptions(Number(appid), o);
}
function launchOptions(appid) {
    return new Promise((resolve) => {
        let done = false;
        let reg = null;
        const finish = (v) => {
            if (done)
                return;
            done = true;
            setTimeout(() => reg?.unregister?.(), 0);
            resolve(v);
        };
        try {
            const key = isShortcut(appid) ? "strShortcutLaunchOptions" : "strLaunchOptions";
            reg = SteamClient.Apps.RegisterForAppDetails(Number(appid), (d) => {
                if (typeof d?.[key] === "string")
                    finish(d[key]);
            });
        }
        catch {
            finish(null);
        }
        setTimeout(() => finish(null), 10000);
    });
}
function runningApp() {
    const app = DFL.Router.MainRunningApp;
    return app ? { appid: String(app.appid), name: app.display_name } : null;
}
function pageApp() {
    try {
        const path = DFL.Router.WindowStore?.GamepadUIMainWindowInstance?.m_history?.location?.pathname ?? "";
        const m = path.match(/^\/library\/app\/(\d+)/);
        if (!m)
            return null;
        const ov = appStore?.GetAppOverviewByAppID?.(Number(m[1]));
        return { appid: m[1], name: ov?.display_name ?? `App ${m[1]}` };
    }
    catch {
        return null;
    }
}
const currentApp = () => runningApp() ?? pageApp();
async function steamResolution(appid) {
    try {
        const r = await SteamClient.Apps.GetResolutionOverrideForApp(Number(appid));
        return r === undefined || r === null ? null : String(r);
    }
    catch {
        return null;
    }
}
const appName = (appid, fallback) => {
    try {
        return appStore?.GetAppOverviewByAppID?.(Number(appid))?.display_name ?? fallback ?? `App ${appid}`;
    }
    catch {
        return fallback ?? `App ${appid}`;
    }
};
// 后端 _run 统一返回 {ok:true,data}；中文版这组调用原来用裸 callable 直读 r.auto/r.list，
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
const cnUpdApply = _cnUnwrap("cn_update_apply");
const cnChipPref = _cnUnwrap("cn_chip_pref");
const TABS = [
    { id: "upscale", label: "超分" },
    { id: "fg", label: "帧生成" },
    { id: "system", label: "系统" },
];
const PILL_STYLES = {
    green: { background: "rgba(16,185,129,0.16)", color: "#6ee7b7", border: "1px solid rgba(16,185,129,0.34)" },
    blue: { background: "rgba(56,189,248,0.16)", color: "#7dd3fc", border: "1px solid rgba(56,189,248,0.34)" },
    amber: { background: "rgba(245,158,11,0.16)", color: "#fcd34d", border: "1px solid rgba(245,158,11,0.36)" },
    muted: { background: "rgba(255,255,255,0.06)", color: "#94a3b8", border: "1px solid rgba(255,255,255,0.12)" },
};
const DOT_GREEN = "#34d399";
const DOT_BLUE = "#38bdf8";
const DOT_AMBER = "#fbbf24";
const DOT_RED = "#f87171";
const DOT_MUTED = "#64748b";
const CARD = {
    background: "rgba(255,255,255,0.045)",
    border: "1px solid rgba(255,255,255,0.09)",
    borderRadius: 9,
    padding: "8px 10px",
    boxSizing: "border-box",
    overflow: "hidden",
};
const AMBER_PILL = {
    borderRadius: 8,
    padding: "6px 9px",
    background: "rgba(245,158,11,0.15)",
    border: "1px solid rgba(245,158,11,0.32)",
    fontSize: 11.5,
    fontWeight: 500,
    color: "#fcd34d",
    lineHeight: 1.35,
    boxSizing: "border-box",
    wordBreak: "break-word",
};
const HINT_LINE = {
    fontSize: 11,
    color: "#94a3b8",
    lineHeight: 1.3,
    padding: "1px 2px 0",
    wordBreak: "break-word",
};
const SMALL = { fontSize: 11, lineHeight: 1.35, color: "#94a3b8", wordBreak: "break-word" };
const ELLIPSIS = { whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" };
const SECTION_LABEL = {
    fontSize: 10,
    fontWeight: 700,
    letterSpacing: "0.05em",
    textTransform: "uppercase",
    color: "#94a3b8",
    padding: "2px 2px 0",
};
// Scoped GamepadUI focus styles: ensures Steam's .gpfocus class and our focus state ALWAYS stand out clearly.
const VELA_CSS = `
.vela-btn {
  transition: transform 90ms ease, box-shadow 90ms ease, background 90ms ease, border-color 90ms ease !important;
  outline: none !important;
  overflow: hidden !important;
}
.vela-tile.gpfocus, .vela-tile:focus, .vela-tile.vela-focused {
  background: rgba(255, 255, 255, 0.24) !important;
  border-color: #ffffff !important;
  box-shadow: inset 0 0 0 1px #ffffff, 0 0 12px rgba(56, 189, 248, 0.6) !important;
  transform: translateY(-1px) !important;
}
.vela-tile.vela-active.gpfocus, .vela-tile.vela-active:focus, .vela-tile.vela-active.vela-focused {
  background: linear-gradient(135deg, #25a9ff, #0284c7) !important;
  border-color: #ffffff !important;
  box-shadow: inset 0 0 0 1px #ffffff, 0 0 14px rgba(56, 189, 248, 0.75) !important;
}
.vela-tab.gpfocus, .vela-tab:focus, .vela-tab.vela-focused {
  background: #ffffff !important;
  color: #0b1220 !important;
  border-color: #ffffff !important;
  box-shadow: inset 0 0 0 1.5px #38bdf8, 0 2px 10px rgba(255, 255, 255, 0.35) !important;
}
.vela-action.gpfocus, .vela-action:focus, .vela-action.vela-focused {
  background: #ffffff !important;
  color: #0b1220 !important;
  border-color: #ffffff !important;
  box-shadow: inset 0 0 0 1.5px #38bdf8, 0 2px 10px rgba(255, 255, 255, 0.3) !important;
}
.vela-btn.vela-disabled, .vela-btn.vela-disabled.gpfocus, .vela-btn.vela-disabled:focus, .vela-btn.vela-disabled.vela-focused {
  background: rgba(255, 255, 255, 0.06) !important;
  color: #64748b !important;
  opacity: 0.45 !important;
  border-color: rgba(255, 255, 255, 0.11) !important;
  box-shadow: none !important;
  transform: none !important;
}
`;
function VelaBtn({ variant = "action", active = false, disabled = false, busy = false, preferredFocus, style, onClick, children, }) {
    const [focused, setFocused] = SP_REACT.useState(false);
    const isTile = variant === "tile";
    const isTab = variant === "tab";
    const isPrimary = variant === "primary";
    let base;
    if (isTile) {
        base = {
            minWidth: 0,
            width: "100%",
            flex: 1,
            margin: 0,
            padding: "8px 10px",
            textAlign: "left",
            borderRadius: 8,
            lineHeight: 1.25,
            boxSizing: "border-box",
            background: focused
                ? (active ? "linear-gradient(135deg, #25a9ff, #0284c7)" : "rgba(255,255,255,0.22)")
                : (active ? "linear-gradient(135deg, rgba(26,159,255,0.34), rgba(14,165,233,0.16))" : "rgba(255,255,255,0.06)"),
            border: focused ? "2px solid #ffffff" : (active ? "1.5px solid #38bdf8" : "1px solid rgba(255,255,255,0.11)"),
            boxShadow: focused ? "0 0 0 1px #ffffff, 0 0 14px rgba(56,189,248,0.6)" : "none",
            transform: focused ? "translateY(-1px)" : "none",
            color: "#edf1f7",
            opacity: disabled && !active ? 0.4 : busy ? 0.78 : 1,
        };
    }
    else if (isTab) {
        base = {
            minWidth: 0,
            width: "100%",
            flex: 1,
            margin: 0,
            padding: "6px 4px",
            borderRadius: 7,
            fontSize: 11.5,
            fontWeight: 700,
            lineHeight: 1.2,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 5,
            boxSizing: "border-box",
            background: focused ? "#ffffff" : (active ? "#1a9fff" : "rgba(255,255,255,0.065)"),
            color: focused ? "#0b1220" : (active ? "#ffffff" : "#cbd5e1"),
            border: focused ? "1.5px solid #ffffff" : (active ? "1px solid #38bdf8" : "1px solid rgba(255,255,255,0.10)"),
            boxShadow: focused ? "0 0 0 2px #38bdf8, 0 2px 10px rgba(255,255,255,0.32)" : "none",
        };
    }
    else {
        base = {
            minWidth: 0,
            width: "100%",
            margin: 0,
            padding: "7px 10px",
            fontSize: 12,
            fontWeight: 600,
            borderRadius: 7,
            lineHeight: 1.25,
            boxSizing: "border-box",
            background: focused ? "#ffffff" : (isPrimary || active ? "#1a9fff" : "rgba(255,255,255,0.08)"),
            color: focused ? "#0b1220" : (isPrimary || active ? "#ffffff" : "#e2e8f0"),
            border: focused ? "1.5px solid #ffffff" : (isPrimary || active ? "1px solid #38bdf8" : "1px solid rgba(255,255,255,0.12)"),
            boxShadow: focused ? "0 0 0 2px #38bdf8, 0 2px 10px rgba(255,255,255,0.28)" : "none",
            opacity: disabled ? 0.45 : busy ? 0.78 : 1,
        };
    }
    const cls = [
        "vela-btn",
        isTile ? "vela-tile" : isTab ? "vela-tab" : "vela-action",
        active ? "vela-active" : "",
        focused ? "vela-focused" : "",
        disabled ? "vela-disabled" : "",
    ].filter(Boolean).join(" ");
    return (SP_JSX.jsx(DFL.DialogButton, { className: cls, disabled: disabled, preferredFocus: preferredFocus, noFocusRing: true, onGamepadFocus: () => setFocused(true), onGamepadBlur: () => setFocused(false), onClick: () => {
            if (!disabled && !busy && onClick)
                onClick();
        }, style: { ...base, ...style }, children: children }));
}
function VelaToggleRow({ label, description, checked, disabled = false, busy = false, preferredFocus, onChange, }) {
    return (SP_JSX.jsxs(VelaBtn, { variant: "tile", active: checked, disabled: disabled, busy: busy, preferredFocus: preferredFocus, onClick: () => onChange(!checked), style: { display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10, padding: "8px 10px" }, children: [SP_JSX.jsxs("div", { style: { flex: 1, minWidth: 0 }, children: [SP_JSX.jsx("div", { style: { fontSize: 12.5, fontWeight: 700, color: "#fff", ...ELLIPSIS }, children: label }), description && (SP_JSX.jsx("div", { style: { fontSize: 11, color: checked ? "#e0f2fe" : "#94a3b8", marginTop: 2, ...ELLIPSIS }, children: description }))] }), SP_JSX.jsx("div", { style: {
                    width: 36,
                    height: 20,
                    borderRadius: 10,
                    flexShrink: 0,
                    padding: 2,
                    boxSizing: "border-box",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: checked ? "flex-end" : "flex-start",
                    background: checked ? "#38bdf8" : "rgba(255,255,255,0.18)",
                    border: checked ? "1px solid rgba(255,255,255,0.45)" : "1px solid rgba(255,255,255,0.16)",
                }, children: SP_JSX.jsx("div", { style: { width: 14, height: 14, borderRadius: "50%", background: "#ffffff", boxShadow: "0 1px 2px rgba(0,0,0,0.35)" } }) })] }));
}
function chunkPairs(items) {
    const rows = [];
    for (let i = 0; i < items.length; i += 2)
        rows.push(items.slice(i, i + 2));
    return rows;
}
function StatusPill({ text, tone }) {
    return (SP_JSX.jsx("span", { style: { fontSize: 10.5, fontWeight: 600, padding: "2px 6px", borderRadius: 5, lineHeight: 1.3, ...ELLIPSIS, ...PILL_STYLES[tone] }, children: text }));
}
function TabDot({ color }) {
    return SP_JSX.jsx("span", { style: { width: 5, height: 5, borderRadius: "50%", background: color, display: "inline-block", flexShrink: 0 } });
}
// ---- ReportBox (compact, inside System tab) -------------------------------------------------------------------------
function sendError(e) {
    const m = String(e?.message ?? e);
    if (m === "not_configured")
        return "";
    if (m.startsWith("rate_limited:"))
        return t("rp.rateLimited", { min: Math.max(1, Math.ceil(Number(m.split(":")[1]) / 60)) });
    return t("rp.failed", { why: m.replace(/^(relay|network):/, "") });
}
function ReportBox({ game, rp, onDone }) {
    const [open, setOpen] = SP_REACT.useState(false);
    const [target, setTarget] = SP_REACT.useState(null);
    const [reason, setReason] = SP_REACT.useState("crash");
    const [text, setText] = SP_REACT.useState("");
    const [phase, setPhase] = SP_REACT.useState("form");
    const [pv, setPv] = SP_REACT.useState(null);
    const [msg, setMsg] = SP_REACT.useState(null);
    const [dismissedKey, setDismissedKey] = SP_REACT.useState(null);
    const reset = () => { setOpen(false); setTarget(null); setPhase("form"); setPv(null); setMsg(null); setText(""); };
    const start = (tg, r) => {
        setTarget(tg);
        setReason(r);
        setPhase("form");
        setPv(null);
        setMsg(null);
        setOpen(true);
    };
    const collect = async () => {
        const tg = target ?? { appid: game.appid, name: game.name, log: null };
        setPhase("collecting");
        setMsg(null);
        try {
            const launch = await launchOptions(tg.appid);
            const p = await api.reportPrepare(tg.appid, reason, text.slice(0, 500), launch, tg.name, tg.log);
            setPv(p);
            setPhase("preview");
            if (!p.configured)
                setMsg(t("rp.notConfigured", { path: p.path }));
        }
        catch (e) {
            setMsg(String(e?.message ?? e));
            setPhase("form");
        }
    };
    const send = async () => {
        if (!pv)
            return;
        setPhase("sending");
        setMsg(null);
        try {
            const r = await api.reportSend(pv.id);
            setMsg(t("rp.sent", { id: r.report_id }));
            setPhase("done");
            onDone();
        }
        catch (e) {
            setMsg(sendError(e) || t("rp.notConfigured", { path: pv.path }));
            setPhase("preview");
        }
    };
    const p = rp?.pending;
    if (!open && p && p.key !== dismissedKey) {
        const name = appName(p.appid);
        const answer = async (never) => {
            setDismissedKey(p.key);
            try {
                await api.reportDismiss(p.key, never);
            }
            catch {
                setDismissedKey(null);
            }
            onDone();
        };
        const crashy = p.why.some((w) => w === "gpu_hang" || w === "short_run");
        return (SP_JSX.jsxs("div", { style: { ...CARD, display: "flex", flexDirection: "column", gap: 7 }, children: [SP_JSX.jsxs("div", { style: { borderRadius: 7, padding: "7px 9px", background: "rgba(245,158,11,0.14)", border: "1px solid rgba(245,158,11,0.32)" }, children: [SP_JSX.jsxs("div", { style: { fontSize: 12, fontWeight: 600, color: "#fcd34d" }, children: ["Last run ended early (", name, ")"] }), p.why.length > 0 && SP_JSX.jsx("div", { style: { fontSize: 11, color: "#cbd5e1", marginTop: 2 }, children: p.why.map(reportWhy).join(" · ") }), SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", gap: 6, marginTop: 7 }, "flow-children": "row", children: [SP_JSX.jsx(VelaBtn, { variant: "primary", style: { flex: 1 }, onClick: () => start({ appid: p.appid, name, log: p.key }, crashy ? "crash" : "fsr"), children: "Send log" }), SP_JSX.jsx(VelaBtn, { style: { width: "auto", flexShrink: 0 }, onClick: () => answer(false), children: "Dismiss" })] }), SP_JSX.jsx("div", { style: { marginTop: 5 }, children: SP_JSX.jsx(VelaBtn, { style: { padding: "5px 8px", fontSize: 11 }, onClick: () => answer(true), children: t("rp.askNever") }) })] }), SP_JSX.jsx(VelaBtn, { onClick: () => start({ appid: game.appid, name: game.name, log: null }, "crash"), children: t("rp.button") })] }));
    }
    if (!open) {
        return (SP_JSX.jsx(VelaBtn, { onClick: () => start({ appid: game.appid, name: game.name, log: null }, "crash"), children: t("rp.button") }));
    }
    const busy = phase === "collecting" || phase === "sending";
    return (SP_JSX.jsxs("div", { style: { ...CARD, display: "flex", flexDirection: "column", gap: 7 }, children: [SP_JSX.jsxs("div", { style: { fontSize: 11.5, fontWeight: 600, color: "#cbd5e1", ...ELLIPSIS }, children: [t("rp.title"), " \u00B7 ", target?.name ?? game.name] }), phase === "form" || phase === "collecting" ? (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsx(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 5 }, "flow-children": "column", children: chunkPairs(REPORT_REASONS).map((pair, idx) => (SP_JSX.jsx(DFL.Focusable, { style: { display: "flex", gap: 5 }, "flow-children": "row", children: pair.map((r) => (SP_JSX.jsxs(VelaBtn, { busy: busy, active: reason === r, onClick: () => setReason(r), style: { flex: 1, padding: "6px 7px", textAlign: "left", fontSize: 11, ...ELLIPSIS }, children: [reason === r ? "✓ " : "", t(`rp.reason.${r}`)] }, r))) }, idx))) }), SP_JSX.jsx(DFL.TextField, { label: t("rp.textLabel"), value: text, disabled: busy, onChange: (e) => setText(String(e?.target?.value ?? "").slice(0, 500)) }), SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", gap: 6 }, "flow-children": "row", children: [SP_JSX.jsx(VelaBtn, { variant: "primary", busy: busy, onClick: collect, style: { flex: 1 }, children: phase === "collecting" ? t("rp.collecting") : t("rp.collect") }), SP_JSX.jsx(VelaBtn, { busy: busy, onClick: reset, style: { width: "auto", flexShrink: 0 }, children: t("rp.cancel") })] })] })) : (SP_JSX.jsxs(SP_JSX.Fragment, { children: [pv && phase !== "done" && (SP_JSX.jsxs("div", { style: SMALL, children: [SP_JSX.jsx("div", { children: t("rp.files", { n: pv.files.length, kb: Math.max(1, Math.round(pv.zip_bytes / 1024)) }) }), pv.files.map((f) => SP_JSX.jsxs("div", { children: ["\u2022 ", f.name, " \u00B7 ", Math.max(1, Math.round(f.bytes / 1024)), " KB"] }, f.name))] })), SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", gap: 6 }, "flow-children": "row", children: [phase !== "done" && pv?.configured && (SP_JSX.jsx(VelaBtn, { variant: "primary", busy: busy, onClick: send, style: { flex: 1 }, children: phase === "sending" ? t("rp.sending") : msg ? t("rp.retry") : t("rp.send") })), SP_JSX.jsx(VelaBtn, { busy: busy, onClick: reset, style: { flex: phase === "done" ? 1 : undefined, width: phase === "done" ? "100%" : "auto" }, children: phase === "done" ? "OK" : t("rp.cancel") })] })] })), msg && SP_JSX.jsx("div", { style: { ...SMALL, color: phase === "done" ? "#6ee7b7" : "#cbd5e1" }, children: msg })] }));
}
function useUpdates(visible) {
    const [st, setSt] = SP_REACT.useState(null);
    const [manual, setManual] = SP_REACT.useState(null);
    const [phase, setPhase] = SP_REACT.useState("idle");
    const [msg, setMsg] = SP_REACT.useState(null);
    SP_REACT.useEffect(() => {
        if (!visible)
            return;
        api.updateState(true).then(setSt).catch(() => undefined);
    }, [visible]);
    const checkNow = async () => {
        setManual("checking");
        setMsg(null);
        try {
            setSt(await api.updateCheck());
        }
        catch (e) {
            setMsg(updateError(e?.message ?? String(e)));
        }
        setManual("done");
    };
    const enable = async (on) => {
        try {
            setSt(await api.updateEnable(on));
        }
        catch { /* stored value returns on next open */ }
    };
    const install = async () => {
        if (phase === "preparing")
            return;
        setPhase("preparing");
        setMsg(null);
        try {
            const p = await api.updatePrepare();
            const backend = window.DeckyBackend;
            if (!backend?.call)
                throw new Error("no_decky");
            await backend.call("utilities/install_plugin", p.url, p.name, p.version, p.hash, p.install_type);
            setPhase("confirm");
        }
        catch (e) {
            setMsg(updateError(e?.message ?? String(e)));
            setPhase("idle");
        }
    };
    return { st, manual, phase, msg, checkNow, enable, install };
}
function UpdateBanner({ up }) {
    if (!up.st?.available)
        return null;
    return (SP_JSX.jsxs("div", { style: { borderRadius: 7, padding: "7px 9px", background: "rgba(26,159,255,0.16)", border: "1px solid rgba(56,189,248,0.34)" }, children: [SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", alignItems: "center", gap: 8 }, "flow-children": "row", children: [SP_JSX.jsx("div", { style: { fontSize: 12, fontWeight: 600, color: "#fff", flexGrow: 1 }, children: t("up.available", { v: up.st.latest ?? "" }) }), SP_JSX.jsx(VelaBtn, { variant: "primary", busy: up.phase === "preparing", onClick: up.install, style: { width: "auto", flexShrink: 0, padding: "5px 10px", fontSize: 11.5 }, children: up.phase === "preparing" ? t("up.preparing") : t("up.update") })] }), up.phase === "confirm" && SP_JSX.jsx("div", { style: { ...SMALL, marginTop: 4 }, children: t("up.confirm") }), up.msg && SP_JSX.jsx("div", { style: { ...SMALL, color: "#fcd34d", marginTop: 4 }, children: up.msg })] }));
}
function UpdateSection({ up }) {
    const st = up.st;
    const err = up.manual === "done" && st?.error ? updateError(st.error) : null;
    const upToDate = up.manual === "done" && !st?.available && !err && !up.msg;
    return (SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 6 }, "flow-children": "column", children: [SP_JSX.jsx(UpdateBanner, { up: up }), SP_JSX.jsx(VelaToggleRow, { label: t("up.auto"), checked: st?.enabled ?? true, disabled: !st, onChange: (on) => up.enable(on) }), SP_JSX.jsx(VelaBtn, { busy: up.manual === "checking", onClick: up.checkNow, children: up.manual === "checking" ? t("up.checking") : upToDate ? "✓ Up to date" : t("up.checkNow") }), err && SP_JSX.jsx("div", { style: { ...SMALL, color: "#fcd34d" }, children: err }), !st?.available && up.msg && SP_JSX.jsx("div", { style: { ...SMALL, color: "#fcd34d" }, children: up.msg })] }));
}
// ---- Main Tabbed Panel ----------------------------------------------------------------------------------------------
function Content() {
    const visible = useQuickAccessVisible();
    const up = useUpdates(visible);
    const [tab, setTab] = SP_REACT.useState("upscale");
    const [game, setGame] = SP_REACT.useState(currentApp());
    const [res, setRes] = SP_REACT.useState(null);
    const [err, setErr] = SP_REACT.useState(null);
    const [gs, setGs] = SP_REACT.useState(null);
    const [gsApp, setGsApp] = SP_REACT.useState(null);
    const [busy, setBusy] = SP_REACT.useState(false);
    const load = async () => {
        const g = currentApp();
        setGame(g);
        if (!g)
            return;
        const r = await steamResolution(g.appid);
        setRes(r);
        try {
            const first = launchSeen !== g.appid;
            const lo = first ? await launchOptions(g.appid) : null;
            if (first) {
                launchSeen = g.appid;
                launchKept = "";
            }
            const s = await api.game(g.appid, r, lo);
            setGs(s);
            setGsApp(g.appid);
            setErr(null);
        }
        catch (e) {
            setErr(e?.message ?? String(e));
            setGs(null);
        }
    };
    SP_REACT.useEffect(() => {
        if (!visible)
            return;
        launchSeen = null;
        return makePoll(load, 1500);
    }, [visible]);
    const stepTab = (delta) => {
        setTab((cur) => {
            const idx = TABS.findIndex((x) => x.id === cur);
            return TABS[(idx + delta + TABS.length) % TABS.length].id;
        });
    };
    const onButtonDown = (evt) => {
        const b = evt?.detail?.button;
        if (b === DFL.GamepadButton.BUMPER_LEFT) {
            evt.stopPropagation?.();
            evt.preventDefault?.();
            stepTab(-1);
        }
        else if (b === DFL.GamepadButton.BUMPER_RIGHT) {
            evt.stopPropagation?.();
            evt.preventDefault?.();
            stepTab(1);
        }
    };
    // V06: nothing acts on a game until its own state has arrived
    const stale = !game || !gs || gsApp !== game.appid;
    const ready = !stale;
    const toast = (e) => toaster.toast({ title: NAME, body: e?.message ?? String(e) });
    const setLaunch = (o) => { if (game)
        setLaunchOptions(game.appid, o); };
    const setOverride = async (r) => {
        if (!r || !game)
            return;
        await SteamClient.Apps.SetAppResolutionOverride(Number(game.appid), r);
        setRes(r);
    };
    const refresh = async () => {
        if (!game)
            return;
        const r = await steamResolution(game.appid);
        setRes(r);
        setGs(await api.game(game.appid, r, null));
        setGsApp(game.appid);
    };
    const run = (fn, queued = false) => {
        if (!queued && serial.busy())
            return Promise.resolve();
        return serial.run(async () => {
            setBusy(true);
            try {
                await fn();
                await refresh();
            }
            catch (e) {
                toast(e);
            }
            finally {
                setBusy(false);
            }
        });
    };
    const pick = (m, queued = false) => run(async () => {
        if (!game)
            return;
        const launch = await launchOptions(game.appid);
        const r = await api.applyModel(game.appid, m, launch, res);
        if (typeof r.launch_options === "string" && r.launch_options !== launch)
            await setLaunch(r.launch_options);
        await setOverride(r.resolution);
    }, queued);
    const pickNpuSr = (mode) => run(async () => {
        if (!game)
            return;
        const launch = await launchOptions(game.appid);
        const r = await api.applyNpuSr(game.appid, mode, launch);
        if (typeof r.launch_options === "string" && r.launch_options !== launch)
            await setLaunch(r.launch_options);
        if (r.resolution)
            await setOverride(r.resolution);
    });
    const toggleNpuFg = (fgOn, mult, cap) => run(async () => {
        if (!game)
            return;
        const launch = await launchOptions(game.appid);
        const r = await api.applyNpuFg(game.appid, fgOn, launch, mult ?? null, cap ?? null);
        if (typeof r.launch_options === "string" && r.launch_options !== launch)
            await setLaunch(r.launch_options);
    });
    const fixConflictTokens = (tokens) => run(async () => {
        if (!game || !tokens.length)
            return;
        const launch = await launchOptions(game.appid);
        const r = await api.fixConflict(game.appid, tokens, launch);
        if (typeof r.launch_options === "string" && r.launch_options !== launch)
            await setLaunch(r.launch_options);
    });
    // ---- silent one-time fixes of what an older Vela left (only when state matches current game) ----
    if (ready && game && gs) {
        if (gs.llfg_on && !busy && llfgFixed !== game.appid) {
            llfgFixed = game.appid;
            setTimeout(() => run(async () => {
                const launch = await launchOptions(game.appid);
                const r = await api.llfgOff(game.appid, launch);
                if (r.launch_options !== null && r.launch_options !== launch)
                    await setLaunch(r.launch_options);
            }, true), 0);
        }
        if (gs.launch_fix && !busy && launchKept !== game.appid) {
            launchKept = game.appid;
            setTimeout(() => run(async () => {
                const launch = await launchOptions(game.appid);
                const r = await api.launchFix(game.appid, launch);
                if (r.launch_options !== null && r.launch_options !== launch)
                    await setLaunch(r.launch_options);
            }, true), 0);
        }
        if (gs.window_fix && !busy && windowFixed !== game.appid) {
            windowFixed = game.appid;
            setTimeout(() => run(async () => setOverride((await api.windowFix(game.appid)).resolution), true), 0);
        }
        if (gs.layer_on && !gs.running && !busy && layerFixed !== game.appid) {
            layerFixed = game.appid;
            setTimeout(() => pick("off", true), 0);
        }
        if (gs.npu_extra && gs.npu_extra.sr !== "off" && gs.npu_extra.sr_tokens_stale && !busy && srTokensFixed !== game.appid) {
            srTokensFixed = game.appid;
            const srMode = gs.npu_extra.sr;
            setTimeout(() => run(async () => {
                const launch = await launchOptions(game.appid);
                const r = await api.applyNpuSr(game.appid, srMode, launch);
                if (typeof r.launch_options === "string" && r.launch_options !== launch)
                    await setLaunch(r.launch_options);
            }, true), 0);
        }
    }
    // ---- derived game state ----
    const s3 = ready && gs ? gs.sgsr3 : null;
    const on = !!(s3 && s3.installed);
    const kind = ready && gs ? gs.check.kind : "none";
    const supported = !!(ready && gs && kind !== "none" && !gs.layer_on);
    const model = on && gs ? gs.model : "off";
    const status = ready && gs ? statusOf(gs) : null;
    const nx = ready && gs ? gs.npu_extra ?? null : null;
    const blocked = !!(ready && gs && ["anticheat", "not_installed"].includes(gs.check.reason ?? ""));
    const fsr1 = !!(ready && gs && kind === "none" && !["not_installed", "non_steam"].includes(gs.check.reason ?? ""));
    const offered = new Map((ready && gs ? gs.models : []).map((m) => [m.id, m.ok]));
    const why = new Map((ready && gs ? gs.models : []).map((m) => [m.id, m.why]));
    const kitNeedsRestart = !!(ready && gs && supported && on && gs.running && s3 && !s3.log);
    const srNeedsRestart = !!(ready && gs && gs.running && nx?.sr_needs_restart);
    const fgNeedsRestart = !!(ready && gs && gs.running && nx?.fg_needs_restart);
    const needRestart = kitNeedsRestart || srNeedsRestart || fgNeedsRestart;
    // Header status pills
    const srTel = nx?.sr_telemetry ?? null;
    const fgTel = nx?.fg_telemetry ?? null;
    const allConflicts = nx?.conflicts ?? [];
    const srConflicts = allConflicts.filter((c) => c.scope === "sr" || c.scope === "both");
    const fgConflicts = allConflicts.filter((c) => c.scope === "fg" || c.scope === "both");
    const hasConflict = allConflicts.length > 0;
    const srWantW = nx?.sr === "quality" ? 1280 : 960;
    const srWantH = nx?.sr === "quality" ? 720 : 540;
    const srSurfCap = !!(ready && gs?.running && nx && nx.sr !== "off" && !srNeedsRestart && srTel && (srTel.state === "surf_cap" || (srTel.state === "idle_res" && srTel.inW === srWantW && srTel.inH === srWantH)));
    const srNpuErr = !!(ready && gs?.running && nx && nx.sr !== "off" && !srNeedsRestart && srTel && srTel.state === "npu_err");
    const srIdleRes = !!(ready && gs?.running && nx && nx.sr !== "off" && !srNeedsRestart && srTel && !srSurfCap && !srNpuErr && (srTel.state === "idle_res" || (srTel.state === "active" && srTel.inH !== srWantH && !(nx.sr !== "quality" && srTel.inH === 360))));
    let srPillText = "Upscale: Off";
    let srPillTone = "muted";
    if (ready && gs) {
        if (supported && model !== "off") {
            const mName = MODEL_NAME[model] ?? model;
            const npuSt = s3?.log?.npu?.state;
            const isF4 = model === "fsr4" || model === "fsr4fast" || model === "anf";
            const onNpu = !!(gs.running && s3?.log?.sgsr3 && (status?.text?.includes(t("st.onNpu")) || (isF4 && npuSt === "on" && status?.dot !== YELLOW)));
            const onGpu = !!(gs.running && s3?.log?.sgsr3 && !onNpu && (status?.text?.includes(t("st.onGpu")) || npuSt === "fallback"));
            const tag = kitNeedsRestart ? " ↻" : onNpu ? " · NPU" : onGpu ? " · GPU" : "";
            srPillText = `${mName}${tag}`;
            srPillTone = kitNeedsRestart || status?.dot === YELLOW || status?.dot === RED ? "amber" : "green";
        }
        else if (nx && nx.sr !== "off") {
            const srTitle = nx.sr === "quality" ? t("npu_extra.sr.quality") : nx.sr === "ultra" ? t("npu_extra.sr.ultra") : t("npu_extra.sr.perf");
            const srShort = nx.sr === "quality" ? "Qual" : nx.sr === "ultra" ? "Bal" : "Perf";
            if (srNeedsRestart) {
                srPillText = `${srTitle} ↻`;
                srPillTone = "amber";
            }
            else if (srConflicts.length > 0) {
                srPillText = `${srShort} · Conflict`;
                srPillTone = "amber";
            }
            else if (srSurfCap) {
                srPillText = `${srShort} · Surface cap`;
                srPillTone = "amber";
            }
            else if (srNpuErr) {
                srPillText = `${srShort} · NPU error`;
                srPillTone = "amber";
            }
            else if (srIdleRes && srTel) {
                srPillText = `${srShort} · ${srTel.inH}p`;
                srPillTone = "amber";
            }
            else if (gs.running && srTel?.state === "active") {
                srPillText = `${srShort} · ${srTel.inH}→${srTel.outH}p`;
                srPillTone = "green";
            }
            else {
                srPillText = srTitle;
                srPillTone = "green";
            }
        }
        else if (srNeedsRestart) {
            srPillText = "Upscale: Off ↻";
            srPillTone = "amber";
        }
    }
    let fgPillText = "FG: Off";
    let fgPillTone = "muted";
    if (ready && gs && nx) {
        if (nx.fg) {
            const mult = (nx.fg_mult ?? 2) >= 3 ? 3 : 2;
            if (fgNeedsRestart) {
                fgPillText = `FG ${mult}× ↻`;
                fgPillTone = "amber";
            }
            else if (fgConflicts.length > 0) {
                fgPillText = `FG · Conflict`;
                fgPillTone = "amber";
            }
            else if (gs.running && fgTel?.state === "low_fps") {
                fgPillText = `FG · Low FPS`;
                fgPillTone = "amber";
            }
            else if (gs.running && fgTel?.state === "active" && fgTel.shownFps > 0) {
                fgPillText = `FG ${mult}× · ${Math.round(fgTel.shownFps)} FPS`;
                fgPillTone = "blue";
            }
            else {
                fgPillText = `FG ${mult}×`;
                fgPillTone = "blue";
            }
        }
        else if (fgNeedsRestart) {
            fgPillText = "FG: Off ↻";
            fgPillTone = "amber";
        }
    }
    // Tab indicator dots
    const srTabOn = !!(ready && gs && (supported ? model !== "off" : (nx && nx.sr !== "off") || srNeedsRestart));
    const fgTabOn = !!(ready && gs && nx && (nx.fg || fgNeedsRestart));
    const sysBadge = !!(up.st?.available || (ready && gs?.report?.pending));
    // Header status indicator
    let headerDot = DOT_MUTED;
    let headerStatus = "Ready";
    if (ready && gs) {
        const anyActive = (supported && model !== "off") || !!(nx && (nx.sr !== "off" || nx.fg));
        if (needRestart) {
            headerDot = DOT_AMBER;
            headerStatus = "重启游戏";
        }
        else if (status?.dot === RED) {
            headerDot = DOT_RED;
            headerStatus = "Check files";
        }
        else if (hasConflict) {
            headerDot = DOT_AMBER;
            headerStatus = "Conflict";
        }
        else if ((supported && on && status?.dot === YELLOW) || srSurfCap || srNpuErr) {
            headerDot = DOT_AMBER;
            headerStatus = "Attention";
        }
        else if (gs.running) {
            headerDot = anyActive ? DOT_GREEN : DOT_MUTED;
            headerStatus = anyActive ? "Active" : "Running";
        }
        else {
            headerDot = anyActive ? DOT_GREEN : DOT_MUTED;
            headerStatus = "Ready";
        }
    }
    const renderConflicts = (list) => {
        if (!list.length)
            return null;
        return (SP_JSX.jsx(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 6 }, "flow-children": "column", children: list.map((c) => (SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 5 }, "flow-children": "column", children: [SP_JSX.jsxs("div", { style: AMBER_PILL, children: [SP_JSX.jsxs("div", { style: { fontWeight: 700, marginBottom: 2 }, children: ["Conflict: ", c.title] }), SP_JSX.jsx("div", { children: c.detail }), gs?.running && c.tokens.length > 0 && (SP_JSX.jsx("div", { style: { marginTop: 3, opacity: 0.9 }, children: "Restart the game after removing it." }))] }), c.tokens.length > 0 && (SP_JSX.jsxs(VelaBtn, { busy: busy, onClick: () => fixConflictTokens(c.tokens), children: ["Remove ", c.title, " from launch options"] }))] }, c.id))) }));
    };
    // ---- Tab 1: Upscale ----
    const renderUpscaleTab = () => {
        if (!game) {
            return SP_JSX.jsx("div", { style: { ...CARD, textAlign: "center", fontSize: 12, color: "#94a3b8", padding: "14px 12px" }, children: "Open a game or its library page to configure upscaling." });
        }
        if (!ready || !gs) {
            return SP_JSX.jsx("div", { style: { ...CARD, fontSize: 12, color: "#94a3b8" }, children: err ?? t("t.loading") });
        }
        const renderUniversalSr = (compact) => {
            if (!nx)
                return null;
            const srModes = [
                { id: "off", name: t("npu_extra.sr.off"), tag: "Native" },
                { id: "quality", name: t("npu_extra.sr.quality"), tag: t("npu_extra.sr.qualityNote") },
                { id: "ultra", name: t("npu_extra.sr.ultra"), tag: t("npu_extra.sr.ultraNote") },
                { id: "performance", name: t("npu_extra.sr.perf"), tag: t("npu_extra.sr.perfNote") },
            ];
            return (SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: compact ? 6 : 7 }, "flow-children": "column", children: [compact && (SP_JSX.jsx("div", { style: { ...SECTION_LABEL, paddingTop: 6, borderTop: "1px solid rgba(255,255,255,0.08)" }, children: "Universal NPU Upscale (DX11 / fallback)" })), chunkPairs(srModes).map((pair, idx) => (SP_JSX.jsx(DFL.Focusable, { style: { display: "flex", gap: 6 }, "flow-children": "row", children: pair.map((m) => {
                            const lit = nx.sr === m.id;
                            const ok = m.id === "off" || (m.id === "ultra" ? !!(nx.sr_ultra_ready ?? nx.sr_ready) : !!nx.sr_ready);
                            return (SP_JSX.jsxs(VelaBtn, { variant: "tile", active: lit, disabled: !ok, busy: busy, preferredFocus: !compact && lit, onClick: () => !lit && pickNpuSr(m.id), style: { padding: compact ? "7px 9px" : "9px 10px" }, children: [SP_JSX.jsxs("div", { style: { display: "flex", alignItems: "center", justifyContent: "space-between", gap: 4 }, children: [SP_JSX.jsx("span", { style: { fontSize: compact ? 12 : 12.5, fontWeight: 700, color: "#fff", ...ELLIPSIS }, children: m.name }), lit && SP_JSX.jsx("span", { style: { fontSize: 11, fontWeight: 700, color: "#7dd3fc", flexShrink: 0 }, children: "\u2713" })] }), SP_JSX.jsx("div", { style: { fontSize: 10.5, color: lit ? "#e0f2fe" : "#94a3b8", marginTop: 2, ...ELLIPSIS }, children: m.tag })] }, m.id));
                        }) }, idx))), busy ? (SP_JSX.jsx("div", { style: HINT_LINE, children: t("t.busy") })) : srNeedsRestart ? (SP_JSX.jsxs("div", { style: AMBER_PILL, children: ["\u21BB ", nx.sr !== "off" ? t("npu_extra.sr.restartOn") : t("npu_extra.sr.restartOff")] })) : !nx.sr_ready && nx.sr === "off" ? (SP_JSX.jsx("div", { style: AMBER_PILL, children: t("npu_extra.sr.needPkg") })) : srSurfCap && srTel ? (SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 6 }, "flow-children": "column", children: [SP_JSX.jsxs("div", { style: AMBER_PILL, children: ["Display locked to ", srTel.inW, "\u00D7", srTel.inH, " (max ", srTel.outW, "\u00D7", srTel.outH, ") \u2014 could not open 1080p output. Restart game, or reset Steam resolution to Default and pick ", srWantW, "\u00D7", srWantH, " in game."] }), SP_JSX.jsx(VelaBtn, { busy: busy, onClick: () => run(async () => { await setOverride("Default"); }), children: "Reset Steam resolution to Default" })] })) : srNpuErr ? (SP_JSX.jsx("div", { style: AMBER_PILL, children: "NPU upscaler could not connect to the NPU service \u2014 check the System tab." })) : srIdleRes && srTel ? (SP_JSX.jsxs("div", { style: AMBER_PILL, children: ["Game at ", srTel.inW, "\u00D7", srTel.inH, " \u2014 set ", srWantW, "\u00D7", srWantH, " in game (or restart)"] })) : gs.running && nx.sr !== "off" && srTel?.state === "active" ? (SP_JSX.jsxs("div", { style: { ...HINT_LINE, color: "#6ee7b7", fontWeight: 500 }, children: ["\u25CF ", srTel.inW, "\u00D7", srTel.inH, " \u2192 ", srTel.outW, "\u00D7", srTel.outH, " \u00B7 ", srTel.npuMs.toFixed(1), " ms", nx.sr === "ultra" && nx.fg ? " · Tip: Performance + FG hits ~115–120 FPS" : ""] })) : nx.sr !== "off" ? (SP_JSX.jsxs("div", { style: HINT_LINE, children: ["Auto resolution: ", SP_JSX.jsx("strong", { style: { color: "#e2e8f0" }, children: nx.sr === "quality" ? "1280×720" : "960×540" }), " \u2192 1080p.", nx.sr === "ultra" && nx.fg ? " Tip: Performance + FG is faster (~115–120 FPS)." : ""] })) : null, renderConflicts(srConflicts)] }));
        };
        if (supported) {
            const offAct = model === "off";
            const offeredModels = MODEL_IDS.filter((m) => offered.has(m));
            let foot = null;
            if (busy) {
                foot = SP_JSX.jsx("div", { style: HINT_LINE, children: t("t.busy") });
            }
            else if (kitNeedsRestart) {
                foot = SP_JSX.jsx("div", { style: AMBER_PILL, children: "\u21BB Restart game to apply" });
            }
            else if (on && gs.handoff) {
                foot = SP_JSX.jsxs("div", { style: AMBER_PILL, children: ["\u21BB ", t("learned.launcherOpen")] });
            }
            else if (on && gs.hint) {
                foot = SP_JSX.jsxs("div", { style: AMBER_PILL, children: ["\u2192 ", hintText(gs.hint)] });
            }
            else if (gs.learned && !gs.learned.confirmed && !on) {
                foot = SP_JSX.jsx("div", { style: AMBER_PILL, children: t("learned.folder", { folder: gs.learned.folder }) });
            }
            else if (on && status && (status.dot === YELLOW || status.dot === RED)) {
                const extra = status.why ? ` · ${status.why}` : (status.sub && (s3?.intact === false || s3?.log?.fsr4_fallback) ? ` · ${status.sub}` : "");
                foot = SP_JSX.jsxs("div", { style: AMBER_PILL, children: [status.text, extra] });
            }
            else if (on && gs.running && s3?.log?.sgsr3 && status) {
                const htpMs = s3.npu?.layer?.htp_ms;
                const onNpu = status.text.includes(t("st.onNpu"));
                const parts = [status.text];
                if (status.sub)
                    parts.push(status.sub);
                if (onNpu && typeof htpMs === "number" && htpMs > 0)
                    parts.push(`${htpMs.toFixed(1)} ms`);
                foot = SP_JSX.jsxs("div", { style: { ...HINT_LINE, color: "#6ee7b7", fontWeight: 500 }, children: ["\u25CF ", parts.join(" · ")] });
            }
            else if (on && gs.vk_dlss) {
                foot = SP_JSX.jsxs("div", { style: HINT_LINE, children: ["Select ", SP_JSX.jsx("strong", { style: { color: "#e2e8f0" }, children: "DLSS" }), " in game settings."] });
            }
            else if (gs.check.dx11_only && gs.dx12_choice) {
                foot = SP_JSX.jsx("div", { style: HINT_LINE, children: "Choose DirectX 12 at launch if available." });
            }
            else if (on) {
                const hasXess = (gs.scan?.inputs ?? []).includes("XeSS");
                foot = hasXess
                    ? SP_JSX.jsxs("div", { style: HINT_LINE, children: ["Select ", SP_JSX.jsx("strong", { style: { color: "#e2e8f0" }, children: "DLSS" }), ", ", SP_JSX.jsx("strong", { style: { color: "#e2e8f0" }, children: "XeSS" }), " or ", SP_JSX.jsx("strong", { style: { color: "#e2e8f0" }, children: "FSR" }), " in game settings."] })
                    : SP_JSX.jsxs("div", { style: HINT_LINE, children: ["Select ", SP_JSX.jsx("strong", { style: { color: "#e2e8f0" }, children: "DLSS" }), " or ", SP_JSX.jsx("strong", { style: { color: "#e2e8f0" }, children: "FSR" }), " in game settings."] });
            }
            return (SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 6 }, "flow-children": "column", children: [SP_JSX.jsxs(VelaBtn, { variant: "tile", active: offAct, busy: busy, preferredFocus: offAct, onClick: () => !offAct && pick("off"), style: { display: "flex", alignItems: "center", justifyContent: "space-between", padding: "8px 11px" }, children: [SP_JSX.jsx("span", { style: { fontSize: 13, fontWeight: 700, color: "#fff" }, children: t("off_title") }), SP_JSX.jsx("span", { style: { fontSize: 11, fontWeight: offAct ? 600 : 400, color: offAct ? "#e0f2fe" : "#94a3b8" }, children: offAct ? `✓ ${MODEL_TAG.off}` : MODEL_TAG.off })] }), chunkPairs(offeredModels).map((pair, idx) => (SP_JSX.jsx(DFL.Focusable, { style: { display: "flex", gap: 6 }, "flow-children": "row", children: pair.map((m) => {
                            const lit = model === m;
                            const ok = !!offered.get(m);
                            const sub = ok ? MODEL_TAG[m] : why.get(m) === "chip_no_fsr4" ? "Needs 8 Gen 2+" : t("not_in_build");
                            return (SP_JSX.jsxs(VelaBtn, { variant: "tile", active: lit, disabled: !ok, busy: busy, preferredFocus: lit, onClick: () => !lit && pick(m), children: [SP_JSX.jsxs("div", { style: { display: "flex", alignItems: "center", justifyContent: "space-between", gap: 4 }, children: [SP_JSX.jsx("span", { style: { fontSize: 12.5, fontWeight: 700, color: "#fff", ...ELLIPSIS }, children: MODEL_NAME[m] }), lit && SP_JSX.jsx("span", { style: { fontSize: 11, fontWeight: 700, color: "#7dd3fc", flexShrink: 0 }, children: "\u2713" })] }), SP_JSX.jsx("div", { style: { fontSize: 10.5, color: lit ? "#e0f2fe" : "#94a3b8", marginTop: 2, ...ELLIPSIS }, children: sub })] }, m));
                        }) }, idx))), foot, model === "off" && nx && !blocked && (nx.sr_layer || nx.sr !== "off") && renderUniversalSr(true), model !== "off" && nx && nx.sr !== "off" && (SP_JSX.jsx(VelaBtn, { busy: busy, onClick: () => pickNpuSr("off"), children: "Disable Universal Upscale" }))] }));
        }
        if (gs.layer_on) {
            return SP_JSX.jsxs("div", { style: AMBER_PILL, children: [status?.text, status?.sub ? ` — ${status.sub}` : ""] });
        }
        if (!nx || blocked || (!nx.sr_layer && nx.sr === "off")) {
            return (SP_JSX.jsxs("div", { style: { ...CARD, display: "flex", flexDirection: "column", gap: 4 }, children: [SP_JSX.jsx("div", { style: { fontSize: 12.5, fontWeight: 600, color: "#fff" }, children: status?.text ?? t("not_supported") }), status?.sub && SP_JSX.jsx("div", { style: SMALL, children: status.sub }), fsr1 && !nx?.sr_ready && !nx?.fg_ready && (SP_JSX.jsx("div", { style: SMALL, children: "Steam FSR 1: Quick Access \u2192 Performance \u2192 Scaling Filter." }))] }));
        }
        // Any-Game Universal NPU Upscaler (2x2 grid)
        return renderUniversalSr(false);
    };
    // ---- Tab 2: FrameGen ----
    const renderFgTab = () => {
        if (!game) {
            return SP_JSX.jsx("div", { style: { ...CARD, textAlign: "center", fontSize: 12, color: "#94a3b8", padding: "14px 12px" }, children: "Open a game to enable FrameGen." });
        }
        if (!ready || !gs) {
            return SP_JSX.jsx("div", { style: { ...CARD, fontSize: 12, color: "#94a3b8" }, children: err ?? t("t.loading") });
        }
        if (!nx || blocked || (!nx.fg_layer && !nx.fg)) {
            return (SP_JSX.jsxs("div", { style: { ...CARD, display: "flex", flexDirection: "column", gap: 4 }, children: [SP_JSX.jsx("div", { style: { fontSize: 12.5, fontWeight: 600, color: "#fff" }, children: status?.text ?? t("not_supported") }), status?.sub && SP_JSX.jsx("div", { style: SMALL, children: status.sub })] }));
        }
        const fgDesc = !(nx.fg_ready || nx.fg)
            ? t("npu_extra.fg.needPkg")
            : fgNeedsRestart
                ? "Pending restart"
                : nx.fg
                    ? (gs.running && fgTel?.state === "low_fps"
                        ? `Paused (${Math.round(fgTel.baseFps)} base FPS)`
                        : gs.running && fgTel?.state === "active" && fgTel.shownFps > 0
                            ? `${Math.round(fgTel.baseFps)} → ${Math.round(fgTel.shownFps)} FPS · ${fgTel.npuMs.toFixed(1)} ms`
                            : (gs.running ? "Active" : "Ready"))
                    : "Off";
        const curMult = (nx.fg_mult ?? 2) >= 3 ? 3 : 2;
        const curCap = nx.fg_cap ?? 0;
        const capOpts = [0, 30, 40, 45, 60];
        return (SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 7 }, "flow-children": "column", children: [SP_JSX.jsx(VelaToggleRow, { label: t("npu_extra.fg.label"), description: fgDesc, checked: nx.fg, disabled: !nx.fg_ready && !nx.fg, busy: busy, preferredFocus: true, onChange: (v) => toggleNpuFg(v) }), nx.fg && (SP_JSX.jsx(DFL.Focusable, { style: { display: "flex", gap: 6 }, "flow-children": "row", children: [2, 3].map((m) => {
                        const lit = curMult === m;
                        return (SP_JSX.jsxs(VelaBtn, { variant: "tile", active: lit, busy: busy, onClick: () => !lit && toggleNpuFg(true, m), style: { padding: "7px 10px" }, children: [SP_JSX.jsxs("div", { style: { display: "flex", alignItems: "center", justifyContent: "space-between" }, children: [SP_JSX.jsxs("span", { style: { fontSize: 13, fontWeight: 700, color: "#fff" }, children: [m, "\u00D7"] }), lit && SP_JSX.jsx("span", { style: { fontSize: 11, fontWeight: 700, color: "#7dd3fc" }, children: "\u2713" })] }), SP_JSX.jsx("div", { style: { fontSize: 10.5, color: lit ? "#e0f2fe" : "#94a3b8", marginTop: 1, ...ELLIPSIS }, children: m === 2 ? t("npu_extra.fg.mult2") : t("npu_extra.fg.mult3") })] }, m));
                    }) })), nx.fg && (SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 4 }, "flow-children": "column", children: [SP_JSX.jsxs("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", padding: "1px 2px 0" }, children: [SP_JSX.jsx("span", { style: SECTION_LABEL, children: "Base FPS Cap" }), SP_JSX.jsx("span", { style: { fontSize: 11, color: curCap > 0 ? "#7dd3fc" : "#94a3b8", fontWeight: curCap > 0 ? 600 : 400 }, children: curCap > 0 ? `${curCap} → ${curCap * curMult} FPS` : "Uncapped" })] }), SP_JSX.jsx(DFL.Focusable, { style: { display: "flex", gap: 4 }, "flow-children": "row", children: capOpts.map((c) => {
                                const lit = curCap === c;
                                return (SP_JSX.jsx(VelaBtn, { variant: "tile", active: lit, busy: busy, onClick: () => !lit && toggleNpuFg(true, curMult, c), style: { padding: "6px 2px", textAlign: "center", fontSize: 11.5, fontWeight: lit ? 700 : 600 }, children: c === 0 ? "Off" : String(c) }, c));
                            }) }), SP_JSX.jsx("div", { style: HINT_LINE, children: "把 Steam 帧率上限设为 120 或关闭，再在这里设置上限。" })] })), gs.running && nx.fg && fgTel?.state === "low_fps" && (SP_JSX.jsxs("div", { style: AMBER_PILL, children: ["Paused (", Math.round(fgTel.baseFps), " base FPS) \u2014 needs 25+ base FPS (lower graphics or raise Steam FPS limit)"] })), renderConflicts(fgConflicts), busy && SP_JSX.jsx("div", { style: HINT_LINE, children: t("t.busy") }), fgNeedsRestart && (SP_JSX.jsxs("div", { style: AMBER_PILL, children: ["\u21BB ", nx.fg ? t("npu_extra.fg.restartOn") : t("npu_extra.fg.restartOff")] }))] }));
    };
    // ---- Tab 3: System ----
    const renderSystemTab = () => {
        const svc = s3?.npu?.service;
        let npuLabel = "● 就绪";
        let npuColor = DOT_GREEN;
        if (svc?.unit_state === "failed" && !svc.running) {
            npuLabel = "● 服务出错";
            npuColor = DOT_AMBER;
        }
        else if (svc?.installed === false) {
            npuLabel = "● 未安装";
            npuColor = DOT_MUTED;
        }
        else if (ready && nx && !nx.sr_ready && !nx.fg_ready && svc?.running === false) {
            npuLabel = "● 不可用";
            npuColor = DOT_AMBER;
        }
        return (SP_JSX.jsxs(DFL.Focusable, { style: { display: "flex", flexDirection: "column", gap: 8 }, "flow-children": "column", children: [SP_JSX.jsxs("div", { style: { ...CARD, display: "flex", flexDirection: "column", gap: 5, fontSize: 12 }, children: [SP_JSX.jsxs("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" }, children: [SP_JSX.jsx("span", { style: { color: "#94a3b8" }, children: "NPU" }), SP_JSX.jsx("span", { style: { color: npuColor, fontWeight: 600 }, children: npuLabel })] }), SP_JSX.jsxs("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" }, children: [SP_JSX.jsx("span", { style: { color: "#94a3b8" }, children: "Version" }), SP_JSX.jsx("span", { style: { color: "#e2e8f0", fontFamily: "monospace" }, children: up.st?.current ?? VERSION })] })] }), ready && game && gs && (SP_JSX.jsx(ReportBox, { game: game, rp: gs.report, onDone: () => { refresh().catch(() => undefined); } }))] }));
    };
    const [cnEx, setCnEx] = SP_REACT.useState(null);
    const [cnBusy, setCnBusy] = SP_REACT.useState("");
    const [cnExMsg, setCnExMsg] = SP_REACT.useState("");
    const [cnPkgMsg, setCnPkgMsg] = SP_REACT.useState("");
    const [cnUpdAutoOn, setCnUpdAutoOn] = SP_REACT.useState(true);
    const [cnPkg, setCnPkg] = SP_REACT.useState(null);
    const [cnChipOpen, setCnChipOpen] = SP_REACT.useState(false);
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
    }, [game && game.appid, gs]);
    const cnRefreshPkg = async () => { try { const r = await cnPkgStatus(); if (r && r.ok) setCnPkg(r); } catch (e) {} };
    SP_REACT.useEffect(() => { cnRefreshPkg(); }, []);
    // 每天最多查一次新版；有新版直接弹通知，不再占面板位置
    SP_REACT.useEffect(() => {
        (async () => {
            try {
                const KEY = "vela-cn-upd-checked-at";
                const now = Date.now();
                const last = Number(window.localStorage.getItem(KEY) || 0);
                if (now - last < 24 * 3600 * 1000) return;
                const r = await cnUpdCheck();
                if (!r || !r.ok) return;
                window.localStorage.setItem(KEY, String(now));
                if (r.has_update) {
                    toaster.toast({
                        title: "Vela 中文版有新版本",
                        body: "v" + r.latest + " 可用（wann1216/vela-npu）",
                        duration: 8000
                    });
                }
            } catch (e) { /* 通知失败不影响使用 */ }
        })();
    }, []);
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
    // ---- 处理器预设（v3）：四方块选模板 + 一个「套用模板」按钮 ----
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
    const renderCnExclude = () => (SP_JSX.jsx(DFL.PanelSectionRow, {
        children: SP_JSX.jsx("div", { style: { marginTop: 7, marginBottom: 7 }, children: SP_JSX.jsx(VelaToggleRow, {
            label: "从 Vela 排除此游戏",
            description: "不加载超分与帧生成，下次启动生效",
            checked: cnIsExcluded,
            disabled: !game?.appid,
            busy: cnBusy === "ex",
            onChange: async (v) => {
                if (!game?.appid) { setCnExMsg("先打开一个游戏的页面"); return; }
                setCnBusy("ex");
                try {
                    const r = await cnExcludedSet(String(game.appid), !!v);
                    if (r && r.ok) { setCnEx(r.list || []); setCnExMsg(r.note || ""); }
                    else setCnExMsg("操作失败： " + (r && r.error || "未知错误"));
                } catch (e) { setCnExMsg("操作失败：" + String(e)); }
                finally { setCnBusy(""); }
            }
        }) })
    }));
    const renderCnExtras = () => {
        const tot = cnPkg ? cnPkg.total : 5;
        const got = cnPkg ? cnPkg.installed : 0;
        const done = !!(cnPkg && cnPkg.complete);
        const left = Math.max(0, tot - got);
        return (SP_JSX.jsx(DFL.PanelSectionRow, {
        children: SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 6, marginTop: 11 }, children: [
            SP_JSX.jsxs("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "baseline" }, children: [
                SP_JSX.jsx("div", { style: { fontSize: 12, fontWeight: 700, color: "#fff" }, children: "系统文件（NPU 模型）" }),
                SP_JSX.jsx("div", { style: { fontSize: 10.5, color: done ? "#4ade80" : "#fcd34d" }, children: cnPkg ? (got + "/" + tot) : "…" })
            ] }),
            SP_JSX.jsx("div", { style: { fontSize: 10.5, lineHeight: 1.5, color: "#94a3b8" }, children:
                (cnPkg && cnPkg.npu_alive ? "NPU 运行中 · " : "NPU 未运行 · ") + (cnPkg?.pkg || "") +
                     (cnPkg && !cnPkg.can_upgrade ? " · 缺 dsp 分区，无法升级" : "") +
                     (done ? " · 全部已安装" : " · 还差 " + left + " 项") }),
            SP_JSX.jsx(VelaBtn, {
                variant: "tile", busy: cnBusy === "npu", disabled: done,
                onClick: async () => {
                    if (done) return;
                    setCnBusy("npu"); setCnPkgMsg("正在安装系统文件包…");
                    try {
                        const r = await cnNpuInstall();
                        setCnPkgMsg(r && r.ok ? (r.note || "安装已开始") : ("失败： " + (r && r.error || "未知错误")));
                        await cnRefreshPkg();
                    } catch (e) { setCnPkgMsg("失败：" + String(e)); }
                    finally { setCnBusy(""); }
                },
                children: [SP_JSX.jsx("div", { style: { fontSize: 12.5, fontWeight: 700, color: done ? "#64748b" : "#fff" }, children: done ? "已全部安装" : (left >= tot ? "安装系统文件包" : "更新剩下的 " + left + " 项") }),
                           SP_JSX.jsx("div", { style: { fontSize: 10.5, color: done ? "#475569" : "#94a3b8" }, children: done ? "无需操作（按钮变灰属正常）" : "从 GitHub 获取（经国内镜像，约 145MB）" })]
            }),
            cnPkgMsg ? SP_JSX.jsx("div", { style: { fontSize: 10.5, color: "#cbd5e1" }, children: cnPkgMsg }) : null
        ] })
    })); };
    const renderCnUpdate = () => (SP_JSX.jsx(DFL.PanelSectionRow, {
        children: SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 6, marginTop: 12 }, children: [
            SP_JSX.jsx(VelaToggleRow, {
                label: "自动检查更新",
                description: "每天最多查一次 · 指向 wann1216/vela-npu 的 Release",
                checked: cnUpdAutoOn,
                onChange: async (v) => {
                    setCnUpdAutoOn(!!v);
                    try { await cnUpdAuto(!!v); } catch (e) { /* 忽略 */ }
                }
            }),
            SP_JSX.jsxs("div", { style: { display: "flex", flexDirection: "column", gap: 3, opacity: 0.75 }, children: [
                SP_JSX.jsx("div", { style: { fontSize: 11, fontWeight: 700, color: "#cbd5e1" }, children: "Vela 中文版 v" + VERSION }),
                SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#94a3b8" }, children: "骁龙掌机按游戏超分：用 FSR 4（NPU）/ FSR 3 / SGSR 2 替代游戏自带的 DLSS / FSR，画面与帧数自己选。" }),
                SP_JSX.jsx("div", { style: { fontSize: 10, lineHeight: 1.5, color: "#64748b" }, children: "汉化与增补：wann1216/vela-npu · 上游：zrprod9-cmyk/vela（GPL-3.0）" })
            ] })
        ] })
    }));
    return (SP_JSX.jsxs(DFL.Focusable, { onButtonDown: onButtonDown, "flow-children": "column", style: { paddingBottom: 36 }, children: [SP_JSX.jsx("style", { children: VELA_CSS }), SP_JSX.jsxs(DFL.PanelSection, { children: [renderCnExclude(), renderCnChip(), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx("div", { style: { ...CARD, padding: "7px 9px", marginBottom: 6 }, children: !game ? (SP_JSX.jsx("div", { style: { fontSize: 12.5, fontWeight: 600, color: "#fff" }, children: "未打开游戏" })) : (SP_JSX.jsxs(SP_JSX.Fragment, { children: [SP_JSX.jsxs("div", { style: { display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }, children: [SP_JSX.jsx("div", { style: { fontSize: 12.5, fontWeight: 700, color: "#fff", ...ELLIPSIS }, children: game.name }), SP_JSX.jsxs("div", { style: { display: "flex", alignItems: "center", gap: 4, fontSize: 10.5, flexShrink: 0, color: needRestart ? "#fcd34d" : "#cbd5e1" }, children: [SP_JSX.jsx(TabDot, { color: ready ? headerDot : DOT_MUTED }), SP_JSX.jsx("span", { children: ready ? headerStatus : "加载中" })] })] }), ready && (SP_JSX.jsxs("div", { style: { display: "flex", flexWrap: "nowrap", alignItems: "center", gap: 5, marginTop: 5, overflow: "hidden" }, children: [SP_JSX.jsx(StatusPill, { text: srPillText, tone: srPillTone }), SP_JSX.jsx(StatusPill, { text: fgPillText, tone: fgPillTone })] }))] })) }) }), SP_JSX.jsx(DFL.PanelSectionRow, { children: SP_JSX.jsx(DFL.Focusable, { style: { display: "flex", gap: 5, marginBottom: 7 }, "flow-children": "row", children: TABS.map((tb) => {
                                const act = tab === tb.id;
                                let dotColor = null;
                                if (tb.id === "upscale" && srTabOn)
                                    dotColor = srNeedsRestart || kitNeedsRestart || status?.dot === YELLOW || status?.dot === RED ? DOT_AMBER : DOT_GREEN;
                                if (tb.id === "fg" && fgTabOn)
                                    dotColor = fgNeedsRestart ? DOT_AMBER : DOT_BLUE;
                                if (tb.id === "system" && sysBadge)
                                    dotColor = DOT_AMBER;
                                return (SP_JSX.jsxs(VelaBtn, { variant: "tab", active: act, preferredFocus: act, onClick: () => setTab(tb.id), style: { padding: "6px 6px", gap: 4 }, children: [SP_JSX.jsx("span", { style: ELLIPSIS, children: tb.label }), dotColor && SP_JSX.jsx(TabDot, { color: dotColor })] }, tb.id));
                            }) }) }), SP_JSX.jsx(DFL.PanelSectionRow, { children: tab === "upscale" ? renderUpscaleTab() : tab === "fg" ? renderFgTab() : renderSystemTab() }), renderCnExtras(), renderCnUpdate()] })] }));
}
var index = definePlugin(() => {
    const onPrompt = (p) => toaster.toast({ title: `${NAME} · ${appName(p?.appid ?? "")}`, body: t("rp.toast") });
    addEventListener("vela_report_prompt", onPrompt);
    return {
        name: NAME,
        titleView: SP_JSX.jsx("div", { className: DFL.staticClasses.Title, children: NAME }),
        content: SP_JSX.jsx(Content, {}),
        icon: SP_JSX.jsx(LuScanEye, {}),
        onDismount: () => removeEventListener("vela_report_prompt", onPrompt),
    };
});

export { index as default };
//# sourceMappingURL=index.js.map
