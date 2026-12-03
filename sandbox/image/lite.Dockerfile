# AI 游戏平台 · AGS 沙盒镜像（lite 轻量模式）
#
# 只提供 agent 工作所需的最小环境：envd + Node 24 + Python3 + 游戏模板依赖 + Phaser 技能库。
# Python3 是 deepagents 的 skills/文件操作依赖（ls/read/write/glob 等），必须保留；
# 不安装浏览器 / Xvfb / VNC / Playwright。
# 预览由用户浏览器直连游戏端口（3000）。
#
# 构建由 GitHub Actions 完成并推 Docker Hub（见 .github/workflows/ci.yml）：
#   docker.io/<DOCKERHUB_USERNAME>/ai-game-platform-sandbox-lite:sha-<commit>
# 本地构建（必须 linux/amd64；上下文为 sandbox/ 目录）：
#   cd sandbox && docker build -f image/lite.Dockerfile --platform=linux/amd64 \
#     -t <DOCKERHUB_USERNAME>/ai-game-platform-sandbox-lite:local .
FROM node:24-bookworm-slim

# AGS 管理守护进程（官方镜像仅提供 /usr/bin/envd 二进制）
COPY --from=ccr.ccs.tencentyun.com/ags-image/envd:v0.5.14 --chmod=755 /usr/bin/envd /usr/bin/envd

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

# 基础工具：游戏服务保活/健康检查（curl）、agent shell（git/less/ps）与工作区播种（tar）；
# python3 供 deepagents 的 skills 列举和文件读写命令使用。
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less procps psmisc tar unzip xz-utils python3 \
 && rm -rf /var/lib/apt/lists/*

# 游戏模板 + 依赖（运行时由 entrypoint 播种工作区并软链 node_modules）
COPY game-template/ /opt/game-template/
RUN cd /opt/game-template \
 && npm config set registry https://mirrors.cloud.tencent.com/npm/ \
 && npm ci --no-audit --no-fund \
 && npm cache clean --force

# Phaser 技能库（agent 以 skills=[/opt/skills] 读取）
COPY assets/skills/ /opt/skills/

# 启动脚本 + 普通用户（envd 文件接口默认按 user 解析）
COPY image/entrypoint-lite.sh image/prepare-workspace.sh /opt/sandbox/
RUN chmod +x /opt/sandbox/entrypoint-lite.sh /opt/sandbox/prepare-workspace.sh \
 && useradd -m -s /bin/bash user \
 && mkdir -p /workspace/work /workspace/input \
 && chown -R user:user /home/user

EXPOSE 3000 49983

# AGS 工具启动命令：/bin/bash -lc /opt/sandbox/entrypoint-lite.sh（本地 docker run 亦同）
CMD ["/bin/bash", "-lc", "/opt/sandbox/entrypoint-lite.sh"]
