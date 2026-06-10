# -*- coding: utf-8 -*-
from pyecharts.charts import Bar
from pyecharts import options as opts


def draw_bar(all_list):
    """
    绘制厦门市租房租金概况条形图
    all_list: [min_list, max_list, mean_list, mid_list]
    """
    print("开始绘图")
    
    # 区域名称（与分析模块顺序一致）
    attr = ["海沧", "湖里", "集美", "思明", "翔安", "同安"]
    
    # 获取统计数据
    v0 = all_list[0]  # 最小值
    v1 = all_list[1]  # 最大值
    v2 = all_list[2]  # 平均值
    v3 = all_list[3]  # 中位数
    
    # 对值进行四舍五入取整（减少位数）
    v0 = [round(x) for x in v0]
    v1 = [round(x) for x in v1]
    v2 = [round(x) for x in v2]
    v3 = [round(x) for x in v3]
    
    print(f"最小值数据: {v0}")
    print(f"最大值数据: {v1}")
    print(f"平均值数据: {v2}")
    print(f"中位数数据: {v3}")
    
    # 创建条形图
    bar = Bar(init_opts=opts.InitOpts(
        width="1000px",
        height="700px",
        theme="light"
    ))
    
    # 添加X轴
    bar.add_xaxis(attr)
    
    # 添加Y轴数据
    bar.add_yaxis("最小值", v0, color="#5470c6")
    bar.add_yaxis("最大值", v1, color="#fac858")
    bar.add_yaxis("平均值", v2, color="#ee6666")
    bar.add_yaxis("中位数", v3, color="#73c0de")
    
    # 设置全局配置
    bar.set_global_opts(
        title_opts=opts.TitleOpts(
            title="厦门市租房租金概况",
            subtitle="单位：元/平米",
            pos_left="center"
        ),
        tooltip_opts=opts.TooltipOpts(
            trigger="axis",
            formatter="{b}<br/>最小值: {c0}元<br/>最大值: {c1}元<br/>平均值: {c2}元<br/>中位数: {c3}元"
        ),
        legend_opts=opts.LegendOpts(pos_top="10%"),
        xaxis_opts=opts.AxisOpts(name="区域"),
        yaxis_opts=opts.AxisOpts(name="价格（元/平米）",max_=50000)
    )
    
    # 设置标签格式
    bar.set_series_opts(
        label_opts=opts.LabelOpts(
            position="right",
            formatter="{c}"
        )
    )
    
    # 渲染图表
    bar.render("rent_bar.html")
    
    print("结束绘图，文件已保存为 rent_bar.html")


if __name__ == '__main__':
    # 测试数据
    test_list = [
        [1800, 1750, 1600, 3700, 1800, 1600],   # 最小值
        [1900, 1850, 1700, 3800, 1850, 1650],   # 最大值
        [1850, 1750, 1650, 3750, 1820, 1620],   # 平均值
        [1800, 1700, 1600, 3650, 1750, 1600]    # 中位数
    ]
    draw_bar(test_list)