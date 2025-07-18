from DrissionPage import Chromium, ChromiumOptions
import time
import random
import os
from ddddocr import DdddOcr
import pandas as pd
import glob
import datetime


# 创建失败日志文件
if not os.path.exists('failed_downloads.log'):
    with open('failed_downloads.log', 'w', encoding='utf-8') as f:
        f.write('timestamp,industry,code,name,url,error\n')

# 初始化浏览器
co = ChromiumOptions().set_browser_path('C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe')

browser = Chromium(addr_or_opts=co)
down_page = browser.get_tab()
print("初始化成功")

# 获取data_for_url目录下所有csv文件
csv_files = glob.glob('failed_item.csv')
proceeded_file = pd.read_csv('proceeded_file.csv', header=None, encoding='utf-8')[1].tolist() if os.path.exists('proceeded_file.csv') else []

for csv_file in csv_files:
    # 从文件名获取industry
    

    
    # 读取csv文件(包含第一行)
    df = pd.read_csv(csv_file, header=None)
    
    for _, row in df.iterrows():
        try:
            code = str(row.iloc[7]).replace(" ","_").replace("/","_")
            industry = str(row.iloc[1])
            name = str(row.iloc[6]).replace(" ","_").replace("/","_").replace(":","_").replace("\n","").replace(",","")
            turl = str(row.iloc[0])
            if f'{code}' in proceeded_file:
                print(f"已处理: {industry} {code} {name}")
                continue
            if f'{industry}_{code}_{name}.pdf' in os.listdir(f'pdf/{industry}'):
                print(f"文件已存在: {industry}_{code}_{name}.pdf")
                with open('proceeded_file.csv','a', encoding='utf-8') as f:
                    f.write(f'{industry},{code},{name},{turl},"下载成功"\n')

                continue

            down_page = browser.get_tab()  
            down_page.get(turl)
            
            try:
                # 对验证码进行截图
                captcha_ele = down_page.ele('@id=validate-code',timeout=2)
                try_count = 1
                captcha_base = 'd:/code/hangye_standard/captchas'  # 验证码截图保存路径
                if not os.path.exists(captcha_base):
                    os.makedirs(captcha_base)
                captcha_image = captcha_ele.get_screenshot(path=f'{captcha_base}/{industry}', name=f'{industry}_{code}_retry{try_count}_', as_bytes='png')
            except Exception as e:
                try:
                    if '不公开' in down_page.html:
                        failed_reason = down_page.ele('@class=tip').text
                        with open('failed_downloads.log', 'a', encoding='utf-8') as f:
                            f.write(f'{failed_reason.replace("\n","")}\n')
                        with open('proceeded_file.csv','a', encoding='utf-8') as f:
                            f.write(f'{industry},{code},{name},{turl},"{failed_reason.replace("\n","")}"\n')
                        print(f"下载失败: {failed_reason.replace('\n','')}\n")
                        continue
                    

                except Exception as e2:
                    with open('proceeded_file.csv','a', encoding='utf-8') as f:
                        f.write(f'{industry},{code},{name},{turl},"{e2}"\n')
                    print(f"下载失败: {e2.replace('\n','')}\n")

            # 使用ddddocr生成验证结果
            ocr = DdddOcr()
            result = ocr.classification(captcha_image)

            # 获取输入框元素
            input_ele = down_page.ele('@id=captcha-input')
            input_ele.input(result, clear=True)

            # 获取"下载标准"按钮
            download_button = down_page.ele('@id=download-btn')
            pdf_base = 'd:/code/hangye_standard/pdf'  # 明确指定PDF保存路径
            if not os.path.exists(f'{pdf_base}/{industry}'):
                os.makedirs(f'{pdf_base}/{industry}')
            download_button.click.to_download(save_path=f'{pdf_base}/{industry}', rename=f"{industry}_{code}_{name}.pdf")
            
            try:
                down_page.wait.download_begin()
            except Exception as e:
                # 捕获下载超时异常
                if "timeout" in str(e).lower():
                    print(f"下载超时: {industry} {code} {name}")
                    with open('proceeded_file.csv','a', encoding='utf-8') as f:
                        f.write(f'{industry},{code},{name},{turl},"下载超时"\n')
                    raise Exception(f"下载超时: {str(e)}")
                else:
                    raise
            
            time.sleep(random.uniform(0.1, 1))  # 增加延迟避免频繁请求
            
        except Exception as e:
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            with open('failed_downloads.log', 'a', encoding='utf-8') as f:
                f.write(f'{timestamp},{industry},{code},{name},{turl},"{str(e)}"\n')
            with open('proceeded_file.csv','a', encoding='utf-8') as f:
                f.write(f'{industry},{code},{name},{turl},f"下载失败{str(e)}"\n')
            print(f"下载失败: {industry} {code} {name} - {str(e)}")
            continue
        
        with open('proceeded_file.csv','a', encoding='utf-8') as f:
            f.write(f'{industry},{code},{name},{turl},"下载成功"\n')
        print(f"下载成功: {industry} {code} {name}")
        # 随机延迟防止被封
        time.sleep(random.uniform(0.1, 0.5))
