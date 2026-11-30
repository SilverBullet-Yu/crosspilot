# Olist 巴西电商评论数据源（L1）

## 来源与许可

- 提供方：Olist；官方 Kaggle 数据集 `olistbr/brazilian-ecommerce`，Version 2。
- 来源：https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- 数据性质：真实、匿名的巴西电商订单与评论历史快照，评论为葡萄牙语。
- 许可：**CC-BY-NC-SA-4.0**，仅限**非商业**使用；须署名、保留许可，并以**相同方式共享（ShareAlike）**衍生数据。
- 许可文本：`../../licenses/CC-BY-NC-SA-4.0.txt`；官方说明：https://creativecommons.org/licenses/by-nc-sa/4.0/
- 证据层级：`tier=L1`（一手消费者反馈数据），但市场是巴西，不是德国/欧洲。

## 范围与实际行数

- 主表 `olist_reviews.csv`：**98,410 行**，每行一个去重后的 `review_id`。
- 映射表 `olist_review_products.csv`：**101,388 行**，每行一个 `review_id ↔ product_id`。
- 原始评论行：99,224；重复 review_id 789 个，丢弃重复行 814 行。
- 实际评论日期：2016-10-02 至 2018-08-31；回答时间：2016-10-07 18:32:28 至 2018-10-29 12:27:35。
- 项目全局 `window_start/window_end` 仍写为 2021-01-01/2026-12-31，但本源是 **2016–2018 历史快照**，不按该窗口过滤，也不声称覆盖 2021–2026。
- `coverage_complete=true` 表示 9/9 个原始 CSV 完整落地并处理；`time_coverage_applicable=false`。

## 文件与字段

- `olist_reviews.csv`：评论级主表。
- `olist_review_products.csv`：评论—商品映射，含 `category`（优先英文，缺失回退葡萄牙语）、`category_pt`、`category_en`。
- `provenance.csv`：逐 raw 文件记录来源 URL、版本、缓存路径、字节数、SHA-256 与复制时间。
- `manifest.json`：机器可读许可、行数、日期、清洗计数、去重与 caveat。
- `raw/`：9 个原始 CSV，按原字节复制，默认不入公开仓库。

### 主表字段

| 字段 | 含义 |
|---|---|
| `review_id` | Olist 原生评论 ID；主表主键，按首次出现去重 |
| `order_id` | 评论关联订单 |
| `review_score` | 1–5 评分 |
| `review_comment_title` | 评论标题，PII 清洗后最多 1000 字符 |
| `review_comment_message` | 评论正文，PII 清洗后最多 1000 字符 |
| `review_creation_date` / `review_answer_timestamp` | 源评论创建与回答时间 |
| `customer_state` | 客户所在巴西州，来自 customers |
| `product_count` | 订单中去重后的不同商品数 |
| `product_ids` | 商品 ID，按字典序用 `|` 分隔 |
| `is_empty_comment` | 标题与正文清洗后均为空；空评论保留不删 |
| `truncated` | 标题或正文是否发生 1000 字符截断 |
| `title_truncated` / `message_truncated` | 分别标记标题、正文截断 |
| `pii_cleaned` | 该行是否发生至少一次 PII 替换 |

### 映射表字段

| 字段 | 含义 |
|---|---|
| `review_id` / `order_id` | 主表评论与订单外键 |
| `product_id` | 订单商品 ID |
| `category` | 英文类目优先；无翻译时使用葡萄牙语类目 |
| `category_pt` / `category_en` | 原始与翻译类目 |

## 关联与去重口径

1. `olist_order_reviews_dataset.review_id` 去重，保留 raw 中首次出现的记录；原始重复行仍完整保留在 `raw/`。
2. 评论 `order_id → orders.customer_id → customers.customer_state` 关联客户州。
3. 评论 `order_id → order_items.product_id → products.product_category_name`，再用翻译表补英文类目。
4. `product_ids` 与映射表均按不同 `product_id` 去重；订单无商品时 `product_count=0`、`product_ids` 为空，且不生成映射行。
5. 本次重复 review_id 789 个，其中 789 个在 raw 中关联不同订单；这是源数据异常，不是本地联结扩大。

## PII 与截断

仅清洗主表评论文本，不触碰 `product_id`、订单号或正常商品型号；`raw/` 保留原文。

| 类型 | 替换标记 | 本次计数 |
|---|---|---:|
| 邮箱 | `[email-removed]` | 0 |
| 巴西电话 | `[phone-removed]` | 4 |
| CPF | `[cpf-removed]` | 0 |
| CNPJ | `[cnpj-removed]` | 0 |

PII 替换总数 4，影响 3 行。裸 11/14 位数字仅在 CPF/CNPJ 校验位有效时清洗，以避免误伤商品型号。
标题、正文各最多保留 1000 字符；本次 `truncated=0`（标题 0，正文 0）。

## 限制与使用注意

- **订单级评论**：评论可能针对整单，不可直接当作某一个商品的评价。
- **多商品订单**：映射表表示订单内共现，不表示评论明确评价每个商品。
- **无公开评论永久链接**：源数据没有单条评论 permalink；引用时应注明数据集、版本与 `review_id`。
- **空评论与无商品评论**：空评论 56,040 行；无 `order_items` 的评论 725 行，均保留在主表。
- **多商品评论**：3,185 行关联多个不同商品。
- **市场边界**：巴西数据不得冒充德国/欧洲消费者证据。
- **原始数据默认不入库**：`.gitignore` 已覆盖 `data/sources/*/raw/`；若其他环境未覆盖，请保持 raw 仅本地保存，不要提交。脚本不会修改 `.gitignore`。

## 复现

脚本仅使用 Python 标准库，不需要把 `kagglehub` 加入项目依赖。

```bash
# 默认优先使用本机 kagglehub Version 2 缓存
python data/sources/_scripts/fetch_olist.py

# 显式指定包含 9 个 CSV 的缓存/下载目录
python data/sources/_scripts/fetch_olist.py --from-cache "<kagglehub-cache-directory>"

# 只读自检：行数、主键、联结、PII 残留、截断、manifest 与 raw 哈希
python data/sources/_scripts/fetch_olist.py --check
```

缓存不存在时，可在临时环境执行以下命令获取官方数据集，再把输出的目录传给 `--from-cache`：

```bash
python -m pip install kagglehub
python -c "import kagglehub; print(kagglehub.dataset_download('olistbr/brazilian-ecommerce'))"
```

如需固定 Version 2，也可在 Kaggle 页面选择 Version 2 下载。所有输出均采用同目录临时文件 + `os.replace` 原子替换。

## 许可义务

- **非商业**：`commercial_ok=false`，不得用于商业用途。
- **署名**：保留来源、版本与 CC BY-NC-SA 4.0 许可声明。
- **ShareAlike**：分发修改/衍生数据时，必须以 CC BY-NC-SA 4.0 或兼容的相同方式共享。
- **无额外限制**：不得施加法律条款或技术措施限制他人依许可行使权利。
