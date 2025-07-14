import os
import pandas as pd

# 设置输入和输出路径
input_folder = 'cleaned_from_json'
output_file = 'merged_clean_files.csv'

# 获取所有CSV文件
csv_files = [f for f in os.listdir(input_folder) if f.endswith('.csv')]

# 初始化空的DataFrame
merged_data = pd.DataFrame()

# 逐个读取并合并CSV文件
for file in csv_files:
    file_path = os.path.join(input_folder, file)
    df = pd.read_csv(file_path)
    merged_data = pd.concat([merged_data, df], ignore_index=True)

# 保存合并后的文件
merged_data.to_csv(output_file, index=False, encoding='utf-8-sig')

print(f'成功合并{len(csv_files)}个CSV文件到{output_file}')