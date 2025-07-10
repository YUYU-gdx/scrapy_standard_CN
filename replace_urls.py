import os
import csv

def replace_urls_in_csv(folder_path):
    # 定义要替换的字符串
    old_url = "https://hbba.sacinfo.org.cn/stdDetail/"
    new_url = "https://hbba.sacinfo.org.cn/portal/online/"
    
    # 初始化计数器
    file_count = 0
    
    # 遍历文件夹中的所有文件
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".csv"):
            file_count += 1
            file_path = os.path.join(folder_path, filename)
            
            # 读取CSV文件内容
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                rows = [row for row in reader]
            
            # 替换每行中的URL
            modified_rows = []
            for row in rows:
                modified_row = [cell.replace(old_url, new_url) for cell in row]
                modified_rows.append(modified_row)
            
            # 写回文件
            with open(file_path, 'w', encoding='utf-8', newline='') as file:
                writer = csv.writer(file)
                writer.writerows(modified_rows)
            
            print(f"已处理文件: {filename}")
    
    return file_count

if __name__ == "__main__":
    folder_path = "data_for_url"
    count = replace_urls_in_csv(folder_path)
    print(f"共处理了{count}个CSV文件！")
