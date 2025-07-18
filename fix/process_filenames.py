import os
import re

def process_filenames(folder_path):
    """
    处理文件名：
    1. 用下划线分割文件名
    2. 检查第二个字段的前两个大写字母后是否是T或Z
    3. 如果是T或Z，则在前后都加_
    4. 如果是/则替换为_，并在后续紧邻的T后加_
    5. 如果是_则提示
    6. 其他情况打印提示
    """
    for root, dirs, files in os.walk(folder_path):
        for filename in files:
            parts = filename.split('_')
            if len(parts) < 2:
                continue
                
            second_part = parts[1]
            # 检查前两个大写字母后的字符
            if len(second_part) >= 3 and second_part[:2].isupper():
                third_char = second_part[2]
                if third_char in ['T', 'Z']:
                    # 在T或Z前后加_
                    new_part = second_part[:2] + '_' + third_char + '_' + second_part[3:]
                    parts[1] = new_part
                elif third_char == '/':
                    # 替换/为_，并在后续紧邻的T后加_
                    new_part = second_part[:2] + '_' + second_part[3:]
                    # 检查后续紧邻的T
                    if len(new_part) > 3 and new_part[3] == 'T':
                        new_part = new_part[:3] + 'T_' + new_part[4:]
                    parts[1] = new_part
                elif third_char == '_':
                    print(f"文件 {filename} 的第二个字段第三个字符已经是下划线")
                    continue
                else:
                    print(f"文件 {filename} 的第二个字段不符合条件: {third_char}")
                    continue
                    
                # 重新组合文件名
                new_filename = '_'.join(parts)
                old_path = os.path.join(root, filename)
                new_path = os.path.join(root, new_filename)
                os.rename(old_path, new_path)
                print(f"重命名: {filename} -> {new_filename}")

if __name__ == "__main__":
    folder_path = "d:/code/hangye_standard/pdf"  # 修改为实际路径
    process_filenames(folder_path)