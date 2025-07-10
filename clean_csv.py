import csv
import os
from pathlib import Path

def clean_csv_files(folder_path):
    # 获取文件夹下所有CSV文件，跳过已处理的文件
    csv_files = [f for f in Path(folder_path).glob('*.csv') 
                if not f.name.startswith('cleaned_')]
    
    for file in csv_files:
        print(f"Processing {file.name}...")
        
        try:
            processed_rows = []
            with open(file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    # 找到http开头的列
                    http_cols = [i for i, val in enumerate(row) 
                               if isinstance(val, str) and val.startswith('http')]
                    
                    if not http_cols:
                        continue  # 跳过没有http列的行
                    
                    http_col = http_cols[0]  # 取第一个http列
                    start_col = max(0, http_col - 7)  # 计算起始列(前7列)
                    
                    # 提取需要的列范围并反转顺序
                    processed_row = row[start_col:http_col + 1]
                    processed_row.reverse()  # 反转列顺序
                    processed_rows.append(processed_row)
            
            # 保存处理后的文件
            if processed_rows:
                output_path = file.parent / f"cleaned_{file.name}"
                with open(output_path, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerows(processed_rows)
                print(f"Saved cleaned file to {output_path}")
            else:
                print(f"No http columns found in {file.name}, skipping")
                
        except Exception as e:
            print(f"Error processing {file.name}: {str(e)}")

if __name__ == "__main__":
    # 处理information目录下的所有CSV文件
    clean_csv_files('information')
