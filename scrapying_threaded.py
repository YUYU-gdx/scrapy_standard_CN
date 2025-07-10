from turtle import down
from DrissionPage import Chromium, ChromiumOptions
import time
import random
import os
from ddddocr import DdddOcr
import pandas as pd
import glob
import datetime
import concurrent.futures
from concurrent.futures import ThreadPoolExecutor
import threading


# 创建失败日志文件
if not os.path.exists('failed_downloads.log'):
    with open('failed_downloads.log', 'w', encoding='utf-8') as f:
        f.write('timestamp,industry,code,name,url,error\n')



# 添加线程锁
log_lock = threading.Lock()
proceeded_lock = threading.Lock()


# 对行业进行处理
def process_industry(csv_file, browser):
    
    # 已经传入浏览器，对每一个线程都打开一个新的标签页对象
    industry = os.path.basename(csv_file).replace('cleaned_', '').replace('.csv', '')
    print(f"正在处理行业：{industry}")
    if not os.path.exists(f'pdf/{industry}'):
        os.makedirs(f'pdf/{industry}')
    
    df = pd.read_csv(csv_file, header=None)
    
    for _, row in df.iterrows():
        try:
            # 对每一个线程初始化：标签页、必要信息——code、name、turl

            code = str(row.iloc[7]).replace(" ","_").replace("/","_")
            name = str(row.iloc[6]).replace(" ","_").replace("/","_").replace(":","_").replace("\n","").replace(",","")
            turl = str(row.iloc[0])
            
            # 检验是否需要处理
            if f'{code}' in proceeded_file:
                print(f"已处理: {industry} {code} {name}")
                return 'proceeded'
            if f'{industry}_{code}_{name}.pdf' in os.listdir(f'pdf/{industry}'):
                print(f"文件已存在: {industry}_{code}_{name}.pdf")
                return 'exist'
            
            # 开始处理验证码
            try:
                down_page = browser.new_tab() 
                down_page.get(turl)
                # 找到验证码元素位置，对验证码进行截图
                captcha_ele = down_page.ele('@id=validate-code',timeout=2)
                try_count = 1
                captcha_image = captcha_ele.get_screenshot(path=f'{industry}', name=f'{industry}_{code}_retry{try_count}_', as_bytes='png')# 这里没有保存验证码，可以加上
            # 这个异常情况一般是找不到验证码，于是在处理异常的时候检查是不是因为网站本身没有资源
            except Exception as captcha_e:
                try:
                    # 检查是否是网站本身没有该资源——“不公开”，行业标准挺多这种情况
                    if '不公开' in down_page.html:
                        failed_reason = down_page.ele('@class=tip').text
                        with log_lock:
                            with open('failed_downloads.log', 'a+', encoding='utf-8') as f:
                                f.write(f'{failed_reason.replace("\n","")}\n')
                        with proceeded_lock:
                            with open('proceeded_file.csv','a+', encoding='utf-8') as f:
                                f.write(f'{industry},{code},{name},{turl},"{failed_reason.replace("\n","")}"\n')
                        print(f"下载失败: {failed_reason.replace('\n','')}")
                        down_page.close()
                        return 'private'
              
                except Exception as failed_e:
                    with proceeded_lock:
                        with open('proceeded_file.csv','a+', encoding='utf-8') as f:
                            f.write(f'{industry},{code},{name},{turl},"{failed_e}"\n')
                    print(f"下载失败: {failed_e}")
                    down_page.close()
                    return 'failed'

            # 使用ddddocr生成验证结果
            ocr = DdddOcr()
            result = ocr.classification(captcha_image)

            # 获取输入框元素
            input_ele = down_page.ele('@id=captcha-input')
            input_ele.input(result, clear=True)

            # 获取"下载标准"按钮
            download_button = down_page.ele('@id=download-btn')
            download_button.click.to_download(save_path=f'pdf/{industry}', rename=f"{industry}_{code}_{name}.pdf")
            with proceeded_lock:
                with open('proceeded_file.csv','a+', encoding='utf-8') as f:
                    f.write(f'{industry},{code},{name},{turl},"下载成功"\n')
            try:
                down_page.wait.download_done()
            except Exception as timeout_e:
                # 捕获下载超时异常
                if "timeout" in str(e).lower():
                    print(f"下载超时: {industry} {code} {name}")
                    with proceeded_lock:
                        with open('proceeded_file.csv','a+', encoding='utf-8') as f:
                            f.write(f'{industry},{code},{name},{turl},"下载超时"\n')
                    down_page.close()
                    return 'timeout'
                else:
                    raise

        # 这个异常处理其实不是很必要，但是为了方便定位bug可以保留    
        except Exception as e:
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            with log_lock:
                with open('failed_downloads.log', 'a+', encoding='utf-8') as f:
                    f.write(f'{timestamp},{industry},{code},{name},{turl},"{str(e)}"\n')
        finally:

            if 'down_page' in locals():
                    down_page.close()
            time.sleep(random.uniform(0.1, 1))  # 增加延迟避免频繁请求


# 主线程部分修改为
with ThreadPoolExecutor(max_workers=5) as executor:
    proceeded_file = pd.read_csv('proceeded_file.csv', header=None, encoding='utf-8')[1].tolist() if os.path.exists('proceeded_file.csv') else []
    csv_files = glob.glob('D:\\code\\hangye_standard\\data_for_url\\cleaned_*.csv')
    co = ChromiumOptions().set_browser_path('C:\\Users\\admin\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe').auto_port()
    browser = Chromium(addr_or_opts=co)
    futures = [executor.submit(process_industry, csv_file, browser) for csv_file in csv_files]
    for future in concurrent.futures.as_completed(futures):
        try:
            future.result()
        except Exception as e:
            print(f"行业处理出错: {str(e)}")
    # 最后关闭浏览器
    browser.quit()

