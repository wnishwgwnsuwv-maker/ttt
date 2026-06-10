# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import csv
import time
import random

BASE_URL = "https://hf.lianjia.com/ershoufang/pg{}/"
FILENAME = "lianjia_hf.csv"


def write_csv(msg_list):
    with open(FILENAME, 'a', newline='', encoding='utf-8') as f:
        csv_write = csv.writer(f)
        for msg in msg_list:
            csv_write.writerow(msg)


def acc_page_msg(page_url, session):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        'Referer': 'https://hf.lianjia.com/ershoufang/',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9',
    }
    r = session.get(page_url, headers=headers, timeout=10)
    soup = BeautifulSoup(r.text, 'html.parser')
    msg_list = []

    for item in soup.select('.sellListContent li'):
        title_el = item.select_one('.title a')
        title = title_el.get_text(strip=True) if title_el else ''

        addr_el = item.select_one('.positionInfo a')
        addr = addr_el.get_text(strip=True) if addr_el else ''

        info_el = item.select_one('.houseInfo')
        info = info_el.get_text(strip=True) if info_el else ''

        total_el = item.select_one('.totalPrice span')
        total_price = total_el.get_text(strip=True) if total_el else ''

        unit_el = item.select_one('.unitPrice span')
        unit_price = unit_el.get_text(strip=True) if unit_el else ''

        follow_el = item.select_one('.followInfo')
        follow = follow_el.get_text(strip=True) if follow_el else ''

        tags = [t.get_text(strip=True) for t in item.select('.tag span')]

        if title and total_price:
            msg_list.append((title, addr, info, total_price, unit_price, follow, '|'.join(tags)))

    write_csv(msg_list)
    return len(msg_list)


def run():
    print("开始爬取链家合肥二手房...")
    # 写入表头
    with open(FILENAME, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow(("标题", "小区", "房屋信息", "总价(万)", "单价(元/平)", "关注/发布", "标签"))

    session = requests.Session()
    # 先访问首页获取 cookie
    session.get("https://hf.lianjia.com/ershoufang/", headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })

    for i in range(1, 101):
        url = BASE_URL.format(i)
        print(f"[{i}/100] {url}")
        try:
            n = acc_page_msg(url, session)
            print(f"  -> {n} 条")
            if n == 0:
                print("  -> 可能被反爬，退出")
                break
            time.sleep(3 + random.random() * 3)  # 3~6秒间隔
        except Exception as e:
            print(f"  出错: {e}")

    print("结束")


if __name__ == "__main__":
    run()
