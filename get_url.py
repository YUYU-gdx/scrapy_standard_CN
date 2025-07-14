import requests
import time
import random
import json
import csv
import os
from datetime import datetime


with open('industries.txt', 'r', encoding='utf-8') as f:
    industries = [line.strip() for line in f if line.strip()]
    print("行业列表:", industries)

for industry in industries:
    print(f"正在处理行业: {industry}")
    if os.path.exists(f"jsons/{industry}.json"):
        print(f"文件 {industry}.json 已存在，跳过处理")
        continue
    
    # 对该分类进行首次尝试，得到总页数
    cookies = {
        'Hm_lvt_bc6f61eace617162b31b982f796830e6': '1751961952',
        'HMACCOUNT': '4940C62FD826F693',
        'JSESSIONID': '8BC77C13BD81DDF28EA62FD0162BA9E3',
        'Hm_lpvt_bc6f61eace617162b31b982f796830e6': '1751963404',
    }

    headers = {
        'accept': 'application/json, text/javascript, */*; q=0.01',
        'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://hbba.sacinfo.org.cn',
        'priority': 'u=1, i',
        'referer': 'https://hbba.sacinfo.org.cn/stdList',
        'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Microsoft Edge";v="138"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 Edg/138.0.0.0',
        'x-requested-with': 'XMLHttpRequest',
        # 'cookie': 'Hm_lvt_bc6f61eace617162b31b982f796830e6=1751961952; HMACCOUNT=4940C62FD826F693; JSESSIONID=8BC77C13BD81DDF28EA62FD0162BA9E3; Hm_lpvt_bc6f61eace617162b31b982f796830e6=1751963404',
    }

    data = {
        'current': '1',
        'size': '15',
        'key': '',
        'ministry': '',
        'industry': industry,
        'pubdate': '',
        'date': '',
        'status': '现行',
    }

    response = requests.post('https://hbba.sacinfo.org.cn/stdQueryList', cookies=cookies, headers=headers, data=data)


    total_pages = response.json()['pages']

    for page_num in range(1,total_pages+1):
        data = {
        'current': page_num,
        'size': '15',
        'key': '',
        'ministry': '',
        'industry': industry,
        'pubdate': '',
        'date': '',
        'status': '现行',
    }
        response = requests.post('https://hbba.sacinfo.org.cn/stdQueryList', cookies=cookies, headers=headers, data=data)
        records = response.json().get('records', [])
        
        # 处理每条记录
        for record in records:
            # 转换时间戳
            for key in ['actDate', 'issueDate', 'recordDate']:
                if key in record and record[key]:
                    try:
                        record[key] = datetime.fromtimestamp(record[key]/1000).strftime('%Y-%m-%d')
                    except:
                        pass
            # 处理pk字段
            if 'pk' in record and record['pk']:
                record['pk'] = f"https://hbba.sacinfo.org.cn/portal/online/{record['pk']}"
        
        # 保存为JSON文件
        os.makedirs('jsons', exist_ok=True)
        json_file = os.path.join('jsons', f"{data['industry']}.json")
        
        # 如果是第一页，创建新文件；否则追加到现有文件
        if page_num == 1:
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(records, f, ensure_ascii=False, indent=2)
        else:
            # 读取现有JSON数据
            existing_data = []
            if os.path.exists(json_file):
                with open(json_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            
            # 合并数据并保存
            existing_data.extend(records)
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, ensure_ascii=False, indent=2)
        
        # 收集所有可能的字段名
        all_fieldnames = set()
        for record in records:
            all_fieldnames.update(record.keys())
        
        

        time.sleep(random.uniform(0.1,1))
        print(f"已处理第{page_num}页数据")
