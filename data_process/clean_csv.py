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
            # 先读取前10行判断http前一列是否相同
            with open(file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                first_10_rows = [next(reader) for _ in range(10)]
                
            # 找到http列位置
            http_cols = [i for i, val in enumerate(first_10_rows[0]) 
                       if isinstance(val, str) and val.startswith('http')]
            if not http_cols:
                print(f"No http columns found in {file.name}, skipping")
                continue
                
            http_col = http_cols[0]
            prev_col = http_col - 1
            
            # 判断前一列是否完全相同
            prev_col_values = [row[prev_col] for row in first_10_rows if len(row) > prev_col]
            is_prev_col_same = len(set(prev_col_values)) == 1
            
            processed_rows = []
            with open(file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) <= http_col:
                        continue
                        
                    if is_prev_col_same:
                        # 情况1: 保持原有逻辑
                        start_col = max(0, http_col - 7)
                        processed_row = row[start_col:http_col + 1]
                        processed_row.reverse()
                    else:
                        # 情况2: 新逻辑
                        # http前一列作为第7列
                        col7 = row[prev_col] if prev_col >=0 else ""
                        # 找出以两个大写字母开头且以四位数字结尾的两列
                        code_cols = []
                        for i, val in enumerate(row):
                            if isinstance(val, str) and len(val) >= 6:
                                if (val[:2].isupper() and 
                                    val[-4:].isdigit() and 
                                    len(val.split()) == 1):
                                    code_cols.append((i, int(val[-4:])))
                        # 取后四位数字更大的列
                        col8 = ""
                        if len(code_cols) >= 2:
                            code_cols.sort(key=lambda x: x[1])
                            col8 = row[code_cols[-1][0]]
                        # http后一列作为第2列
                        col2 = row[http_col + 1] if len(row) > http_col + 1 else ""
                        
                        processed_row = [
                            row[http_col],  # http列
                            col2,           # 第2列
                            *row[:6],       # 前6列
                            col7,           # 第7列
                            col8            # 第8列
                        ]
                    
                    processed_rows.append(processed_row)
            
            # 保存处理后的文件
            if processed_rows:
                output_path = f"new_cleaned/cleaned_{file.name}"
                with open(output_path, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerows(processed_rows)
                print(f"Saved cleaned file to {output_path}")
            
        except Exception as e:
            print(f"Error processing {file.name}: {str(e)}")

if __name__ == "__main__":
    # 处理information目录下的所有CSV文件
    clean_csv_files('information')
