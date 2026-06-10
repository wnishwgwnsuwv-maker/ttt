# -*- coding: utf-8 -*-
from pyecharts.charts import Bar
from pyecharts import options as opts
from pyecharts.globals import CurrentConfig
CurrentConfig.ONLINE_HOST = ''


def draw_bar(result_list):
    print("开始绘图...")
    room_types = list(result_list.keys())
    counts = [result_list[rt][0] for rt in room_types]
    avg_prices = [round(result_list[rt][1]) for rt in room_types]
    avg_totals = [round(result_list[rt][2], 1) for rt in room_types]

    bar = (
        Bar(init_opts=opts.InitOpts(width="900px", height="500px"))
        .add_xaxis([rt + "厅" for rt in room_types])
        .add_yaxis("数量(套)", counts, color="#5470c6")
        .extend_axis(yaxis=opts.AxisOpts(name="均价(元/平)", position="right"))
        .set_global_opts(
            title_opts=opts.TitleOpts(title="合肥二手房 · 各户型概况"),
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
        )
    )

    from pyecharts.charts import Line
    line = (
        Line()
        .add_xaxis([rt + "厅" for rt in room_types])
        .add_yaxis("均价(元/平)", avg_prices, yaxis_index=1, color="#ee6666")
    )

    bar.overlap(line)
    bar.render("render_house.html")
    print("结束绘图 → render_house.html")
