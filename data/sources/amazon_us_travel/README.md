# Amazon Reviews 2023 — 美国旅行收纳相关评论

## 一、来源与许可

| 项 | 值 |
|---|---|
| 提供方 | McAuley Lab (UCSD)，`McAuley-Lab/Amazon-Reviews-2023` |
| 许可 | **Apache-2.0**，须保留许可声明 |
| 市场 | **Amazon.com 美国站**；官方字段无 marketplace/language |
| 分片 | `raw_review_Amazon_Fashion` + `raw_meta_Amazon_Fashion`，完整 raw 下载后本地筛选 |
| 证据层级 | L1（美国市场一手评论）；**对德国市场不构成 L1** |
| 接入日期 | 2026-11-30 |

## 二、筛选口径与覆盖不完整声明

**覆盖不完整：这是 Amazon_Fashion 品类内按商品元数据关键词筛选的旅行收纳相关子集，不是 Amazon 全站或该品类全量评论。**

关键词：packing cube, packing cubes, packing pouch, travel organizer, travel organiser, luggage organizer, luggage organiser, shoe bag, toiletry bag, travel pouch, compression bag, duffel, duffle, weekender, carry-on, carry on, travel bag, suitcase, luggage, backpack；排除词：luggage tag, suitcase tag, bag tag, label, enamel pin, brooch, patch, strap, lock, scale, protector, replacement, accessories, watch, bassinet, crib, sequin, badge, fob, shopping bag, grocery, drawstring, toddler, preschool, schoolbag, toy, fortnite, grenade。先按 meta 的标题、类目与 details 命中商品，再按 `parent_asin` 联结评论；时间窗为项目全局 2021-01-01 至 2026-12-31，但源数据止于 2023-09。实际写出 2550 条，年份分布 {'2021': 1451, '2022': 902, '2023': 197}，日期范围 ['2021-01-01', '2023-08-30']，时间密度 81.8%。

## 三、主表与字段

- `amazon_us_travel_reviews_2021_2026.csv`：评论级主表，`review_id` 为 `sha1(user_id|asin|timestamp)[:16]` 稳定派生 ID，不是 Amazon 原生评论 ID。
- `source_url` 指向商品页，**不是单条评论永久链接**；`source_url_type` 显式标记这一点。
- `matched_terms` 记录商品元数据命中的旅行收纳关键词。
- `is_empty_text` 标记空正文；`text_truncated` 标记正文截断；raw 保留全文。
- `price_usd` 来自卖家元数据，只作商品标注，不进入消费者证据侧。

## 四、质量与隐私

- 评论分片总行数：2500939；窗口内：519700；命中商品：2579；去重后：2550。
- 去重丢弃：29；空正文：10；正文截断：115。
- PII 清洗：邮箱 0 处、电话 15 处；主表不写 `user_id`。
- 原始分片保存在 `raw/`，默认不入公开仓库。

## 五、复现

```bash
.venv/Scripts/python.exe data/sources/_scripts/fetch_amazon_us_travel.py
.venv/Scripts/python.exe data/sources/_scripts/fetch_amazon_us_travel.py --check
```

脚本优先复用已存在且字节数一致的 raw；失败可重跑。provenance 记录下载 URL、字节数与 SHA-256。

## 六、使用约束

- 只可作为**美国市场**消费者反馈；不得冒充德国或欧洲结论。
- 不得用商品元数据中的卖家卖点替代消费者评论。
- 派生 `review_id` 与商品页链接不等同于原始评论 permalink；对外引用须说明。
- Apache-2.0 允许使用与再分发，但仍须履行许可声明与署名要求。
