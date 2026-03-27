"""
使用 CDP 控制 Google Flow 生成图片
运行前确保 Chrome 已启动并登录 Google 账号（labs.google/fx/tools/flow）

用法：
    python3 flow_image.py --prompt "your image prompt here" --output /tmp/output.jpg
"""

import asyncio
import json
import base64
import argparse
import urllib.request
import websockets
from cdp_helper import connect, navigate, screenshot, click, eval_js, download_image_via_fetch


FLOW_URL = 'https://labs.google/fx/tools/flow'


async def get_generated_image_urls(ws):
    """获取页面上 Flow 已生成的图片 URL"""
    urls_json = await eval_js(ws, '''
    (function() {
        var imgs = Array.from(document.querySelectorAll("img"))
            .map(i => i.src)
            .filter(s => s && s.includes("labs.google") && s.includes("trpc"));
        return JSON.stringify(imgs);
    })()
    ''', cmd_id=55)
    if urls_json:
        return json.loads(urls_json)
    return []


async def generate_image(prompt: str, output_path: str):
    """
    在 Google Flow 中生成图片

    1. 导航到 Flow
    2. 新建项目
    3. 输入 prompt
    4. 等待生成
    5. 下载图片到 output_path
    """
    async with connect() as ws:
        print(f'已连接 Chrome，开始生成图片...')
        print(f'Prompt: {prompt}')

        await navigate(ws, FLOW_URL, wait=5)
        await screenshot(ws, '/tmp/flow_step1.png')

        # 点击新建项目
        await click(ws, 519, 423)
        print('点击新建项目...')
        await asyncio.sleep(3)

        # 输入 prompt（通过 JS 注入到 textarea）
        inject = f'''
        (function() {{
            var ta = document.querySelector("textarea");
            if (!ta) return "no textarea";
            var nativeSet = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, "value").set;
            nativeSet.call(ta, {json.dumps(prompt)});
            ta.dispatchEvent(new Event("input", {{bubbles: true}}));
            return "ok";
        }})()
        '''
        result = await eval_js(ws, inject, cmd_id=30)
        print(f'注入 prompt: {result}')
        await asyncio.sleep(0.5)

        # 点击生成按钮（通常是发送按钮）
        await click(ws, 707, 485)
        await asyncio.sleep(1)
        await screenshot(ws, '/tmp/flow_step2.png')

        # 等待生成（最多 60 秒）
        print('等待图片生成...')
        for i in range(12):
            await asyncio.sleep(5)
            urls = await get_generated_image_urls(ws)
            if urls:
                print(f'检测到 {len(urls)} 张图片')
                break
            print(f'  等待中... {(i+1)*5}s')

        urls = await get_generated_image_urls(ws)
        if not urls:
            await screenshot(ws, '/tmp/flow_failed.png')
            print('未检测到生成的图片，请查看 /tmp/flow_failed.png')
            return False

        # 下载第一张图片
        success = await download_image_via_fetch(ws, urls[0], output_path)
        if success:
            print(f'图片生成成功: {output_path}')
        return success


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='使用 Google Flow 生成图片')
    parser.add_argument('--prompt', default='a beautiful landscape, photorealistic', help='图片描述')
    parser.add_argument('--output', default='/tmp/flow_output.jpg', help='输出路径')
    args = parser.parse_args()

    asyncio.run(generate_image(args.prompt, args.output))
