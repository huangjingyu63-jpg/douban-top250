"""
豆瓣电影 Top250 爬虫

和原来的 TMDB 爬虫做同一件事（抓榜单 -> 解析 -> 存 CSV），
但换了网站，也修好了三个老问题：
1. 输出目录自动创建，不会第一次跑就报错；
2. 某一部电影解析失败时跳过并打印原因，不会整批崩掉；
3. 请求之间留间隔、失败自动重试一次，对网站友好一点。

运行：python3 crawler.py
结果：data/douban_top250.csv（250 行）
"""

import csv
import os
import time

import requests
from lxml import html

# 常量
BASE_URL = "https://movie.douban.com/top250"
OUTPUT_FILE = "data/douban_top250.csv"
HEADERS = {
    # 告诉服务器"我是浏览器"，不带这个头很容易被网站拒绝
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}
FIELDNAMES = ["排名", "电影名", "年份", "国家", "类型", "评分", "评价人数", "导演", "一句话简介"]


def fetch_page(start):
    """请求一页榜单，失败重试一次。start 是起始序号：0, 25, 50 ... 225"""
    url = f"{BASE_URL}?start={start}"
    for attempt in (1, 2, 3):
        try:
            response = requests.get(url, headers=HEADERS, timeout=45)
            response.raise_for_status()  # 状态码不是 200 就抛异常
            return response.text
        except requests.RequestException as e:
            print(f"第 {start} 页第 {attempt} 次请求失败：{e}")
            time.sleep(attempt * 3)  # 越失败等得越久，给网站喘口气
    return None  # 三次都失败，返回 None，调用方跳过这一页


def parse_movie(item):
    """把榜单里的一部电影（一个 <li> 节点）解析成字典。解析不全就返回 None。"""
    # 排名：<em class="">1</em>
    ranks = item.xpath(".//div[@class='pic']/em/text()")
    # 电影名：第一个 <span class="title"> 是中文名
    titles = item.xpath(".//div[@class='hd']//span[@class='title']/text()")
    # 信息段：第一行导演/主演，第二行 年份 / 国家 / 类型
    infos = item.xpath(".//div[@class='bd']/p[1]/text()")
    # 评分与评价人数
    scores = item.xpath(".//span[@class='rating_num']/text()")
    votes = item.xpath(".//span[contains(text(),'人评价')]/text()")  # "3372080人评价"
    # 一句话简介（有的电影没有），在 <p class="quote"><span>...</span></p> 里
    quotes = item.xpath(".//p[@class='quote']/span/text()")

    if not (ranks and titles and scores):
        return None  # 关键字段缺失，跳过这部

    # 第二行形如 "1994 / 美国 / 犯罪 剧情"，按 "/" 切开
    year, country, genres = "", "", ""
    if len(infos) >= 2:
        parts = [p.strip() for p in infos[1].split("/")]
        if len(parts) >= 3:
            year, country, genres = parts[0], parts[1], parts[2]

    # 导演在第一行 "导演: 弗兰克·德拉邦特 Frank Darabont 主演: ..." 里
    director = ""
    if infos:
        first_line = infos[0].strip()
        if "导演:" in first_line:
            director = first_line.split("导演:")[1].split("主演:")[0].strip()

    # 评价人数 "3372080人评价" -> 3372080
    vote_count = ""
    if votes:
        vote_count = votes[0].replace("人评价", "").strip()

    return {
        "排名": ranks[0].strip(),
        "电影名": titles[0].strip(),
        "年份": year,
        "国家": country,
        "类型": genres,
        "评分": scores[0].strip(),
        "评价人数": vote_count,
        "导演": director,
        "一句话简介": quotes[0].strip() if quotes else "",
    }


def save_movies(movies):
    """保存为 CSV。目录不存在时先创建（老爬虫缺了这一步）。"""
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(movies)


def main():
    all_movies = []
    for start in range(0, 250, 25):  # 共 10 页，每页 25 部
        print(f"正在抓第 {start // 25 + 1} 页（start={start}）...")
        page_html = fetch_page(start)
        if page_html is None:
            print("这一页抓取失败，跳过")
            continue

        doc = html.fromstring(page_html)
        items = doc.xpath("//ol[@class='grid_view']/li")
        for item in items:
            movie = parse_movie(item)
            if movie is None:
                print("有一部电影解析失败，已跳过")
                continue
            all_movies.append(movie)

        time.sleep(1.2)  # 每页之间停一停，不要把网站请求太密

    save_movies(all_movies)
    print(f"完成：共 {len(all_movies)} 部电影，已保存到 {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
