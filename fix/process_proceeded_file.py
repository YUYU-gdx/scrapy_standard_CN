import csv
import re
import os
import json

def sanitize_code(code):
    return re.sub(r'[ /]', '_', code)

def sanitize_name(chName):
    return re.sub(r'[\n\r, /:]', '', chName)

def process_proceeded_file(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8', newline='') as outfile:
        
        reader = csv.reader(infile)
        writer = csv.writer(outfile)
        
        # 写入新标题行
        writer.writerow(['industry', 'code', 'chName'] + list(reader.__next__())[3:])
        
        for row in reader:
            if len(row) < 3:
                continue
                
            industry = row[0]
            code = row[1]
            chName = row[2]
            
            # 检查是否是五位数字-四位数字格式
            if re.match(r'\d{5}-\d{4}$', chName):
                json_file = os.path.join('d:/code/hangye_standard/jsons', f"{industry}.json")
                
                if os.path.exists(json_file):
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        
                    for item in data:
                        if item.get('recordNo', '').endswith(chName):
                            industry = item['industry']
                            code = sanitize_code(item['code'])
                            chName = sanitize_name(item['chName'])
                            break
                
            # 写入新行
            writer.writerow([industry, code, chName] + row[3:])

if __name__ == '__main__':
    input_path = 'd:/code/hangye_standard/proceeded_file.csv'
    output_path = 'd:/code/hangye_standard/proceeded_file_processed.csv'
    process_proceeded_file(input_path, output_path)
    print(f'处理完成，结果已保存到 {output_path}')