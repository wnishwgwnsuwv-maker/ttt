# -*- coding: utf-8 -*-
import csv
import os
import re
from bs4 import BeautifulSoup

HTML_DIR = "./pages"
FILENAME = "ke_hf.csv"


def clean(text):
    """去掉多余空白和换行"""
    return re.sub(r'\s+', ' ', text).strip() if text else ''


def parse_html_file(filepath):
    msg_list = []
    with open(filepath, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')

    for item in soup.select('.sellListContent li'):
        title_el = item.select_one('.title a')
        title = clean(title_el.get_text()) if title_el else ''

        addr_el = item.select_one('.positionInfo a')
        addr = clean(addr_el.get_text()) if addr_el else ''

        info_el = item.select_one('.houseInfo')
        info = clean(info_el.get_text()) if info_el else ''

        total_el = item.select_one('.totalPrice span')
        total_price = clean(total_el.get_text()) if total_el else ''

        unit_el = item.select_one('.unitPrice span')
        unit_price = clean(unit_el.get_text()) if unit_el else ''
        # 提取纯数字: "14,403元/平" → 14403
        unit_price = re.sub(r'[^\d]', '', unit_price)

        follow_el = item.select_one('.followInfo')
        follow = clean(follow_el.get_text()) if follow_el else ''

        if title and total_price:
            msg_list.append((title, addr, info, total_price, unit_price, follow))

    return msg_list


def run():
    print("开始解析本地 HTML...")

    with open(FILENAME, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow(("标题", "小区", "房屋信息", "总价(万)", "单价(元/平)", "关注/发布"))

    files = sorted([f for f in os.listdir(HTML_DIR) if f.endswith('.html')])
    if not files:
        print(f"错误：{HTML_DIR} 目录下没有 HTML 文件！")
        return

    total = 0
    for f in files:
        filepath = os.path.join(HTML_DIR, f)
        items = parse_html_file(filepath)
        total += len(items)
        print(f"  {f}: {len(items)} 条")

        with open(FILENAME, 'a', newline='', encoding='utf-8') as out:
            csv.writer(out).writerows(items)

    print(f"完成！共 {total} 条，输出到 {FILENAME}")


if __name__ == "__main__":
    os.makedirs(HTML_DIR, exist_ok=True)
    run()
