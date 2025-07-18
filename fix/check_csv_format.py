import pandas as pd
import os
import re

def process_csv(input_file, output_file, lookup_folder):
    # 读取CSV文件
    df = pd.read_csv(input_file)
    
    # 遍历每一行
    for index, row in df.iterrows():
        # 检查第二列和第三列是否符合条件
        # 修改前
        second_col = str(row[1])
        turl = row[3]
        
        # 修改后
        second_col = str(row.iloc[1])
        turl = row.iloc[3]
        third_col = str(row[2])
        
        # 检查条件：第二列以两个大写字母开头，第三列包含中文
        if not (re.match('^[A-Z]{2}', second_col) and re.search('[\u4e00-\u9fa5]', third_col)):
            industry = row[0]  # 第一列作为行业
            turl = row[3]     # 第四列作为turl
            
            # 构建行业CSV文件路径
            industry_csv = os.path.join(lookup_folder, f"{industry}.csv")
            
            if os.path.exists(industry_csv):
                # 读取行业CSV
                industry_df = pd.read_csv(industry_csv)
                
                # 根据turl查找匹配项
                match = industry_df[industry_df['pk'] == turl]
                
                if not match.empty:
                    # 更新当前行的第二列和第三列
                    df.at[index, df.columns[1]] = match.iloc[0]['code']
                    df.at[index, df.columns[2]] = match.iloc[0]['chName']
                    print("匹配成功")
                else:
                    print(f"{turl}匹配失败")
    
    # 保存处理后的文件
    df.to_csv(output_file, index=False)
    print(f"处理完成，结果已保存到 {output_file}")

# 使用示例
input_file = "proceeded_file.csv"  # 替换为您的输入文件路径
output_file = "proceeded_file_checked.csv"  # 替换为输出文件路径
lookup_folder = "d:/code/hangye_standard/urls_new"  # 替换为行业CSV文件夹路径

process_csv(input_file, output_file, lookup_folder)