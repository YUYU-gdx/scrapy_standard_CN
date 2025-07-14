import csv
import pandas as pd
import re
import os
from pathlib import Path
"""
这个文件对爬下来的csv文件进行整理，作为爬虫获取信息和pdf的依据，原版没有发现爬下来的csv格式不一定相同，
可能是json解析问题也可能是网站本身后端的问题，
下次可以不解析为csv而是解析为json尝试一下
注意：这个文件对于被clean的文件最后一行空行会显示Warning-行业.csv: Skipping row with 0 elements, expected 8，
但如果没有连续出现两次及以上，说明clean成功，这个bug暂时不必要修
"""
def check_csv(file):
    check_target = []
    with open(file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            for i,element in enumerate(row):
                if isinstance(element,str) and element.startswith('http'):
                    check_target.append(row[i-1])
        if len(set(check_target)) == 1:
            return 1
        else:
            return 0
# 处理check_csv返回0的情况，也就是http的前一列的前十行不相同，是名称的情况
def proceed_0(file):
    proceeded = pd.DataFrame()
    with open(file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            new_row = []
            for i,element in enumerate(row):
                if isinstance(element,str) and element.startswith('http'):
                    new_row.append(row[i])# http列turl
                    new_row.append(row[i+1])# 行业
                    new_row.append(row[i-7])# recordDate
                    new_row.append(row[i+2])# issueDate
                    new_row.append(row[i-3])# 部门
                    new_row.append(row[i-5])# actDate
                    new_row.append(row[i-1].replace("\n",""))# 名称name
                    new_row.append(row[i-8])# 标准号code
            # 确保new_row有数据
            if len(new_row) == 8:  # 检查是否有8个元素
                new_row_df = pd.DataFrame([new_row], columns=['turl','行业','recordDate','issueDate','部门','actDate','名称name','标准号code'])
            else:
                print(f"Warning-{file.name}: Skipping row with {len(new_row)} elements, expected 8")
                continue
            proceeded = pd.concat([proceeded, new_row_df], ignore_index=True)  # 正确拼接
    os.makedirs('cleaned', exist_ok=True)  # 添加这行确保目录存在
    with open(f"cleaned/clean_{file.name}","w", encoding='utf-8',newline='') as f:
        proceeded.to_csv(f,index=False)

# 处理check_csv返回1的情况，也就是http前一列的前十行相同，是行业的情况，直接往前输出7列就行了
def proceed_1(file):
    proceeded = pd.DataFrame()
    with open(file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                new_row = []
                for i,element in enumerate(row): 
                    if isinstance(element,str) and element.startswith('http'):
                        new_row.extend(row[i:i-8:-1])
                new_row = [item.replace('\n', '') if isinstance(item, str) else item for item in new_row]
                # 确保new_row有数据
                if len(new_row) == 8:  # 检查是否有8个元素
                    new_row_df = pd.DataFrame([new_row], columns=['turl','行业','recordDate','issueDate','部门','actDate','名称name','标准号code'])
                else:
                    print(f"Warning-{file.name}: Skipping row with {len(new_row)} elements, expected 8")
                    continue
                proceeded = pd.concat([proceeded, new_row_df], ignore_index=True)  # 正确拼接
    os.makedirs('cleaned', exist_ok=True)  # 添加这行确保目录存在
    with open(f"cleaned/clean_{file.name}","w", encoding='utf-8',newline='') as f:
        proceeded.to_csv(f,index=False)

if __name__ == "__main__":
    folder_path = 'information'
    csv_files = [f for f in Path(folder_path).glob('*.csv') 
                if not f.name.startswith('cleaned_')]

    for file in csv_files:
        if check_csv(file):  # 传入完整路径
            proceed_1(file)
        else:
            proceed_0(file)
    



        