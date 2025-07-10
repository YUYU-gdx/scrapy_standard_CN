import requests
from lxml import html

response = requests.get('https://hbba.sacinfo.org.cn/stdList')
with open('hbba_sacinfo.html', 'w', encoding='utf-8') as f:
    f.write(response.text)

# 解析HTML并提取所有行业div
tree = html.fromstring(response.content)
divs = tree.xpath('//*[@id="codes-area"]/div')

# 提取每个div中的行业名称
industries = []
for div in divs:
    text = div.text_content().strip()
    if text.endswith('('):
        industry = text[:-1]  # 去掉结尾的括号
        industries.append(industry)

print("行业列表:", industries)
