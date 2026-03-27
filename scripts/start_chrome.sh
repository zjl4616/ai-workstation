#!/bin/bash
# 启动 Chrome 调试进程
# 使用前修改 PROFILE_DIR 为你的 Chrome profile 路径

PROFILE_DIR="${CHROME_PROFILE:-/root/.config/chrome-debug}"
DEBUG_PORT="${CDP_PORT:-9222}"
DISPLAY="${DISPLAY:-:1}"

echo "启动 Chrome..."
echo "  调试端口: $DEBUG_PORT"
echo "  Profile: $PROFILE_DIR"

export DISPLAY=$DISPLAY

google-chrome \
  --remote-debugging-port=$DEBUG_PORT \
  --no-sandbox \
  --disable-dev-shm-usage \
  --user-data-dir="$PROFILE_DIR" \
  --no-first-run \
  --no-default-browser-check \
  about:blank &

sleep 3

# 验证启动成功
if curl -s "http://localhost:$DEBUG_PORT/json/version" > /dev/null 2>&1; then
    echo "Chrome 启动成功，调试端口 $DEBUG_PORT 已就绪"
else
    echo "Chrome 启动失败，请检查 DISPLAY 环境变量"
    exit 1
fi
