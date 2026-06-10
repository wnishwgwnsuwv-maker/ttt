# -*- coding: utf-8 -*-
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, regexp_extract, when, min, max, mean, avg
import re


def spark_analyse(filename):
    """
    使用Spark分析租房数据
    计算各区域租金的最小值、最大值、平均值、中位数
    """
    print("开始spark分析")
    
    # 创建Spark会话
    spark = SparkSession.builder.master("yarn").appName("rent_analyse").getOrCreate()
    
    # 读取CSV文件
    df = spark.read.csv(filename, header=True)
    
    # 数据清洗：提取价格中的数字
    # 匹配价格中的数字（支持整数和小数）
    df = df.withColumn("price_num", 
        when(col("price").rlike(r"\d+"), 
             regexp_extract(col("price"), r"(\d+(?:\.\d+)?)", 1).cast("float"))
        .otherwise(0)
    )
    
    # 过滤异常价格（50-50000元/平米）
    df = df.filter((col("price_num") >= 50) & (col("price_num") <= 50000) & (col("price_num") > 0))
    
    # 定义区域列表（与draw.py顺序一致）
    areas = ["海沧", "湖里", "集美", "思明", "翔安", "同安"]
    
    # 初始化结果列表
    min_list = []
    max_list = []
    mean_list = []
    mid_list = []
    
    # 按区域计算统计指标
    for area in areas:
        area_df = df.filter(col("area") == area)
        
        # 检查该区域是否有数据
        count = area_df.count()
        if count == 0:
            print(f"警告: {area}区没有有效数据")
            min_list.append(0)
            max_list.append(0)
            mean_list.append(0)
            mid_list.append(0)
            continue
        
        # 计算最小值、最大值、平均值
        min_val = area_df.select(min("price_num")).first()[0]
        max_val = area_df.select(max("price_num")).first()[0]
        mean_val = area_df.select(avg("price_num")).first()[0]
        
        min_list.append(float(min_val) if min_val is not None else 0)
        max_list.append(float(max_val) if max_val is not None else 0)
        mean_list.append(float(mean_val) if mean_val is not None else 0)
        
        # 计算中位数
        quantile = area_df.approxQuantile("price_num", [0.5], 0.01)
        mid_list.append(float(quantile[0]) if quantile else 0)
        
        print(f"{area}区: 数据量={count}, 最小值={min_list[-1]:.0f}, 最大值={max_list[-1]:.0f}, 平均值={mean_list[-1]:.0f}, 中位数={mid_list[-1]:.0f}")
    
    # 合并结果
    all_list = [min_list, max_list, mean_list, mid_list]
    
    print("\n最终统计结果:")
    print(f"最小值: {min_list}")
    print(f"最大值: {max_list}")
    print(f"平均值: {mean_list}")
    print(f"中位数: {mid_list}")
    
    spark.stop()
    return all_list


if __name__ == '__main__':
    result = spark_analyse("rent.csv")