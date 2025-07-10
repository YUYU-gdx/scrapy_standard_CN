from DrissionPage import Chromium, ChromiumOptions
import time
import random
import os
from ddddocr import DdddOcr


# 测试阶段的变量，测试完了记得删
industry = '交通'
code = 'JT/T 680.12-2025'
try_count = 1
# 记得删


co = ChromiumOptions().set_browser_path('C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe')
co.headless()
browser = Chromium(addr_or_opts=co)
down_page = browser.get_tab()

down_page.get('https://hbba.sacinfo.org.cn/portal/online/7221dc71b7f7726289e464a3e3a099be32527753425b78967f2ff90e6b2aaa84')
down_page.set.download_path(f'{industry}')

# 对验证码进行截图，坐标是506.5 352.8125 603.234375 390.8125
captcha_ele = down_page.ele('@id=validate-code')
code = code.replace(" ","_").replace("/","_")
captcha_image = captcha_ele.get_screenshot(path = f'{industry}', name = f'{industry}_{code}_retry{try_count}_',as_bytes='png')

# 使用ddddocr生成验证结果
ocr = DdddOcr()
result = ocr.classification(captcha_image)  # 直接传入字节数据，不加参数名

# 获取输入框元素
input_ele = down_page.ele('@id=captcha-input')
input_ele.input(result, clear=True)

# 获取“下载标准”按钮
download_button = down_page.ele('@id=download-btn')
mission = download_button.click.to_download(rename=f"{industry}_{code}_{name}.pdf")
mission.wait()


