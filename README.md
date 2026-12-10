# 豆瓣电影 Top250 数据分析

我想看看豆瓣 Top250 这份榜单里到底有什么规律，就写了个爬虫把 250 部电影抓下来，再用 pandas 分析了一遍。

## 怎么运行

```bash
pip install -r requirements.txt
python3 crawler.py    # 抓数据，存到 data/douban_top250.csv
python3 analysis.py   # 分析，出图和结论到 output/
```

仓库里已经带了一份抓好的数据，不想等爬虫的话直接跑第二步就行。

## 分析结果

跑完 `output/` 里会有：

- `douban_charts.png`：年代分布、国家/地区 Top10、类型 Top10、评分分布，四张图拼在一起
- `votes_vs_score.png`：评价人数和评分的散点图
- `recommendations.csv`：我筛的一份推荐清单，评分 9.0 以上、评价人数 100 万以上的电影
- `conclusion.md`：一页结论，数字都是程序算出来的

几个我觉得有意思的结果：剧情片占了 183 部，差不多四分之三；上榜最多的导演是宫崎骏，有 8 部；评价人数和评分有一定正相关（0.31），但也不是看的人越多分就越高。

## 代码说明

- `crawler.py`：用 requests 抓榜单 10 页，lxml 的 XPath 解析每部电影的排名、片名、年份、国家、类型、评分、评价人数、导演和简介。请求之间留了间隔，失败会自动重试，某一部解析失败就跳过，不会整个崩掉。抓的时候确实遇到过一次超时，重试后补齐了 250 部。
- `analysis.py`：pandas 读 CSV，先把评分、评价人数这些列转成数字，国家和类型是空格分隔的多值，要拆开再计数。图表用 matplotlib，字体做了兜底，Windows 和 Linux 上中文都不会变成方框。
