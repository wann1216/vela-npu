#!/bin/bash
# 一键安装：系统件 + 插件。需要 root（或用 sudo 跑）。
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

echo "== 0. 前置检查"
[ "$(uname -m)" = "aarch64" ] || { echo "不是 aarch64，停"; exit 1; }
[ -d /usr/lib64/vela-npu ] || { echo "缺 armada-vela-npu 系统扩展，先升级系统"; exit 1; }
systemctl is-active --quiet plugin_loader || { echo "Decky(plugin_loader) 没在跑，先装 Decky"; exit 1; }

echo "== 1. 系统件"
install -Dm755 system/npu-fix/fsr4npud-t8 /var/lib/vela-npu-fix/fsr4npud-t8
install -Dm644 system/systemd/vela-npu-boot.service /etc/systemd/system/vela-npu-boot.service
install -Dm644 system/systemd/zz-vela-npu-thread2.conf /etc/systemd/system/vela-npu.service.d/zz-vela-npu-thread2.conf
systemctl daemon-reload
systemctl enable --now vela-npu-boot.service
systemctl restart vela-npu.service

echo "== 2. 插件"
PLUGDIR=""
for d in /home/*/homebrew/plugins; do [ -d "$d" ] && PLUGDIR="$d" && break; done
[ -n "$PLUGDIR" ] || { echo "找不到 Decky 插件目录"; exit 1; }
TMP=$(mktemp -d)
python3 - "$TMP" <<'PY'
import glob, sys, zipfile
z = glob.glob("plugin/Vela-*.zip")[0]
zipfile.ZipFile(z).extractall(sys.argv[1])
print("unpacked", z)
PY
rm -rf "$PLUGDIR/upscale.old-$(date +%s)" 2>/dev/null || true
[ -d "$PLUGDIR/upscale" ] && mv "$PLUGDIR/upscale" "$PLUGDIR/upscale.old-$(date +%s)"
cp -a "$TMP/upscale" "$PLUGDIR/upscale"
chown -R root:root "$PLUGDIR/upscale/plugin.json" 2>/dev/null || true
rm -rf "$TMP"
systemctl restart plugin_loader
sleep 8

echo "== 3. 验证"
systemctl is-active plugin_loader
journalctl -u plugin_loader -n 200 --no-pager | grep -i bootstrap | tail -3 || true
journalctl -u plugin_loader -n 200 --no-pager | grep "Vela ready" | tail -1 || echo "没看到 Vela ready，请查 journalctl -u plugin_loader"
echo "完成"
