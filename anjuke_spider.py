# -*- coding: utf-8 -*-
import csv
import time
import random
from playwright.sync_api import sync_playwright

# 安居客合肥二手房
BASE_URL = "https://hf.anjuke.com/sale/p{}/"
FILENAME = "anjuke_hf.csv"


def write_csv(msg_list):
    \"\"\"把每页记录写入文件\"\"\"
    with open(FILENAME, 'a', newline='', encoding='utf-8') as f:
        csv_write = csv.writer(f)
        for msg in msg_list:
            csv_write.writerow(msg)


def acc_page_msg(page_url, page):
    \"\"\"访问每一页，提取数据\"\"\"
    page.goto(page_url, timeout=30000, wait_until="domcontentloaded")
    page.wait_for_timeout(2000 + random.randint(0, 1000))

    msg_list = []

    # 找到房源列表项
    items = page.query_selector_all(".property")
    if not items:
        items = page.query_selector_all("li.property-item")

    for item in items:
        # 标题
        title_el = item.query_selector(".property-content-title-name")
        title = title_el.inner_text().strip() if title_el else ""

        # 户型
        room_el = item.query_selector(".property-content-info-attribute-room")
        room = room_el.inner_text().strip() if room_el else ""

        # 面积
        area_el = item.query_selector(".property-content-info-attribute-area")
        area = area_el.inner_text().strip() if area_el else ""

        # 价格（总价）
        price_el = item.query_selector(".property-price-total-num")
        price = price_el.inner_text().strip() if price_el else ""
        unit_el = item.query_selector(".property-price-total-text")
        price += (unit_el.inner_text().strip() if unit_el else "")

        # 单价
        unit_price_el = item.query_selector(".property-price-average")
        unit_price = unit_price_el.inner_text().strip() if unit_price_el else ""

        # 地址
        addr_el = item.query_selector(".property-content-info-comm-address")
        addr = addr_el.inner_text().strip() if addr_el else ""

        if title and price:
            msg_list.append((title, room, area, price, unit_price, addr))

    write_csv(msg_list)
    print(f"  本页提取 {len(msg_list)} 条")


def get_pages_urls(total_pages=50):
    \"\"\"构造所有页面 URL\"\"\"
    urls = []
    for i in range(1, total_pages + 1):
        urls.append(BASE_URL.format(i))
    return urls


def run():
    print("开始爬取安居客合肥二手房...")
    # 写入表头
    with open(FILENAME, 'w', newline='', encoding='utf-8') as f:
        csv_write = csv.writer(f)
        csv_write.writerow(("标题", "户型", "面积", "总价", "单价", "地址"))

    url_list = get_pages_urls(50)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080}
        )
        page = context.new_page()

        for i, url in enumerate(url_list):
            print(f"[{i+1}/{len(url_list)}] {url}")
            try:
                acc_page_msg(url, page)
                time.sleep(1 + random.random() * 2)  # 随机延迟，避免反爬
            except Exception as e:
                print(f"  出错: {e}")

        browser.close()

    print("结束爬取")


if __name__ == "__main__":
    run()
