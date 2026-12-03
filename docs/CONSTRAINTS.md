# 硬约束与合规红线

本文件是评审清单，不是参考资料。任何 PR 若触碰下表场景，必须在描述中逐条回应。

## 一、数据许可硬约束

| # | 约束 | 触发场景 | 违反后果 | 代码落点 |
|---|---|---|---|---|
| 1 | 知乎内容归 L2，不得参与「消费者偏好」判定 | 向对照矩阵写入 stance | 二手转述与一手反馈同权，范畴错误 | `apps/api/src/crosspilot_api/domain/evidence.py`、`apps/api/src/crosspilot_api/services/datasets.py:assert_demand_side` |
| 2 | MARC 商业化路径启动即下线 | ¥99—199 定价成立时 | 违反 Amazon 学术限定条款 | `apps/api/src/crosspilot_api/services/datasets.py` |
| 3 | OPUS 只取 ParaCrawl，排除 OpenSubtitles | 拉取语料时 | 底层字幕条款不明，商用受限 | `apps/api/src/crosspilot_api/services/datasets.py` |
| 4 | Comtrade 必须注册免费账号 | 任何贸易数据调用 | 截断与完整返回外观一致，500 行可掩盖 4 万行 | `apps/api/src/crosspilot_api/services/datasets.py` 的 REGISTRY 与 `assert_usable` 凭据闸门；调用适配器尚未实现 |
| 5 | DeepL API Free 档禁止传入含个人数据的文本 | 翻译评论原文、用户名、联系方式 | Free 档无 DPA，文本可能用于改进服务，构成 GDPR 问题 | `apps/api/src/crosspilot_api/services/datasets.py` 的 REGISTRY 与凭据闸门；PII 调用前检查与适配器尚未实现 |
| 6 | `amazon_us_travel` 仅作美国市场 L1 | 将美国 Amazon 评论写入德国/欧洲消费者证据 | 市场归属错误，形成虚假跨市场结论 | `data/sources/amazon_us_travel/README.md` 与 manifest `market=us` |
| 7 | `olist_brazil` 仅限非商业且须 ShareAlike | 商用、闭源分发或删除署名/许可 | 违反 CC BY-NC-SA 4.0 | `services/datasets.py` 的 `commercial_ok=false` 与数据源 README |

## 一之二、扩展源调用纪律（2026-11-20 新增）

| 来源 | 纪律 | 原因 | 代码落点 |
|---|---|---|---|
| eBay Browse | 返回内容只进「企业假设」栏，不得写入消费者证据侧 | 是卖家自撰文案，非消费者反馈 | `assert_demand_side`（`seller_side_only`） |
| eBay Browse | 5,000 次/日按 AppKey + API 名聚合，不按 marketplace 拆分 | DE 与 US 共用同一额度 | REGISTRY 元数据；调用适配器尚未实现 |
| GDELT | 请求间隔 ≥5s；单查询 ≤250 条，不得视为全量 | 与硬约束 4 同类截断失败模式 | `page_limit=250` |
| HF Dataset Viewer | `/rows` `/filter` 单次 ≤100 行，必须显式分页 | 同上 | `page_limit=100` |
| OpenAlex | 不再使用 `mailto` 参数；`per_page` ≤100，基础分页 ≤10,000 条 | 2026-02 起 polite pool 废弃，参数被忽略 | `page_limit=100` |
| EU Safety Gate | 自由文本须剔除邮箱、电话、私人挂牌链接 | 警报描述产品而非个人，但文本可能夹带个人数据 | 适配器清洗层 |

## 二、证据层级定义

| 层级 | 含义 | 代表来源 | 能否单独支撑偏好结论 |
|---|---|---|---|
| L1 | 目标市场一手消费者反馈 | Amazon Reviews 2023（**美国市场试点**，不构成德国 L1）、品牌授权导出 | 可以，但须通过样本门禁；非随机样本不得外推总体 |
| L2 | 中文从业者经验、二手转述 | 知乎 | **不可以**，只能生成待验证问题 |
| L3 | 宏观统计与市场语境 | Eurostat、Comext、Safety Gate | **不可以**，仅作背景 |

**判定门禁**：只有满足目标市场、授权、复核与样本门禁的 L1 可用于真实样本内消费者偏好判定。Mock 只用于演示算法与界面，L2 只用于生成待验证问题，L3 只提供语境与风险；三者均不得进入真实消费者偏好判定。

## 三、证据卡必现六字段

原文摘录、来源链接（可真实打开）、语言、日期、证据层级、样本量。缺任一字段的证据卡不得渲染。

真实德国 L1 另必须显式提供 `market=de`、`source_id`、`authorization`、`authorization_ref`（授权合同编号、品牌导出记录或平台书面许可编号）与 `authorization_scope`。范围必须是非空数组且至少包含 `internal_product_validation`；模型处理、赛事演示、公开展示分别用 `model_processing` / `contest_demo` / `public_display` 声明。相关评论可提供 `claim_id`；产品相关但未归属的评论标记 `claim_id=unassigned`，保留原文与立场但不进入卖点判定；不相关评论设 `relevance=irrelevant` 且保留原文、不参与判定。预置卖点规则票只统计命中该卖点术语的从句；自定义卖点须通过 JSON 顶层 `claim_terms` 显式声明范围，术语进入快照哈希与复核导出。未命中、未归属或未声明术语的自定义卖点回退整条票时必须强制人工复核，不得把整条极性冒充卖点证据。公开页面可见不等于获得再使用许可。导入前清洗联系方式，导入后只保存本地快照；`data/snapshots/l1/` 与真实案例报告 `data/reports/l1/` 默认不入公开仓库。报告不含评论原文，但仍可能暴露商品、查询词与样本结构；公开展示或分享前须重新核对授权范围与脱敏，不得把 `internal_product_validation` 范围自动视为 `public_display`。不得把模拟 L1 与真实 L2 混排为同一证据场景。

## 四、赛事合规

| 项 | 要求 |
|---|---|
| 创作真实性 | 留存 AI 交互记录、设计底稿、开发日志；主办方有权核验，无佐证取消资格 |
| 参赛资格 | 已在其他竞赛获奖或已公开发布的项目不得参赛 |
| 内容红线 | 禁搬运、抄袭、外包代做、一稿多投；禁未授权使用第三方商标、IP、人像、版权素材 |
| 爬取 | 手册明文严禁批量爬取与滥用站内用户数据；知乎侧只做实时检索 + 摘录引用 + 链接回源，不建全文库 |
| 模拟数据 | 演示界面、视频、计划书中的模拟回填必须带显式「演示数据」标识，且不与真实反馈同卡混排 |
| 提交窗口 | 12-05 10:00 — 12-07 10:00，逾期不接受任何修改替换 |

## 五、GDPR 要点

公开可见评论若含个人数据仍受 GDPR 约束；自第三方来源收集适用第 14 条告知义务，第 14(5) 无针对非研究用途的概括豁免。依赖「正当利益」须完成并留档 LIA。因此第三方采集路径不采用，品牌自有授权数据为唯一推荐主路线。
