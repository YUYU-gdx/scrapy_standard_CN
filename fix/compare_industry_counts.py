import pandas as pd
import os
import csv

def compare_industry_counts(csv_path, industry_folder):
    # 读取CSV文件并统计行业数量
    df = pd.read_csv(csv_path)
    csv_counts = df['industry'].value_counts().to_dict()
    
    # 统计行业CSV文件中的记录数
    folder_counts = {}
    for file in os.listdir(industry_folder):
        if file.endswith('.csv'):
            industry = file.replace('.csv', '')
            industry_df = pd.read_csv(os.path.join(industry_folder, file))
            folder_counts[industry] = len(industry_df)
    
    # 创建比较表格
    comparison = []
    matched_industries = []
    
    for industry in csv_counts:
        csv_count = csv_counts[industry]
        folder_count = folder_counts.get(industry, 0)
        if csv_count != folder_count:
            ind_df = pd.read_csv(os.path.join(industry_folder, f"{industry}.csv"))
            for index, row in ind_df.iterrows():
                if row['code'] not in df['code'].values:
                    file_exists = os.path.isfile('failed_item.csv')
                    with open('failed_item.csv','a',encoding='utf-8', newline='') as f:
                        writer = csv.DictWriter(f, fieldnames=ind_df.columns)
                        if not file_exists:
                            writer.writeheader()
                        writer.writerow(row.to_dict())
                    
        comparison.append({
            '行业': industry,
            'CSV记录数': csv_count,
            '行业文件记录数': folder_count,
            '是否匹配': '是' if csv_count == folder_count else '否'
        })
        if csv_count == folder_count:
            matched_industries.append(industry)
    
    # 输出结果
    comparison_df = pd.DataFrame(comparison)
    print("行业记录数比较表格:")
    print(comparison_df)
    comparison_df.to_csv("comparasion_table.csv",encoding='utf-8')

    
    print("\n数量完全匹配的行业:")
    print(matched_industries)

# 使用示例
csv_path = "proceeded_file.csv"  # 替换为您的CSV文件路径
industry_folder = "d:/code/hangye_standard/urls_new"  # 替换为行业CSV文件夹路径

compare_industry_counts(csv_path, industry_folder)
