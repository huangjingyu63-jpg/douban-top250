"""
豆瓣 Top250 数据分析

读 crawler.py 抓好的 data/douban_top250.csv，做四件事：
1. 四张图（年代分布 / 国家地区 Top10 / 类型 Top10 / 评分分布）-> output/douban_charts.png
2. 一张散点图（评价人数 vs 评分）-> output/votes_vs_score.png
3. 「我的推荐清单」：评分 >= 9.0 且评价人数 >= 100 万 -> output/recommendations.csv
4. 一页分析结论（数字都是算出来的，不是手写的）-> output/conclusion.md

运行：python3 analysis.py
"""

import os

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")  # 不弹窗口，只把图存成文件
# 中文字体：Windows 上用 SimHei，Linux 上用 Noto CJK，哪个有就用哪个
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Noto Sans CJK SC", "Noto Sans CJK JP", "Noto Serif CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

DATA_FILE = "data/douban_top250.csv"
OUTPUT_DIR = "output"


def load_data():
    """加载数据，并把数字列转成数字类型（CSV 里读出来默认都是字符串）。"""
    data = pd.read_csv(DATA_FILE)
    data["年份"] = pd.to_numeric(data["年份"], errors="coerce")
    data["评分"] = pd.to_numeric(data["评分"], errors="coerce")
    data["评价人数"] = pd.to_numeric(data["评价人数"], errors="coerce")
    return data


def decade_counts(data):
    """按年代数电影：1994 -> 1990 年代。"""
    decades = (data["年份"] // 10 * 10).astype("Int64")
    counts = decades.value_counts().sort_index()
    return [f"{int(d)}s" for d in counts.index], counts.values.tolist()


def top_countries(data, n=10):
    """国家字段可能有多个（"中国大陆 中国香港"），拆开逐个计数。"""
    counts = {}
    for cell in data["国家"].dropna():
        for country in str(cell).split():
            counts[country] = counts.get(country, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:n]
    return [k for k, _ in ranked], [v for _, v in ranked]


def top_genres(data, n=10):
    """类型字段是空格分隔的（"犯罪 剧情"），拆开逐个计数。"""
    counts = {}
    for cell in data["类型"].dropna():
        for genre in str(cell).split():
            counts[genre] = counts.get(genre, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:n]
    return [k for k, _ in ranked], [v for _, v in ranked]


def make_charts(data):
    fig, axes = plt.subplots(nrows=2, ncols=2, figsize=(16, 10), dpi=100)
    fig.suptitle("豆瓣电影 Top250 数据统计", fontsize=20)

    # 图 1：年代分布（柱状）
    x, y = decade_counts(data)
    axes[0][0].bar(x, y, color="#2e7d32")
    axes[0][0].set_title("各年代上榜电影数量")
    axes[0][0].set_xlabel("年代")
    axes[0][0].set_ylabel("电影数量")
    axes[0][0].tick_params(axis="x", rotation=45)
    axes[0][0].grid(axis="y", linestyle="--", alpha=0.5)

    # 图 2：国家/地区 Top10（横向柱状，长名字横着放更好读）
    x, y = top_countries(data)
    axes[0][1].barh(x[::-1], y[::-1], color="#1565c0")
    axes[0][1].set_title("国家/地区上榜数量 Top10")
    axes[0][1].set_xlabel("电影数量")
    axes[0][1].grid(axis="x", linestyle="--", alpha=0.5)

    # 图 3：类型 Top10
    x, y = top_genres(data)
    axes[1][0].bar(x, y, color="#6a1b9a")
    axes[1][0].set_title("类型上榜数量 Top10")
    axes[1][0].set_xlabel("类型")
    axes[1][0].set_ylabel("电影数量")
    axes[1][0].tick_params(axis="x", rotation=45)
    axes[1][0].grid(axis="y", linestyle="--", alpha=0.5)

    # 图 4：评分分布（直方图）
    axes[1][1].hist(data["评分"].dropna(), bins=12, color="#ef6c00", edgecolor="white")
    axes[1][1].set_title("评分分布")
    axes[1][1].set_xlabel("评分")
    axes[1][1].set_ylabel("电影数量")
    axes[1][1].grid(axis="y", linestyle="--", alpha=0.5)

    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "douban_charts.png")
    fig.savefig(path)
    plt.close(fig)
    return path


def make_scatter(data):
    """评价人数越多，评分是不是越高？散点图看关系。"""
    fig, ax = plt.subplots(figsize=(10, 6), dpi=100)
    ax.scatter(data["评价人数"] / 10000, data["评分"], alpha=0.6, color="#00838f")
    ax.set_title("评价人数与评分的关系")
    ax.set_xlabel("评价人数（万）")
    ax.set_ylabel("评分")
    ax.grid(linestyle="--", alpha=0.5)
    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "votes_vs_score.png")
    fig.savefig(path)
    plt.close(fig)
    return path


def make_recommendations(data):
    """我的推荐清单：高分 + 大众验证过的，先按评分再按评价人数排。"""
    picked = data[(data["评分"] >= 9.0) & (data["评价人数"] >= 1000000)].copy()
    picked = picked.sort_values(["评分", "评价人数"], ascending=False)
    path = os.path.join(OUTPUT_DIR, "recommendations.csv")
    picked.to_csv(path, index=False, encoding="utf-8")
    return path, picked


def make_conclusion(data, picked):
    """结论里的每个数字都现场算，数据变了结论自动跟着变。"""
    genre_x, genre_y = top_genres(data, n=3)
    country_x, country_y = top_countries(data, n=3)
    decade_avg = data.groupby((data["年份"] // 10 * 10).astype("Int64"))["评分"].mean()
    best_decade = int(decade_avg.idxmax())
    director_counts = data["导演"].value_counts()
    top_director = director_counts.index[0]
    china = data[data["国家"].str.contains("中国", na=False)]
    corr = data["评价人数"].corr(data["评分"])

    lines = [
        "# 豆瓣 Top250 分析结论",
        "",
        f"- 共分析 {len(data)} 部电影，年份跨度 {int(data['年份'].min())}–{int(data['年份'].max())}，平均评分 {data['评分'].mean():.2f}。",
        f"- 最常见的类型是「{genre_x[0]}」（{genre_y[0]} 部），其次是「{genre_x[1]}」（{genre_y[1]} 部）和「{genre_x[2]}」（{genre_y[2]} 部）。",
        f"- 上榜最多的国家/地区是「{country_x[0]}」（{country_y[0]} 部）；含中国（含港台）的电影共 {len(china)} 部，平均评分 {china['评分'].mean():.2f}。",
        f"- 平均分最高的年代是 {best_decade} 年代（{decade_avg.max():.2f} 分）。",
        f"- 上榜最多的导演是 {top_director}，共 {int(director_counts.iloc[0])} 部。",
        f"- 评价人数与评分的相关系数为 {corr:.2f}，说明「看的人多」和「分高」{'有一定正相关' if corr > 0.2 else '关系不大'}。",
        f"- 推荐清单（评分≥9.0 且评价人数≥100万）共 {len(picked)} 部，见 recommendations.csv，第一名是《{picked.iloc[0]['电影名']}》。",
        "",
        "图表见 douban_charts.png 与 votes_vs_score.png。",
    ]
    path = os.path.join(OUTPUT_DIR, "conclusion.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    data = load_data()
    print(f"加载 {len(data)} 部电影")
    print("图表：", make_charts(data))
    print("散点图：", make_scatter(data))
    rec_path, picked = make_recommendations(data)
    print(f"推荐清单：{rec_path}（{len(picked)} 部）")
    print("结论：", make_conclusion(data, picked))


if __name__ == "__main__":
    main()
