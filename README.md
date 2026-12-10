# 豆瓣电影 Top250 数据分析

一条完整的数据流水线：爬虫抓榜单 → 存 CSV → pandas 分析出图和结论。

## 运行方法

```bash
pip install -r requirements.txt
python3 crawler.py    # 抓 250 部电影 -> data/douban_top250.csv（约 1 分钟）
python3 analysis.py   # 出图与结论 -> output/
```

仓库里已带一份抓好的 `data/douban_top250.csv` 样例，不想等爬虫可以直接跑第二步。

## 产出

- `output/douban_charts.png`：年代分布、国家/地区 Top10、类型 Top10、评分分布四张图
- `output/votes_vs_score.png`：评价人数与评分的散点图
- `output/recommendations.csv`：「我的推荐清单」——评分 ≥ 9.0 且评价人数 ≥ 100 万的电影
- `output/conclusion.md`：一页分析结论，数字全部由程序现场算出

## 代码结构

- `crawler.py`：requests 请求 10 页榜单（带浏览器 UA、重试、间隔），lxml XPath 解析每部电影的排名/片名/年份/国家/类型/评分/评价人数/导演/简介，存 CSV。单部解析失败只跳过不崩批，输出目录自动创建。
- `analysis.py`：pandas 读 CSV 后做数值转换、拆多值字段计数（国家、类型都是空格分隔）、groupby 分组、相关系数计算，matplotlib 出图。

## 我的改动（相对课程版 TMDB 项目）

- 数据源从 TMDB 换成豆瓣 Top250，解析规则按新网站重写。
- 修好课程版的流水线断裂：爬虫输出与分析输入统一为 `data/douban_top250.csv`。
- 爬虫加了请求间隔、三次重试、单条失败跳过、目录自动创建。
- 分析新增散点图、推荐清单和自动生成的结论页；中文字体做跨平台兜底（SimHei / Noto CJK）。
