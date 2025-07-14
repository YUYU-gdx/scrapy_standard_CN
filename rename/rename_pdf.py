import os
import re
import json

def sanitize_code(text):
    """处理特殊字符"""
    return re.sub(r'[\s/]+', '_', str(text))

def sanitize_name(text):
    """处理特殊字符"""
    text = re.sub(r'[:,]+', '', str(text))
    text = re.sub(r'[\s/]+', '_', str(text))
    return text

def rename_pdfs(pdf_folder, jsons_folder):
    """
    重命名PDF文件：
    1. 匹配后10位为"5位数字-4位数字"格式的文件
    2. 从文件名提取行业和recordNo
    3. 在对应JSON文件中查找匹配项
    4. 按格式重命名：industry_code_chName.pdf
    """
    for root, dirs, files in os.walk(pdf_folder):
        for filename in files:
            if not filename.lower().endswith('.pdf'):
                continue
                
            # 匹配后10位为5位数字-4位数字
            # 修改后的文件名解析逻辑
            match = re.search(r'^([^_]+)_.*?(\d{5}-\d{4})\.pdf$', filename)
            if not match:
                continue
                
            industry = match.group(1)  # 第一个_之前的内容
            record_no = match.group(2)  # 后10位数字
            json_file = os.path.join(jsons_folder, f"{industry}.json")
            
            if not os.path.exists(json_file):
                print(f"未找到对应的JSON文件: {json_file}")
                continue
                
            # 在JSON文件中查找匹配recordNo的条目
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            found = False
            for item in data:
                if item.get('recordNo', '').endswith(record_no):
                    # 获取所需字段并处理特殊字符
                    new_name = "{}_{}_{}.pdf".format(
                        item['industry'],
                        sanitize_code(item['code']),
                        sanitize_name(item['chName'])
                    )
                    # 重命名文件
                    old_path = os.path.join(root, filename)
                    new_path = os.path.join(root, new_name)
                    os.rename(old_path, new_path)
                    print(f"重命名: {filename} -> {new_name}")
                    found = True
                    break
                    
            if not found:
                print(f"未找到recordNo匹配项: {record_no} in {json_file}")

if __name__ == "__main__":
    pdf_folder = "d:/code/hangye_standard/pdf"  # PDF文件夹路径
    jsons_folder = "d:/code/hangye_standard/jsons"  # JSON文件夹路径
    rename_pdfs(pdf_folder, jsons_folder)