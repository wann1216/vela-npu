#!/bin/sh
# verify.sh — 验收一份 Vela 插件目录是否等于「现在的样子」
#
# 用法：
#   ./verify.sh <插件目录>                 # 语法 + 16 项标记 + 幂等
#   ./verify.sh <插件目录> --baseline      # 再加上与 baseline/ 逐字节比对
#   ./verify.sh <插件目录> --no-baseline   # 只看语法与标记（apply.sh 内部用）
#
# 退出码 0 = 全过；1 = 有失败项（会逐条列出）。
set -u

PACK=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$PACK/.." && pwd)
L3="$ROOT/patches/vela_restore_patch.py"
BASE="$PACK/baseline"

QUIET=0; WANT_BASE=0
for a in "$@"; do
  case "$a" in
    --baseline) WANT_BASE=1 ;;
    --no-baseline) WANT_BASE=0 ;;
    --quiet) QUIET=1 ;;
  esac
done
[ $# -ge 1 ] || { sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 1; }
PLUG=$1
[ -d "$PLUG" ] || { echo "目录不存在：$PLUG" >&2; exit 1; }

FAIL=0
pass() { [ "$QUIET" = 1 ] || printf '  \033[32m✓\033[0m %s\n' "$*"; }
fail() { FAIL=$((FAIL+1)); printf '  \033[31m✗\033[0m %s\n' "$*"; }

# expect <文件> <模式> <比较符 ge|eq|le> <数值> <说明>
expect() {
  f="$1"; pat="$2"; op="$3"; want="$4"; desc="$5"
  [ -f "$PLUG/$f" ] || { fail "$f 不存在（$desc）"; return; }
  got=$(grep -cF -- "$pat" "$PLUG/$f" 2>/dev/null || true)
  got=${got:-0}
  ok=0
  case "$op" in
    ge) [ "$got" -ge "$want" ] && ok=1 ;;
    eq) [ "$got" -eq "$want" ] && ok=1 ;;
    le) [ "$got" -le "$want" ] && ok=1 ;;
  esac
  if [ "$ok" = 1 ]; then pass "$desc（$f: $got）"; else fail "$desc —— $f 里 '$pat' 计数 $got，期望 $op $want"; fi
}

echo "== 目录：$PLUG"

echo "-- 文件完整性"
for f in main.py dist/index.js plugin.json package.json; do
  [ -f "$PLUG/$f" ] && pass "$f" || fail "$f 缺失"
done

echo "-- 语法"
# 用 compile() 而不是 py_compile：不落 __pycache__，免得在插件目录里留垃圾
if python3 -c "import sys;compile(open(sys.argv[1],encoding='utf-8').read(),sys.argv[1],'exec')" "$PLUG/main.py" 2>/tmp/vela-py.txt; then
  pass "main.py 语法"
else
  fail "main.py 语法：$(head -2 /tmp/vela-py.txt)"
fi
if command -v node >/dev/null 2>&1; then
  cp "$PLUG/dist/index.js" /tmp/vela-verify.mjs 2>/dev/null
  if node --check /tmp/vela-verify.mjs >/dev/null 2>&1; then pass "index.js 语法（node）"; else fail "index.js 语法（node）"; fi
  rm -f /tmp/vela-verify.mjs
else
  [ "$QUIET" = 1 ] || printf '  \033[33m-\033[0m 本机无 node，跳过 index.js 语法检查（掌机上也没有，需回本机查）\n'
fi
if python3 -c "import json,sys;d=json.load(open(sys.argv[1]));assert d.get('name')=='Vela'" "$PLUG/plugin.json" 2>/dev/null; then
  pass "plugin.json: name == Vela"
else
  fail "plugin.json: name 必须是 Vela（loader 按它路由 callable）"
fi

echo "-- 后端 5 项（main.py）"
expect main.py 'CN_NPU_URLS'                      ge 1 "镜像列表存在"
expect main.py 'ghfast.top' ge 1 "镜像用最快 ghfast.top"
expect main.py 'gh-proxy.com/' eq 0 "死链 gh-proxy.com 已移除"
expect main.py 'getraw()'                         eq 1 "断点续传函数 getraw()"
expect main.py 'def cn_chip_pref('                ge 2 "cn_chip_pref 同步函数（+async 包装共 2）"
expect main.py 'async def cn_chip_pref('          eq 1 "cn_chip_pref callable"
expect main.py '_cn_preset_win'                   ge 2 "预设分辨率豁免 window_fix（定义+调用）"
expect main.py 'CN_REPO = "wann1216/vela-npu"'    eq 1 "更新通道指 vela-npu"

echo "-- 前端 11 项（dist/index.js）"
expect dist/index.js '_cnUnwrap'                  ge 8 "返回值解包 _cnUnwrap"
expect dist/index.js 'cnUpdApply'                 ge 1 "更新调用走解包"
expect dist/index.js 'vela-disabled'              ge 2 "禁用按钮 CSS + class"
expect dist/index.js '无需操作（按钮变灰属正常）'  eq 1 "齐全说明文案"
expect dist/index.js 'jsx(UpdateSection'          eq 0 "上游更新区块已摘掉（调用处 0）"
expect dist/index.js 'renderCnExclude'            ge 2 "排除开关（定义+挂载）"
expect dist/index.js 'cn_chip_pref'               ge 1 "预设 callable"
expect dist/index.js 'cnChipSel'                  ge 2 "预设选中态"
expect dist/index.js 'cnChipAutoDone'             ge 2 "新游戏自动套用标记"
expect dist/index.js 'CN_CHIPS'                   ge 1 "四档模板表"
expect dist/index.js '套用模板'                   ge 3 "「套用模板」按钮"

echo "-- 幂等（在副本上重跑 L3，应 16 个 skip、0 个 ok）"
TMP=$(mktemp -d)
# 只拷 L3 会改的 4 个文件：整目录含 assets/（几百 MB），拷到 /tmp 会写满
mkdir -p "$TMP/dist"
for f in main.py dist/index.js plugin.json package.json; do cp "$PLUG/$f" "$TMP/$f"; done
RUN=$(python3 "$L3" "$TMP" 2>&1 || true)
SKIP=$(printf '%s\n' "$RUN" | grep -c '\[skip\]' || true)
OKED=$(printf '%s\n' "$RUN" | grep -c '\[ok\]' || true)
if [ "$SKIP" = 16 ] && [ "$OKED" = 0 ]; then pass "幂等：16 skip / 0 ok"
else fail "幂等性：skip=$SKIP ok=$OKED（期望 16/0）—— 补丁会重复插入，见 PITFALLS #2/#3"; fi
rm -rf "$TMP"

if [ "$WANT_BASE" = 1 ]; then
  echo "-- 与 baseline 逐字节比对"
  if [ ! -f "$BASE/MANIFEST.sha256" ]; then
    fail "缺少 $BASE/MANIFEST.sha256"
  else
    while IFS= read -r line; do
      [ -n "$line" ] || continue
      case "$line" in \#*) continue ;; esac
      want=$(printf '%s' "$line" | cut -d' ' -f1)
      f=$(printf '%s' "$line" | sed 's/^[0-9a-f]\{64\}  //')
      if [ ! -f "$PLUG/$f" ]; then fail "$f 缺失"; continue; fi
      got=$(sha256sum "$PLUG/$f" | cut -d' ' -f1)
      if [ "$got" = "$want" ]; then pass "$f IDENTICAL"; else fail "$f DIFFERS（diff $BASE/$f $PLUG/$f 看差异）"; fi
    done < "$BASE/MANIFEST.sha256"
  fi
fi

echo
if [ "$FAIL" = 0 ]; then
  echo "ALL PASS"
  exit 0
else
  echo "FAILED：$FAIL 项"
  exit 1
fi
