#!/bin/bash
# AGS 沙盒入口（lite 轻量模式）
# 只做工作区准备，然后前台运行 envd；不启动显示栈/浏览器。
# 由 AGS 工具启动命令调用：/bin/bash -lc /opt/sandbox/entrypoint-lite.sh
set -u

export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

log() { echo "[sandbox-lite] $*"; }

# 工作区准备：COS 挂载为空时从镜像模板播种；node_modules 软链到镜像内依赖
/opt/sandbox/prepare-workspace.sh

log "启动 envd"
exec /usr/bin/envd
