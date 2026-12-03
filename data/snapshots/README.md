# data/snapshots/ —— 演示快照目录（ADR-0002）

本目录存放后端默认 `CROSSPILOT_DATA_MODE=snapshot` 使用的 L1/L2 快照；`live` 需显式开启。L3 监管卡由本地数据源产生，不在本目录。当前包含知乎 L2 中文侧子目录 `zhihu/`；德国 L1 仅在取得品牌授权或平台书面许可后，才可通过本地导入脚本写入 `l1/`。

固定「旅行收纳包 × 德国」离线 `real` 夹具为 **L1=0 / L2=3 / L3=8**，其中 L2 来自真实知乎快照，L3 来自本地监管数据。`/zhihu` 只读真实 L2，`/research` 分列 L2 与 L3；Mock 走单独场景，不与真实快照混排。

## 目录结构

```
data/snapshots/
  zhihu/<查询词>.json   # 知乎站内搜索快照，文件名 = 查询词（非法字符替换为 _）
  l1/<查询词>.json      # 旧路径或同内容幂等快照；当前目录不存在
  l1/<查询词>_<时间戳>_<哈希>.json  # --versioned 版本化导入；当前目录不存在
```

知乎快照文件 schema（校验口径：`apps/api/src/crosspilot_api/services/zhihu_snapshot.py`；德国 L1 的校验、授权与哈希口径见 `apps/api/src/crosspilot_api/services/l1_import.py`）：
顶层必现 `generated_at_utc` / `source_api` / `cards[]`；卡字段对齐
`packages/contracts/evidence-card.schema.json`（六必现字段 + stance）+ `is_demo_data`，
另附快照扩展 `title` / `author_anonymous_id`（作者匿名化，合规最小集见
`apps/api/src/crosspilot_api/services/zhihu_client.py`）。摘录一律 ≤300 字符（不落全文红线）。

**治理字段（2026-11-24 新增，修复 D-09）**，由 `validate_quality.py` 对
`is_demo_data=false` 的快照强制校验：

| 字段 | 作用 |
|---|---|
| `captured_at` | API 实际检索日。**判断新鲜度一律以此为准** |
| `freshness_note` | 显式区分 `captured_at` 与 `generated_at_utc`，防止消费端用文件生成时间冒充采集日 |
| `raw_payload_ref` | 脱敏原始响应的路径 + SHA-256；无原件时须 `status: "missing"` 并说明原因与补救方式 |
| `excluded_cards` | 被排除片段的 ContentID 与原因，使"快照≠完整采集结果"可审计 |
| `completeness` | 检索次数、返回数、相关片段数、收录/排除数；引用样本量以 `cards_kept` 为准 |
| `content_sha256` | 除自身外的规范化快照内容哈希；加载时强制校验，防止治理字段或卡片被静默篡改 |

**捕获脚本修复完成（2026-11-30）**：`capture_zhihu_snapshot.py` 已在治理字段全部写入后复用 `snapshot_content_sha256(document)` 重算哈希，并新增“生成→加载”回归测试；临时快照现可通过加载器完整性校验。正式 live 捕获仍须取得 Access Secret、先 `--dry-run`，再核验端点响应；覆盖现有真实快照仍须显式 `--overwrite`。脚本会把脱敏原始响应写到 `data/snapshots/zhihu/raw/{查询词}_{captured_at}.json` 并登记相对路径与 SHA-256；该目录默认不入公开仓库。
脱敏规则：剔除作者昵称/头像/认证与精选评论，`ContentText` 按 300 字符截断，
保留 `Title`/`ContentID`/`Url`/`EditTime`/统计数以便逐字复核。

## 当前快照的合规状态（2026-11-24 更新）

- `zhihu/旅行收纳包.json` 为**真实数据**（`is_demo_data=false`）：转录自 2026-11-18
  zhihu-cli v0.6.3 的真实采集成果（消耗 3/10 次搜索额度），引文、链接、AuthorityLevel、
  赞同数、时间戳逐字保留，溯源材料见 `docs/research/CrossPilot_证据_dim04_知乎实查记录.md` §4.1。
  收录 A/B/D 三条片段（EditTime 齐备，发布日期 2026-11-11 / 2026-10-10 / 2026-07-29）；
  C/E 两条因无发布日期元数据暂不收录（不以捕获日冒充发布日），已记入 `excluded_cards`。
  片段 D 为中文二手归纳（AuthorityLevel=2 最低档），按 CONSTRAINTS 第四节仅计
  「问题来源」，不得作为德国消费者证据。
- **该快照无原始 API 响应**（`raw_payload_ref.status="missing"`）：2026-11-18 采集时
  未保存原始 JSON，且历史响应不可重放，故不可逐字复核；卡片字段的权威版本是
  `source_url` 对应的知乎页面。后续 capture 脚本已修复并会自动落盘脱敏原件，正式运行仍须先取得凭据并核验 live 端点。
- 链接为 API 原样返回；2026-11-21 匿名 curl 实测 403/超时为知乎反爬，浏览器可正常打开。
- 演示撰写的样例已迁至 `apps/api/tests/fixtures/zhihu/旅行收纳包.json`（测试专用，
  全部 `is_demo_data=true`），加载器强制同一快照文件内演示/真实标识一致、不混排。

## 德国 L1 评论快照

当前没有已授权的德国 L1 快照。Amazon.de 公开评论候选因平台使用条件禁止未经书面许可的系统性提取、数据挖掘与商业再利用而否决；自动提取的原文与元数据已删除。只有品牌授权导出或 Amazon 书面许可的数据才能通过 `scripts/import_l1_reviews.py` 写入 `l1/`，且必须提供可审计的 `authorization_ref`。导入文件中的原始 `review_id` 会原样保留到快照、API 和前端卡面，禁止用数组下标重写。人工复核可用 `stance` / `stance_note` 覆盖规则基线；快照保留最终立场、规则票、一致度、`classification_method` 与复核说明，加载时不会重新分类。规则结果同时保留 `review_required` / `review_reasons`：仅强支持可低优先级，其他结果建议人工复核；该分流不是自动接受，也不等于模型已验证。

| L1 治理字段 | 作用 |
|---|---|
| `authorization_scope` | 至少覆盖 `internal_product_validation`；模型处理、赛事演示、公开展示分别声明，复核导出不得扩权 |
| `claim_terms` | 自定义卖点的术语范围，进入快照哈希与 API/复核导出；未声明时整条回退并强制人工复核 |
| `input_sha256` | 原始导入文件指纹，用于审计数据提供方交付件 |
| `record_sha256` | 稳定内容哈希；同内容幂等、内容冲突拒写、加载时验证 |
| `version_sha256` | 包含生成时间的版本哈希；防止时间戳篡改绕过版本校验 |
| `source_snapshot_sha256` | 人工复核回导对应的父快照指纹，防止旧复核套用到新证据 |

`--versioned` 导入会生成 `<查询词>_<时间戳>_<哈希>.json`，加载最新且哈希有效的版本；最新版本损坏时显式报错，不静默回退。

## 需要更新快照时

先以真实凭据 `--dry-run` 核对请求与落盘路径，再进行 live 首跑并验证生成快照可加载；覆盖现有真实快照时须显式 `--overwrite`：

```bash
# 1. 导出凭据（developer.zhihu.com 个人中心获取 Access Secret）
export ZHIHU_ACCESS_SECRET="<你的 Access Secret>"

# 2. 预跑（零 API 调用、零写文件）
python scripts/capture_zhihu_snapshot.py --dry-run

# 3. 正式捕获，并校验落盘快照可被加载
# python scripts/capture_zhihu_snapshot.py
# 服务以 snapshot 模式启动后 GET /api/evidence?query=旅行收纳包 应返回 l2_cards
```

注意：

- 实测额度 **知乎搜索 10 次/日**（手册称 5000，差 500 倍，见
  `docs/research/CrossPilot_证据_dim04_知乎实查记录.md`），一次捕获消耗 1 次额度；额度耗尽时适配器
  抛 `QuotaExhaustedError` 并给出降级指引，**禁止静默返回空结果**（ADR-0002 决策 4）。
- 爬取红线（CONSTRAINTS 第四节）：只做实时检索 + 摘录引用（≤300 字符）+ 链接回源，
  **不建全文库**；适配器已硬实现摘录截断、作者匿名化与 PII 剔除。
- 快照有时效性：路演中必须主动说明数据截止时间（即快照 `captured_at`，**不是**
  `generated_at_utc`——后者只是转录文件的生成时间），优于被评委问出（ADR-0002 后果节）。
- 每次正式捕获会在 `zhihu/raw/` 落盘脱敏原始响应并登记 SHA-256；该目录内容属原始
  响应，受 `data/sources/*/raw/` 同类治理口径约束，公开仓库只保留脱敏衍生件。
