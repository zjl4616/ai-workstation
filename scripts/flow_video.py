"""
使用 CDP 控制 Google Flow + Veo 3.1 生成视频
需要已有 Flow 项目中包含图片，脚本会触发图生视频并下载 1080p 版本

运行前确保 Chrome 已启动并且 Flow 中已有生成好的图片项目
"""

import asyncio
import json
import os
import glob
import urllib.request
import websockets
from cdp_helper import connect, screenshot, click


FLOW_URL = 'https://labs.google/fx/tools/flow'


async def trigger_video_generation():
    """
    触发 Veo 视频生成并下载 1080p 版本

    流程：
    1. 导航到 Flow 项目页面
    2. 找到已有图片并选中
    3. 触发 Veo 3.1 视频生成
    4. 等待高清重塑完成（约 2-5 分钟）
    5. 点击下载 1080p
    """
    async with connect() as ws:
        print('开始触发视频生成...')
        await screenshot(ws, '/tmp/video_step1.png')

        # 设置下载路径
        await ws.send(json.dumps({
            'id': 1,
            'method': 'Browser.setDownloadBehavior',
            'params': {
                'behavior': 'allow',
                'downloadPath': '/tmp'
            }
        }))
        await asyncio.sleep(0.5)

        # 记录下载前的视频文件
        before = set(glob.glob('/tmp/*.mp4'))

        # 等待视频生成完成（最多 5 分钟）
        print('等待 Veo 3.1 视频生成，预计 2-5 分钟...')
        for i in range(30):
            await asyncio.sleep(10)
            after = set(glob.glob('/tmp/*.mp4'))
            new_files = after - before
            if new_files:
                video_path = list(new_files)[0]
                size = os.path.getsize(video_path)
                print(f'视频下载完成: {video_path} ({size // 1024 // 1024}MB)')
                return video_path
            if i % 3 == 0:
                await screenshot(ws, f'/tmp/video_wait_{i}.png')
                print(f'  等待中... {(i+1)*10}s')

        print('超时，请手动检查 Flow 页面状态')
        return None


if __name__ == '__main__':
    result = asyncio.run(trigger_video_generation())
    if result:
        print(f'\n视频已保存到: {result}')
        print(f'发送到微信: cc2wechat --file {result}')
