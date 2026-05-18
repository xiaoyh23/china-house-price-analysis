import pandas as pd

from pyecharts.charts import (
    Map,
    Timeline,
    Bar,
    Page,
    Line
)

from pyecharts import options as opts


print("=" * 50)
print("1. 读取房价数据")
print("=" * 50)

# 读取数据
df = pd.read_csv("data/house_price.csv")

# 重命名字段
df.columns = ['year', 'province', 'code', 'price']

print(df.head())

print("\n数据基本信息：")
print(df.info())


print("\n" + "=" * 50)
print("2. 构建动态房价地图")
print("=" * 50)

# 创建时间轴
timeline = Timeline()

timeline.add_schema(
    play_interval=1000,
    is_auto_play=True,
    is_loop_play=True
)


# 创建 TOP10 时间轴
bar_timeline = Timeline()

bar_timeline.add_schema(
    play_interval=1000,
    is_auto_play=True,
    is_loop_play=True
)

# 获取年份列表
years = sorted(df['year'].unique())


# ======================
# 循环每一年
# ======================

for year in years:

    # 当前年份数据
    year_data = df[df['year'] == year]

    # ======================
    # 地图数据
    # ======================

    data_pair = list(
        zip(
            year_data['province'],
            year_data['price']
        )
    )

    # 创建地图
    map_chart = (
        Map()
        .add(
            series_name="平均房价",
            data_pair=data_pair,
            maptype="china"
        )
        .set_global_opts(

            title_opts=opts.TitleOpts(
                title=f"{year}年中国房价热力图"
            ),

            visualmap_opts=opts.VisualMapOpts(
                max_=30000,
                is_piecewise=False
            )
        )
    )

    # 加入地图时间轴
    timeline.add(map_chart, str(year))


    # ======================
    # TOP10 排行榜
    # ======================

    top10 = year_data.sort_values(
        by='price',
        ascending=False
    ).head(10)

    provinces = top10['province'].tolist()

    prices = top10['price'].tolist()

    bar = (
        Bar()
        .add_xaxis(provinces)
        .add_yaxis(
            "平均房价",
            prices
        )
        .reversal_axis()
        .set_global_opts(

            title_opts=opts.TitleOpts(
                title=f"{year}年 TOP10 房价省份"
            )

        )
    )

    # 加入排行榜时间轴
    bar_timeline.add(bar, str(year))


# ======================
# 输出单独HTML
# ======================

timeline.render(
    "output/china_house_price.html"
)

bar_timeline.render(
    "output/top10_house_price.html"
)

print("动态地图生成成功")
print("TOP10 动态排行榜生成成功")


# ======================
# 房价增长率分析
# ======================

print("\n" + "=" * 50)
print("3. 房价增长率分析")
print("=" * 50)

growth_list = []

provinces = df['province'].unique()

for province in provinces:

    province_data = df[
        df['province'] == province
    ]

    province_data = province_data.sort_values(
        by='year'
    )

    start_price = province_data.iloc[0]['price']

    end_price = province_data.iloc[-1]['price']

    growth_rate = (
        (end_price - start_price)
        / start_price
    ) * 100

    growth_list.append([

        province,

        round(growth_rate, 2)

    ])


growth_df = pd.DataFrame(

    growth_list,

    columns=[
        'province',
        'growth_rate'
    ]
)

growth_df = growth_df.sort_values(

    by='growth_rate',

    ascending=False
)

print(growth_df.head(10))


# ======================
# 全国平均房价趋势
# ======================

print("\n" + "=" * 50)
print("4. 全国平均房价趋势分析")
print("=" * 50)

avg_price = df.groupby(
    'year'
)['price'].mean().reset_index()

print(avg_price.head())


line = (

    Line()

    .add_xaxis(
        avg_price['year']
        .astype(str)
        .tolist()
    )

    .add_yaxis(
        "全国平均房价",
        avg_price['price']
        .round(2)
        .tolist()
    )

    .set_global_opts(

        title_opts=opts.TitleOpts(
            title="2000-2024 全国平均房价趋势"
        )

    )
)


# ======================
# 多图联动页面
# ======================

print("\n" + "=" * 50)
print("5. 生成综合可视化页面")
print("=" * 50)

page = Page(
    layout=Page.SimplePageLayout
)

page.add(

    timeline,

    bar_timeline,

    line
)

page.render(
    "output/final_dashboard.html"
)

print("综合可视化页面生成成功")

growth_df.to_csv(
    "result/growth.csv",
    index=False
)