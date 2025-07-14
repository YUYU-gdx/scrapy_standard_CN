import os
import re
import csv

def has_chinese(text):
    return bool(re.search('[\u4e00-\u9fff]', text))

def process_pdf_files(root_dir, csv_dir):
    for root, dirs, files in os.walk(root_dir):
        print(f'num of files:{len(files)}')
        for file in files:
            if file.lower().endswith('.pdf'):
                filename = os.path.splitext(file)[0]
                parts = filename.split('_')
                
                # 检查最后一个_后是否不含中文
                if not has_chinese(parts[-1]):
                    # 提取行业(第一个_及其之前的内容)
                    industry = parts[0]
                    
                    # 提取标准号(去掉最后一个_及其之后的内容)
                    standard_no = '_'.join(parts[1:-1])
                    
                    # 查找行业CSV文件
                    industry_csv = os.path.join(csv_dir, f'{industry}.csv')
                    
                    if os.path.exists(industry_csv):
                        with open(industry_csv, 'r', encoding='utf-8') as f:
                            reader = csv.reader(f)
                            next(reader)  # 跳过标题行
                            
                            for row in reader:
                                if len(row) > 0 and row[7] == standard_no:
                                    # 找到匹配的标准号，获取name字段
                                    name = row[6] if len(row) > 1 else ''
                                    
                                    # 构建新文件名
                                    new_filename = f'{industry}_{standard_no}_{name}.pdf'
                                    
                                    # 重命名文件
                                    old_path = os.path.join(root, file)
                                    new_path = os.path.join(root, new_filename)
                                    os.rename(old_path, new_path)
                                    print(f'Renamed: {file} -> {new_filename}')
                                    break

if __name__ == '__main__':
    pdf_root_dir = 'D:\\code\\hangye_standard\\pdf'
    csv_dir = 'D:\\code\\hangye_standard\\urls_new'
    process_pdf_files(pdf_root_dir, csv_dir)