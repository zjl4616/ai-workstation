# AI 工作站 - CDP 自动化方案

用 Chrome DevTools Protocol（CDP）把服务器改造成 24 小时不停的 AI 工作站。

支持：自动生图、生视频、发微信、抓取网页数据，几乎零 Token 消耗。

## 核心思路

```
数据抓取 → 确定性脚本（零成本）
内容理解 → 调一次 AI（值得花钱）
执行操作 → 确定性脚本（零成本）
```

## 环境准备

### 1. 启动 Chrome 调试模式

```bash
google-chrome \
  --remote-debugging-port=9222 \
  --no-sandbox \
  --headless \
  --user-data-dir=/path/to/your/chrome-profile
```

提前在这个 Chrome 里登录好你需要的网站（Google、微信等），脚本直接复用登录状态。

也可以用 `scripts/start_chrome.sh`：

```bash
bash scripts/start_chrome.sh
```

### 2. 安装依赖

```bash
pip install websockets pillow requests
```

## 脚本说明

| 脚本 | 功能 |
|------|------|
| `scripts/cdp_helper.py` | CDP 基础工具函数（截图、点击、执行 JS、下载图片）|
| `scripts/flow_image.py` | 调用 Google Flow 生成图片并保存到本地 |
| `scripts/flow_video.py` | 触发 Veo 3.1 生成视频并下载 1080p 版本 |
| `scripts/start_chrome.sh` | 启动 Chrome 调试进程 |

## 快速使用

```bash
# 生成图片
python3 scripts/flow_image.py --prompt "a cyberpunk eagle soaring over neon city"

# 生成视频（基于已有图片）
python3 scripts/flow_video.py
```

## 相关项目

- [OpenCLI](https://github.com/jackwener/opencli) - 把任何网站变成命令行工具，同样基于 CDP，7800+ Stars

## License

MIT
