import re
from bs4 import BeautifulSoup

def extract_industries(html_content):
    """
    从HTML内容中提取行业名称
    匹配格式：</span>行业名称(<span style="color:#ce4844;"
    """
    # 使用正则表达式匹配特定模式
    pattern = re.compile(r'</span>(.*?)\(<span style="color:#ce4844;"')
    industries = pattern.findall(html_content)
    
    # 使用BeautifulSoup作为备用方法
    soup = BeautifulSoup(html_content, 'html.parser')
    bs_industries = [div['data-trade'] for div in soup.find_all('div', class_='trade-div') if 'data-trade' in div.attrs]
    
    # 返回两种方法的结果（正则表达式结果可能更准确）
    return list(set(industries + bs_industries))  # 合并并去重

if __name__ == "__main__":
    # 读取HTML文件
    with open('hbba_sacinfo.html', 'r', encoding='utf-8') as f:
        html = f.read()
    
    industries = extract_industries(html)

    with open('industries.txt','w',encoding='utf-8') as f:
        for industry in sorted(industries):
            f.write(industry+'\n')