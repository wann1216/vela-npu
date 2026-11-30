#!/bin/bash
# 回滚：删掉本包装的系统件（插件请在 Decky 里卸载）
set -euo pipefail
rm -f /etc/systemd/system/vela-npu-boot.service
rm -f /etc/systemd/system/vela-npu.service.d/zz-vela-npu-thread2.conf
rm -rf /var/lib/vela-npu-fix
systemctl daemon-reload
systemctl restart vela-npu.service || true
echo "已回滚到 sysext 自带的守护进程与默认线程数"
