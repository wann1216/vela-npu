#!/bin/sh
# apply.sh — 把上游原版 Vela 改成「现在的样子」：L2 中文层 + L3 本机定制层
#
# 用法：
#   ./apply.sh <原版目录> <输出目录>            # 情况 A：上游 0.15.7
#   ./apply.sh <原版目录> <输出目录> --l3-only  # 情况 B：已自行移植 L2（或输入就是 cn 版）
#
# 原版目录可以是解压根（内含 upscale/）或插件根（直接含 main.py）。
# 不会修改输入目录；输出目录已存在则拒绝执行（避免在残骸上续打，见 PITFALLS #12）。
set -eu

PACK=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$PACK/.." && pwd)
L2="$ROOT/patches/upstream-0.15.7-to-cn2"
L3="$ROOT/patches/vela_restore_patch.py"

die() { echo "错误：$*" >&2; exit 1; }

[ $# -ge 2 ] || { sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 1; }
SRC=$1; OUT=$2; MODE=${3:-}

[ -d "$SRC" ] || die "输入目录不存在：$SRC"
[ -e "$OUT" ] && die "输出目录已存在：$OUT（换个名字，或先 rm -rf）"
[ -f "$L3" ] || die "找不到 L3 脚本：$L3"

# --- 定位插件根 ---
if [ -f "$SRC/main.py" ]; then SUB=""; else SUB="/upscale"; fi
[ -f "$SRC$SUB/main.py" ] || die "输入目录里找不到 main.py（试过 $SRC 和 $SRC/upscale）"

VER=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$SRC$SUB/package.json" 2>/dev/null || echo "unknown")
echo "输入：$SRC$SUB"
echo "版本：$VER"
echo

cp -r "$SRC" "$OUT"
PLUG="$OUT$SUB"

# --- L2 ---
if [ "$MODE" = "--l3-only" ]; then
  echo "[L2] 跳过（--l3-only）"
else
  case "$VER" in
    0.15.7*)
      echo "[L2] 打 4 个中文层补丁"
      [ -d "$L2" ] || die "找不到 L2 目录：$L2"
      cd "$OUT"
      for p in "$L2"/*.patch; do
        n=$(basename "$p")
        if patch -p1 --dry-run -s < "$p" >/dev/null 2>&1; then
          patch -p1 -s < "$p" && echo "       $n  OK"
        else
          echo "       $n  FAIL —— hunk 漂移，先检查版本与目录层级：" >&2
          patch -p1 --dry-run < "$p" 2>&1 | head -6 >&2
          exit 1
        fi
      done
      cd - >/dev/null
      ;;
    *)
      die "版本是 $VER，不是 0.15.7 —— L2 的 4 个 diff 会漂移。
       先按 ../UPGRADE-TEMPLATE.md 把中文层搬到新版，再用 --l3-only 跑本脚本。"
      ;;
  esac
fi
echo

# --- L3 ---
echo "[L3] 打 16 处本机定制"
python3 "$L3" "$PLUG" || die "L3 失败（见上面的 [FAIL] 项）"
echo

# --- 静态校验 ---
echo "[静态] 复查"
"$PACK/verify.sh" "$PLUG" --no-baseline --quiet || die "静态校验未通过"
echo
echo "完成。下一步："
echo "  $PACK/verify.sh $PLUG --baseline     # 与目标状态逐字节比对（情况 A 必做）"
