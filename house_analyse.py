# -*- coding: utf-8 -*-
from pyspark.sql import SparkSession
from pyspark.sql.types import FloatType
from pyspark.sql.functions import regexp_extract, col


def spark_analyse(filename):
    print("开始Spark分析...")
    spark = SparkSession.builder.master("local").appName("house_analyse").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    df = spark.read.csv(filename, header=True, encoding="utf-8")

    # 转换总价、单价为数字
    df = df.withColumn("总价_num", col("总价(万)").cast(FloatType()))
    df = df.withColumn("单价_num", col("单价(元/平)").cast(FloatType()))

    # 从房屋信息中提取面积和户型
    df = df.withColumn("面积", regexp_extract("房屋信息", r'(\d+\.?\d*)平米', 1).cast(FloatType()))
    df = df.withColumn("户型", regexp_extract("房屋信息", r'(\d+室\d+厅)', 1))

    # 过滤无效
    df = df.filter(col("总价_num").isNotNull() & (col("总价_num") > 0))
    df = df.filter(col("单价_num").isNotNull() & (col("单价_num") > 0))
    df = df.filter(col("面积").isNotNull() & (col("面积") > 0) & (col("面积") < 500))

    total = df.count()
    if total == 0:
        print("  无有效数据！")
        spark.stop()
        return {}

    avg_price = df.agg({"单价_num": "mean"}).first()['avg(单价_num)']
    avg_total = df.agg({"总价_num": "mean"}).first()['avg(总价_num)']
    avg_area = df.agg({"面积": "mean"}).first()['avg(面积)']

    print(f"\n{'='*50}")
    print(f"  合肥二手房分析（共 {total} 条）")
    print(f"  平均总价: {avg_total:.1f} 万")
    print(f"  平均单价: {avg_price:.0f} 元/平")
    print(f"  平均面积: {avg_area:.1f} 平米")
    print(f"{'='*50}\n")

    print(f"{'户型':<10} {'数量':>6} {'均价(元/平)':>12} {'平均总价(万)':>12}")
    print("-" * 46)

    room_types = ["1室", "2室", "3室", "4室", "5室"]
    result_list = {}

    for rt in room_types:
        sub = df.filter(col("户型").startswith(rt))
        cnt = sub.count()
        if cnt > 0:
            avg_p = sub.agg({"单价_num": "mean"}).first()['avg(单价_num)']
            avg_t = sub.agg({"总价_num": "mean"}).first()['avg(总价_num)']
            result_list[rt] = (cnt, avg_p, avg_t)
            print(f"{rt + '厅':<10} {cnt:>6} {avg_p:>12.0f} {avg_t:>12.1f}")

    spark.stop()
    print("结束Spark分析")
    return result_list
