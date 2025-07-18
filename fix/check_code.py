import pandas as pd
import os

input_file = "proceeded_file.csv"  # 替换为您的输入文件路径

df = pd.read_csv(input_file)
temp_df = df.copy()
    
    # 遍历每一行
for index, row in df.iterrows():
    code = str(row.iloc[1])
    if code[2] != '_':
        code = code[:2] + '_' + code[2:]
        for id,row2 in temp_df.iterrows():
            if row2.iloc[1] == code:
                df.drop(index, inplace=True)
                break

df.to_csv('checked_proceeded_file.csv', index=False, encoding='utf-8')


