# -*- coding: utf-8 -*-
import os
import parse_html
import house_analyse
import house_draw

if __name__ == '__main__':
    print("=" * 50)
    print("  合肥二手房 · 全流程自动化")
    print("=" * 50)

    # 第一步：解析本地 HTML → CSV
    print("\n[1/3] 解析本地 HTML...")
    if os.path.isdir("pages") and any(f.endswith('.html') for f in os.listdir("pages")):
        parse_html.run()
    else:
        print("  pages 目录无 HTML 文件，跳过解析")

    # 第二步：PySpark 分析
    csv_file = "ke_hf.csv"
    if not os.path.exists(csv_file):
        print(f"\n  {csv_file} 不存在！请先在浏览器保存页面到 pages/ 目录")
        exit(1)

    print(f"\n[2/3] Spark 分析 {csv_file}...")
    result = house_analyse.spark_analyse(csv_file)

    # 第三步：绘图
    print(f"\n[3/3] 生成图表...")
    house_draw.draw_bar(result)

    print(f"\n{'=' * 50}")
    print("  完成！图表: render_house.html")
    print("=" * 50)
