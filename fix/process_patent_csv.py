import pandas as pd
import os
import re

def process_csv(input_csv, output_csv, lookup_folder):
    # 读取输入CSV
    df = pd.read_csv(input_csv)
    
    # 遍历每一行
    for index, row in df.iterrows():
        industry = row[0]  # 第一列行业
        patent_no = str(row[1])  # 第二列专利号
        
        # 检查专利号是否包含中文
        if re.search('[\u4e00-\u9fa5]', patent_no):
            # 构建行业CSV文件路径
            industry_csv = os.path.join(lookup_folder, f"{industry}.csv")
            print(patent_no)
            
            if os.path.exists(industry_csv):
                # 读取行业CSV
                industry_df = pd.read_csv(industry_csv)
                
                # 在行业CSV中查找匹配的chName
                match = industry_df[industry_df['chName'] == patent_no]
                
                if not match.empty:
                    # 获取code和chName
                    code = match.iloc[0]['code']
                    chName = match.iloc[0]['chName']
                    
                    # 更新当前行的第二列和第三列
                    df.at[index, df.columns[1]] = code
                    df.at[index, df.columns[2]] = chName
                else:
                    print(f"未找到匹配的chName：{patent_no}")
    
    # 保存结果
    df.to_csv(output_csv, index=False)
    print(f"处理完成，结果已保存到 {output_csv}")

# 使用示例
input_csv = "proceeded_file.csv"  # 替换为您的输入文件路径
output_csv = "proceeded_file_cleaned.csv"  # 替换为您的输出文件路径
lookup_folder = "d:/code/hangye_standard/urls_new"  # 替换为行业CSV文件夹路径

process_csv(input_csv, output_csv, lookup_folder)