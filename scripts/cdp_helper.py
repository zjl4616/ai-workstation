"""
CDP（Chrome DevTools Protocol）基础工具函数
使用前确保 Chrome 已以 --remote-debugging-port=9222 启动
"""

import asyncio
import json
import base64
import urllib.request
import websockets


def get_tabs():
    """获取所有打开的 tab 列表"""
    with urllib.request.urlopen('http://localhost:9222/json') as r:
        return json.loads(r.read())


def get_ws_url(tab_index=0):
    """获取指定 tab 的 WebSocket 调试地址"""
    tabs = get_tabs()
    return tabs[tab_index]['webSocketDebuggerUrl']


async def send_cmd(ws, method, params=None, cmd_id=1):
    """发送 CDP 命令"""
    await ws.send(json.dumps({
        'id': cmd_id,
        'method': method,
        'params': params or {}
    }))


async def wait_result(ws, cmd_id):
    """等待指定 id 的命令返回结果"""
    while True:
        msg = json.loads(await ws.recv())
        if msg.get('id') == cmd_id:
            return msg.get('result', {})


async def screenshot(ws, path='/tmp/screenshot.png'):
    """截取当前页面截图"""
    await send_cmd(ws, 'Page.captureScreenshot', {'format': 'png'}, cmd_id=99)
    while True:
        msg = json.loads(await ws.recv())
        if msg.get('id') == 99:
            data = base64.b64decode(msg['result']['data'])
            with open(path, 'wb') as f:
                f.write(data)
            print(f'截图已保存: {path}')
            return path


async def navigate(ws, url, wait=3):
    """导航到指定 URL"""
    await send_cmd(ws, 'Page.navigate', {'url': url}, cmd_id=1)
    print(f'导航到: {url}')
    await asyncio.sleep(wait)


async def click(ws, x, y, cid=10):
    """在指定坐标点击"""
    for event_type in ['mousePressed', 'mouseReleased']:
        await send_cmd(ws, 'Input.dispatchMouseEvent', {
            'type': event_type,
            'x': x, 'y': y,
            'button': 'left',
            'clickCount': 1
        }, cid)
        cid += 1
    await asyncio.sleep(0.3)


async def type_text(ws, text, cid=20):
    """在当前焦点位置输入文字"""
    await send_cmd(ws, 'Input.dispatchKeyEvent', {
        'type': 'char',
        'text': text
    }, cid)


async def eval_js(ws, expression, cmd_id=50, await_promise=False, timeout=30000):
    """在页面中执行 JavaScript 并返回结果"""
    await send_cmd(ws, 'Runtime.evaluate', {
        'expression': expression,
        'awaitPromise': await_promise,
        'timeout': timeout
    }, cmd_id)
    while True:
        msg = json.loads(await ws.recv())
        if msg.get('id') == cmd_id:
            result = msg.get('result', {}).get('result', {})
            return result.get('value')


async def download_image_via_fetch(ws, url, out_path, cmd_id=60):
    """
    通过 Chrome 内部 fetch 下载图片（保留登录 cookie）
    适用于需要认证的图片 URL
    """
    expression = f'''
    (async function() {{
        const r = await fetch("{url}");
        const blob = await r.blob();
        return new Promise(resolve => {{
            const reader = new FileReader();
            reader.onload = () => resolve(reader.result);
            reader.readAsDataURL(blob);
        }});
    }})()
    '''
    await send_cmd(ws, 'Runtime.evaluate', {
        'expression': expression,
        'awaitPromise': True,
        'timeout': 30000
    }, cmd_id)
    while True:
        msg = json.loads(await ws.recv())
        if msg.get('id') == cmd_id:
            value = msg.get('result', {}).get('result', {}).get('value', '')
            if value and value.startswith('data:'):
                _, data = value.split(',', 1)
                with open(out_path, 'wb') as f:
                    f.write(base64.b64decode(data))
                print(f'图片已保存: {out_path}')
                return True
            return False


def connect(tab_index=0):
    """返回 websockets 连接上下文管理器"""
    ws_url = get_ws_url(tab_index)
    return websockets.connect(ws_url, max_size=50 * 1024 * 1024)
