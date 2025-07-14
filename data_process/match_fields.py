import csv
import re
import os

def has_chinese(text):
    return bool(re.search('[\u4e00-\u9fff]', text))

def process_file(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as infile:
        reader = csv.reader(infile)
        header = next(reader)
        
        
    # 重新打开文件处理
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8', newline='') as outfile:
        
        reader = csv.reader(infile)
        writer = csv.writer(outfile)
        
        # 写入标题行
        writer.writerow(next(reader))
        
        for row in reader:
            if len(row) >= 3:
                industry = row[0]
                industry_csv = os.path.join('urls_new', f'{industry}.csv')
                
                # 读取行业CSV文件建立recordNo到名称的映射
                lookup_dict = {}
                if os.path.exists(industry_csv):
                    with open(industry_csv, 'r', encoding='utf-8') as f:
                        industry_reader = csv.reader(f)
                        next(industry_reader)
                        for industry_row in industry_reader:
                            if len(industry_row) >= 8:  # 确保有足够列
                                lookup_dict[industry_row[7]] = industry_row[6]
                
                if not has_chinese(row[2]):  # 第三个字段不包含中文
                    print(f"Processing record: {row[2]}")  # 调试输出
                    if row[1] in lookup_dict:
                        print(f"Found match: {row[1]} -> {lookup_dict[row[1]]}")  # 调试输出
                        row[2] = lookup_dict[row[1]]
                    else:
                        print(f"No match found for: {row[1]},{industry_row[7]}:{industry_row[6]}")  # 调试输出
            
            writer.writerow(row)

if __name__ == "__main__":
    input_file = 'proceeded_file_processed.csv'
    output_file = 'proceeded_file_processed_2.csv'
    process_file(input_file, output_file)