import pandas as pd
import re

def normalize_for_comparison(text):
    # 仅用于比较的规范化函数
    if pd.isna(text):
        return text
    return re.sub(r'[^a-zA-Z0-9\u4e00-\u9fa5]+', '_', str(text))

# 读取CSV文件
input_csv = "D:/code/hangye_standard/proceeded_file.csv"
output_csv = "D:/code/hangye_standard/proceeded_file_cleaned.csv"

df = pd.read_csv(input_csv)
original_df = df.copy()  # 保留原始数据

# 创建用于比较的临时列
for col in ['code']:
    df[f'temp_{col}'] = df[col].apply(normalize_for_comparison)

# 定义要检查重复的列
duplicate_cols = ['code']

# 按statu排序，"下载成功"排在后面（优先删除）
df['statu_priority'] = df['statu'].apply(lambda x: 1 if x == "下载成功" else 0)
df_sorted = df.sort_values('statu_priority')

# 删除重复行，保留第一个（即优先保留非"下载成功"的行）
df_cleaned = df_sorted.drop_duplicates(subset=duplicate_cols, keep='first')

# 恢复原始数据并保存
result_df = original_df.loc[df_cleaned.index]
result_df.to_csv(output_csv, index=False)

print(f"已处理完成，结果保存到 {output_csv}")
