# 维度 03｜德国侧反馈的合法获取路径（对应清单 P0-1）

核对日期：2026-11-18；契约更新：2026-11-27；执行材料补齐：2026-11-30

## 说明：本维度能做什么、不能做什么

清单 P0-1 要求的是**一组真实的、有市场归属依据的德国侧反馈样本**。这类样本属于品牌私有或需授权取得的数据，公开调研无法代为产生。本维度的作用是：把「可以怎样合法拿到」这件事查清楚，让你方照着走，并明确标出哪些路线不可用。

**本维度不产出任何德国消费者反馈样本。清单 P0-1 的四个勾选项在本次调研后仍全部为空。**

## 3.1 四条候选路径及其许可条件

| 路径 | 能否满足「本品 + 德国归属 + 可授权」 | 许可依据与前置条件 | 评估 |
| --- | --- | --- | --- |
| **A. 品牌自有德国站评论 / 售后反馈** | **能**（最优） | 品牌作为数据控制者，自有客户反馈；需品牌书面授权用于内部分析、模型处理、赛事演示三项用途 | **推荐主路线**。市场归属由订单/店铺站点确定，不依赖语言判断 |
| **B. Amazon 官方品牌侧数据** | **能，但门槛高** | 需 Amazon Brand Registry 注册 + Brand Analytics Selling Partner API 角色[^sp]；Customer Feedback API 提供的是主题、趋势与片段，不是完整评论档案 | 仅当合作品牌本身已注册品牌并愿意授权 API 角色时可用；黑客松周期内大概率来不及 |
| **C. 第三方采集/数据集服务** | **不推荐** | 采集服务自述只采公开数据，但 Amazon 条款普遍禁止未授权自动化采集；且有公开报告称评论分页自 2026 年 5 月起需登录才能访问 | **演示阶段不采用**。与赛事「严禁批量爬取」条款叠加后风险不可控 |
| **D. 公开学术/行业数据集** | **部分可用，但不满足本品归属** | 需逐个核对数据集许可证与地域标注 | 只能作为背景参考，不能充当「本品德国反馈」 |

## 3.2 GDPR 口径：公开 ≠ 可自由处理

这是本项目最容易被忽视的合规点，须写进方案：

1. **公开可见的评论若包含个人数据，仍落入 GDPR 范围**，无论用户是否自愿公开[^zenodo]。
2. 从第三方网站（而非数据主体本人）收集个人数据时，适用 **GDPR 第 14 条的告知义务**；第 14(5) 条的「不合比例的努力」例外并非研究用途的概括豁免——波兰数据保护机构在 Bisnode 案中就以此为由对一家从公开来源抓取数据的公司作出罚款[^zenodo]。
3. 若依赖「正当利益（legitimate interests）」作为处理依据，需完成并留档**正当利益评估（LIA）**，包括目的测试、必要性测试与平衡测试[^lia]。
4. 处理前必须先确定并记录合法性基础，不能事后补justification[^lia]。

**对本项目的直接含义：**
- 路径 A（品牌自有数据）下，品牌是控制者，CrossPilot 是处理者，需要的是**数据处理协议 + 明确的用途授权**，而不是「用户点了同意上传」。
- 展示前必须去除评论者昵称、头像、主页链接等可识别信息——这与清单第三条「展示前去除可识别的个人信息」一致。
- 采用路径 C 时，第 14 条告知义务无法履行，这是比「平台条款」更难解决的问题。

## 3.3 「德语文本 ≠ 德国市场」的操作化判据

清单明确要求记录市场归属依据。建议在证据卡中固定以下字段，缺一即标为「归属不明」：

| 字段 | 可接受取值 | 不可接受 |
| --- | --- | --- |
| 站点/渠道 | amazon.de、品牌德国官网、德国经销商售后系统 | 「德语评论」 |
| 归属依据 | 订单配送国、店铺站点、受访者居住地声明 | 文本语言 |
| 采集时间 | 具体日期 | 「近期」 |
| 样本量 | 具体条数 | 「若干」 |
| 本品/竞品 | 明确标注 | 混记 |
| 原始评论 ID | 来源系统原始 `review_id`，文件内唯一 | 导入后重新编号 |
| 逐条出处 | 可打开的 HTTPS `source_url` 或授权导出记录链接 | 只有平台名称 |
| 评论日期 | `published_on=YYYY-MM-DD` | 以导出日冒充评论日 |
| 卖点归属 | 已归属相关评论 `claim_id=capacity/features/price`；相关但未归属 `claim_id=unassigned`；不相关 `relevance=irrelevant` | 全部混入同一结论或把未归属误标为不相关 |
| 许可范围 | 内部分析 / 模型处理 / 赛事演示 / 公开展示（分别记录） | 「已授权」 |
| 授权依据 | 可审计 `authorization_ref`（合同号、导出记录号或书面许可编号） | 非空但无法追溯的说明 |

## 3.4 清单各项当前状态

| 清单项 | 状态 | 阻塞原因 |
| --- | --- | --- |
| 拿到至少一组真实反馈并记录归属依据 | **未满足** | 无品牌授权数据源；需你方对接品牌方 |
| 标明本品还是竞品 | **未满足** | 依赖上一项 |
| 确认四类许可范围并分别记录依据 | **未满足** | 内部产品验证、模型处理、赛事演示、公开展示四类；需品牌方书面授权，建议同时签数据处理协议 |
| 选取容量/便携相关原文并写明能/不能说明什么 | **未满足** | 依赖上一项 |

**开工判据判定：** 清单写明「没有合格的德国侧反馈时，不将真实跨市场证据对照标为通过」。按当前证据，**该项不通过**。

## 3.5 可执行的解除路径（按优先级）

1. **本周内**：向目标合作品牌提出三项请求——① 一组德国站真实反馈导出（含站点与时间字段）；② 书面授权书，分列内部产品验证、模型处理、赛事演示、公开展示四类用途；③ 脱敏后的商品资料。这三项同时也解决 P0-3 的第二个勾选项。
2. **若品牌方无法提供**：可做访谈取证，由运营或其德国渠道伙伴提供 3–5 条有明确来源记录的售后反馈转述，按 3.3 的字段登记并标为「间接转述」。间接转述不是 L1 一手评论，不能通过 n≥30 的偏好判定门禁，只能用于形成访谈问题或原型测试任务。
3. **两条都不成立时**：真实快照继续展示「证据不足」，并主动说明尚无授权德国 L1；真实知乎 L2 与 L3 仅作线索和语境。「样本分歧／有限支持」等 Mock 场景单独展示并显式标注，不得与真实快照混排。

## 3.6 可直接转发给品牌方的数据请求包

请求文本：

> 请为 CrossPilot 提供一组真实德国市场消费者评论，用于「旅行收纳包 × 德国站详情页卖点」上线前验证。请按每个活跃卖点分别提供至少 30 条去重后、具有明确支持或反对极性的评论；若同时验证容量、功能、价格三个卖点，建议合计约 90 条，另保留不相关与相关但未归属评论，不要只挑选好评。每条需含原始 `review_id`、原文摘录、HTTPS 来源链接、评论日期、语言；已归属相关评论请标注 `capacity`（容量）、`features`（功能）或 `price`（价格）；产品相关但尚未归属的评论可留空，由导入器标记 `unassigned`；不相关评论标 `relevance=irrelevant`。请不要提供评论者姓名、邮箱、电话、地址或头像。市场归属请用店铺站点/订单配送国证明，不能用德语文本代替。授权需分列内部产品验证、模型处理、赛事演示和公开展示范围，并提供可审计的 `authorization_ref`。

交付物：

1. CSV 或 JSON 评论文件，表头与导入要求见 `docs/checklists/CrossPilot_接入数据与启用前操作清单.md` 路径 B2。
2. 授权说明、`authorization_ref` 与 `authorization_scope`；至少声明 `internal_product_validation`，模型处理/赛事演示/公开展示分别勾选。仅授权内部验证时，评论不得进入公开仓库或公开展示，`data/snapshots/l1/` 默认被 Git 忽略。
3. 商品资料：标题、ASIN/商品 ID、变体、上架状态、当前详情页首屏卖点、目标决策日期。
4. 数据范围说明：导出日期、覆盖时间、站点、样本量、是否包含全部差评/退货反馈；请尽量按星级、时间与商品变体分层，并附采样框及去重后每个卖点的支持/反对/无极性计数。

### 3.6.1 离线 JSON / CSV 交付模板

优先使用工作台 `/workbench?scenario=real` 导出的 `crosspilot-l1-import-template.json`，它会保留当前查询词与自定义卖点术语。离线交付时按下列结构补齐；尖括号内容只是占位说明，**不得直接导入**。

```json
{
  "schema_version": 1,
  "query": "旅行收纳包",
  "market": "de",
  "source_id": "<品牌德国站导出>",
  "authorization": "<授权说明>",
  "authorization_ref": "<合同号或导出记录号>",
  "authorization_evidence_sha256": "",
  "authorization_reviewed_by": "",
  "authorization_reviewed_at": "",
  "authorization_scope": ["internal_product_validation"],
  "claim_terms": {},
  "is_demo_data": false,
  "cards": [
    {
      "review_id": "<来源系统原始评论 ID>",
      "excerpt": "<脱敏原文摘录，不超过 300 字符>",
      "source_url": "<HTTPS 原文页或授权导出记录链接>",
      "published_on": "YYYY-MM-DD",
      "language": "de",
      "relevance": "relevant",
      "claim_id": "capacity"
    }
  ]
}
```

`relevance=irrelevant` 时不填 `claim_id`；产品相关但无法归属时填 `claim_id="unassigned"`。首轮交付不要求品牌方填写立场；立场、复核说明和 `classification_method` 由 `/review` 人工复核后回导。自定义卖点的术语只放在顶层 `claim_terms`，不要写进每张卡。

CSV 最小表头如下，保存为 UTF-8 BOM；顶层授权字段通过命令参数传入。

```text
review_id,excerpt,source_url,published_on,language,relevance,claim_id
```

```bash
.venv/Scripts/python.exe scripts/import_l1_reviews.py \
  --input brand-de-reviews.csv --query "旅行收纳包" \
  --source-id "brand-de-export" \
  --authorization "品牌授权导出，仅内部产品验证" \
  --authorization-ref "AUTH-2026-001" \
  --authorization-scope internal_product_validation \
  --dry-run
```

授权证据复核完成后，再带 `--authorization-evidence-sha256`、`--authorization-reviewed-by`、`--authorization-reviewed-at` 重跑 dry-run；确认摘要、重复簇和逐卖点计数无误后才去掉 `--dry-run`。若授权包含模型处理、赛事演示或公开展示，分别追加对应的 `--authorization-scope` 值，不得只写“已授权”。

### 3.6.2 采样旁表

当前证据卡契约没有星级和变体字段，数据提供方须另交一张旁表，不能从评论文本猜测。旁表与评论文件通过 `review_id` 一对一关联，不进入公开仓库。

```text
review_id,product_id,variant,star_rating,market_basis
```

| 字段 | 填写要求 |
|---|---|
| `review_id` | 与评论文件完全一致，文件内唯一 |
| `product_id` | 品牌商品 ID 或 ASIN；混合商品时必填 |
| `variant` | 颜色/尺寸/套装等变体；未知填 `unknown` |
| `star_rating` | 1–5 的原始星级；未知留空，不推断 |
| `market_basis` | 如 `amazon.de`、`order_shipping_country:DE`；不能用“德语”代替 |

采样时按 `claim_id × stance × published_month` 生成确定性清单，并用旁表复核星级、变体与月份分布；旁表不改变 n≥30 门禁，也不得用于挑选有利评论。

### 3.6.3 授权与数据处理确认单

由品牌数据控制者与项目负责人填写，合规负责人确认后作为 `authorization_ref` 对应的证据文件：

- 双方主体与联系人：数据控制者、处理者、授权签字人、项目复核人。
- 数据范围：商品 ID/ASIN、站点、导出日期、覆盖期间、评论条数、是否含全部差评与退货反馈。
- 用途范围：`internal_product_validation`、`model_processing`、`contest_demo`、`public_display` 四项分别勾选；未勾选即不授权。
- 模型处理：若勾选，记录服务商、部署区域、是否保留输入、分包处理者与跨境传输结论。
- 隐私处理：确认交付文件已去除昵称、头像、邮箱、电话、地址；确认是否需 DPA、LIA 或第 14 条告知安排。
- 留存与删除：原始导出、脱敏快照、复核回导、运营归档分别保留期限、到期删除责任人与删除证明方式。
- 交付边界：默认仅本地保存，`data/snapshots/l1/` 与 `data/reports/l1/` 不入公开仓库；公开展示或提交前重新核对 `contest_demo` / `public_display`。
- 回传与签署：约定加密回传方式、授权编号、签署日期、授权期限与撤销/变更联系人。

## 3.7 跨境运营试用执行包

**前置条件**：授权 L1 已通过 dry-run 并导入；`real` 场景只含真实卡；运营本人是品牌负责人、德国站运营或跨境代运营，不能由 Agent 代填。

**建议时长**：30–45 分钟；若包含同组原型测试，另预留 45–60 分钟。

**人员与物料**：1 位真实运营、1 位观察记录人、5–8 位同一组目标参与者；两套仅变量不同的原型（多隔层版 / 开放空间版）、相同装载物品与重量/件数清单、计时器、观察表、参与者同意说明。装载量和成功判据必须在测试前由商品负责人确定，不能看到结果后修改。

1. **先独立记录初始判断**：在查看证据前写下当前首屏卖点、保留/修改/暂停决定及理由。
2. **核对证据出处**：打开 `/workbench?scenario=real`，逐条查看活跃卖点的独立判定；每个卖点至少核对一组真实 `review_id: source_url`，并检查市场、日期与 `authorization_ref`。
3. **做出运营决定**：对每条活跃卖点写「保留 / 修改 / 暂停」及依据；明确哪些来自 L1、哪些只是 L2/L3 待验证问题。
4. **处理样本分歧**：对存在分歧的卖点执行同组原型测试——同一测试组/参与者分别使用多隔层版和开放空间版，逐条件记录装什么、怎么取、哪里麻烦；不把 Agent 推断当运营意见。参与者顺序按 AB/BA 平衡，避免所有先试同一版本。
5. **逐卖点回填真实轮次**：在工作台为每条活跃卖点保存一轮 `real` 场景记录，引用该卖点真实 `review_id: source_url`，确认 `market=de` 与当前 `l1SnapshotSha256`，填写观察、决定、理由、下一步与负责人，由运营本人确认。
6. **归档并复核门禁**：在 `/history` 导出 `crosspilot-validation-rounds.json`，先 dry-run 再正式归档；运行 `scripts/audit_case.py` 确认达到 `trial_complete`。`/history` 的运营总结表单可另存为交接说明，但单独导出总结表不会计入 readiness。

同组原型观察表至少记录：`groupId`、匿名 `participantCode`、测试顺序、条件版本、装载物品与数量、装载耗时、取物耗时、错误/求助次数、麻烦点原话、成功与否、观察人。参与者同意说明需覆盖测试目的、匿名编号、可随时退出、不收集联系方式和影像默认不录制；最终观察表不得包含真实姓名或联系方式。


```bash
.venv/Scripts/python.exe scripts/import_validation_rounds.py \
  --input crosspilot-validation-rounds.json --dry-run
.venv/Scripts/python.exe scripts/import_validation_rounds.py \
  --input crosspilot-validation-rounds.json
.venv/Scripts/python.exe scripts/audit_case.py --query 旅行收纳包 --require-trial-complete
```

**验收证据**：试用日期、真实运营角色、真实商品与市场、每条活跃卖点至少一组证据 ID/链接、改动过的卖点决定、原型观察、已确认 `real` 轮次及归档、`trial_complete` 审计结果、下一步负责人。缺少任一项即保持「待执行/待确认」。

## 3.8 当前外部阻塞

- 品牌数据请求包尚未收到回复，`data/snapshots/l1/` 仍为空。
- 尚未指派真实运营负责人，`/history` 没有可核验的真人试用记录。
- 在两项输入到位前，P0-1 与 P0-3 均不得标为通过。

[^sp]: Data available through the Amazon Selling Partner API — AWS Prescriptive Guidance. 2026-11-18 读取. https://docs.aws.amazon.com/prescriptive-guidance/latest/strategy-gen-ai-selling-partner-api/data-sp-api.html
[^zenodo]: Freedom to Share: How Government's Data Sharing Policies Concerning Publicly Available Data Impact Academic Research and Journalism in the Public Interest. Creative Commons / Zenodo. 2026-11-18 读取. https://zenodo.org/records/7755348
[^lia]: Legal Bases for Processing: When You Can Use Personal Data. Bastion. 2026-10. 2026-11-18 读取. https://bastion.tech/learn/gdpr/legal-bases-for-processing
