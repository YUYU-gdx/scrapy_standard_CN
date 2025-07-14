import json
import csv
import os
import re

def sanitize_value(value):
    """处理JSON值中的特殊字符"""
    if isinstance(value, str):
        # 替换逗号、空格、/、:为下划线，删除换行符
        value = re.sub(r'[\n\r]', '', value)  # 先删除换行符
        value = re.sub(r'[\s,:/]', '_', value)  # 再替换其他特殊字符
        # 去除首尾空格
        return value.strip()
    return value

def json_to_csv(input_folder, output_folder):
    """将JSON文件夹中的所有文件转换为CSV"""
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for filename in os.listdir(input_folder):
        if filename.endswith('.json'):
            input_path = os.path.join(input_folder, filename)
            output_path = os.path.join(output_folder, f"{os.path.splitext(filename)[0]}.csv")

            with open(input_path, 'r', encoding='utf-8') as json_file:
                data = json.load(json_file)

            # 确保数据是列表形式
            if not isinstance(data, list):
                data = [data]

            # 收集所有可能的字段
            all_fields = set()
            for item in data:
                all_fields.update(item.keys())
            
            # 定义前8列
            # 配置文件路径
            MAPPING_FILE = 'field_mapping.json'
            
            # 加载字段映射配置
            with open(MAPPING_FILE, 'r', encoding='utf-8') as f:
                field_mapping = json.load(f)
                            
            # 确保所有字段都存在
            fieldnames = field_mapping['primary_columns']
            
            with open(output_path, 'w', encoding='utf-8', newline='') as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in data:
                    row = {}
                    for key in fieldnames:
                        # 处理字段别名
                        original_key = key
                        for alias in field_mapping.get('field_aliases', {}):
                            if field_mapping['field_aliases'][alias] == key:
                                original_key = alias
                                break
                        
                        value = item.get(original_key, '')
                        if key != 'pk':
                            row[key] = sanitize_value(value)
                        else:
                            row[key] = value
                    writer.writerow(row)

if __name__ == "__main__":
    input_folder = "jsons"
    output_folder = "cleaned_from_json"
    json_to_csv(input_folder, output_folder)
    print("转换完成!")