# CrossPilot 2.0

**出海卖点的上线前尽职调查工作台。**

CrossPilot 帮准备进入德国市场的中国消费品牌，在商品详情页上线前回答一个问题：

> 这个卖点有没有真实用户证据支持？下一步该验证什么？

它不生成“德国消费者喜欢什么”的笼统结论，而是把证据分层、保留出处，并把证据不足转成可执行的下一步。

## 产品重点

- **三栏工作台**：左侧填写卖点假设，中间查看支持、反对、不相关与未归属证据，右侧生成验证计划。
- **假设驱动**：支持预置假设和本地自定义假设，每条假设独立判定，不把商品整体情绪冒充卖点结论。
- **证据分层**：L1 消费者反馈、L2 知乎从业经验、L3 监管/贸易/学术语境分开处理。
- **可追溯判定**：同立场去重后，按卖点统计样本并进行 Wilson 区间估计，输出缺少有效数据、有限支持、多数反对、样本内分歧四种状态。
- **下一步行动**：证据不足或存在分歧时，生成访谈问题、同组双条件原型测试和两版待测试文案。
- **诚实边界**：演示评论明确标为模拟示例；非随机样本不可直接外推总体，也不声称市场效果。

| 层级 | 证据 | 用途 |
|---|---|---|
| L1 | 德国消费者一手反馈 | 唯一能支撑消费者偏好结论，须通过样本与复核门禁 |
| L2 | 知乎中文从业经验 | 只产出待验证问题，不参与偏好判定 |
| L3 | 监管、贸易、学术语境 | 只提供背景与约束 |

当前固定演示场景为“旅行收纳包 × 德国市场 × 详情页首屏”：

| 场景 | 内容 |
|---|---|
| `real` | 真实知乎快照与 L3 数据；德国 L1 仍为零样本，显示证据不足 |
| `limited` | 模拟 L1/L2，展示分组、区间与验证计划；单卖点样本不足时不冒充支持结论 |
| `conflict` | 模拟 L1/L2，展示正反原文、未归属证据与原型测试方向 |

真实 L1 仅接受品牌授权导出或平台书面许可，不从公开页面自动抓取。当前真实案例与运营试用尚未完成。

### 验收口径

```bash
# 第一阶段：真实案例证据链完成
.venv/Scripts/python.exe scripts/audit_case.py --query "旅行收纳包" --require-ready --json

# 第二阶段：真实案例 + 运营试用闭环完成
.venv/Scripts/python.exe scripts/audit_case.py --query "旅行收纳包" --require-trial-complete --json
```

当前实测为 `blocked`，两条命令均返回非零；取得授权德国 L1、完成复核与样本门禁，并执行冲突卖点同组双条件原型及运营试用后，才可通过对应门禁。

## 快速使用

要求：Python 3.12+、Node.js `^22.22.3 || ^24.15.0 || >=26.0.0`、Git Bash（Windows）。

```bash
git clone https://github.com/SilverBullet-Yu/crosspilot.git
cd crosspilot

# 安装依赖并生成 .env 记录模板（脚本不会自动加载 .env）
bash scripts/bootstrap.sh

# 启动前端：默认读取本地 fixtures，不需要后端、网络或凭据
bash scripts/dev.sh web
```

打开 <http://localhost:3000>：

| 页面 | 地址 | 用途 |
|---|---|---|
| 产品概览 | `/` | 产品介绍与判定公式演示 |
| 卖点验证工作台 | `/workbench?scenario=real` | 查看真实快照与证据不足状态 |
| 演示场景 | `/workbench?scenario=limited`、`/workbench?scenario=conflict` | 体验模拟证据与验证计划 |
| L1 人工复核 | `/review` | API 模式下复核授权评论并导出 JSON |
| 历史验证项目 | `/history` | 回看本地验证轮次、运营记录与 readiness 门禁 |
| UI 组件库 | `/ui` | 查看设计 tokens、组件状态与新增内容边界 |

如需连接真实后端，另开终端运行：

```bash
bash scripts/dev.sh api
NUXT_PUBLIC_API_BASE=http://localhost:8000 bash scripts/dev.sh web
```

### 接入授权德国评论（可选）

1. 在工作台导出“L1 数据导入模板”。
2. 由数据提供方补齐真实来源、授权依据和评论。
3. 先 dry-run，确认无误后正式导入：

```bash
.venv/Scripts/python.exe scripts/import_l1_reviews.py \
  --input reviews.csv --query "旅行收纳包" \
  --source-id "brand-export-2026-11" \
  --authorization "品牌授权导出，仅内部验证" \
  --authorization-ref "brand-export-2026-11" \
  --authorization-scope internal_product_validation --dry-run
```

去掉 `--dry-run` 后写入本地快照。每条评论必须保留原始 `review_id`、原文、日期、来源与授权信息；相关评论需归属 `claim_id`，不相关评论单独标记。详细字段、复核回导与采样说明见 [接入清单](docs/checklists/CrossPilot_接入数据与启用前操作清单.md)。

### 提交前自检

```bash
bash scripts/check.sh      # ruff + mypy + 后端测试 + Schema/演示/fixtures 复现 + 9 个数据源校验
bash scripts/check_web.sh  # vue-tsc + 前端生产构建 + 102 项 SSR 断言
```

> 克隆后完整数据自检可能提示两类预期缺项：MARC 主表因许可禁再发布、不随仓库分发；OpenAlex `raw/` 页面默认不入库，质量校验会报告无法独立复核。它们不代表已跟踪主表损坏，但公开检出不能完成全部 raw 完整性验证。

## 更多资料

- [当前状态与交接](docs/status/STATUS.md)
- [演示 Runbook](docs/demo/演示说明.md)
- [文档总索引](docs/README.md)
- [数据与许可](data/sources/README.md)

代码采用 [MIT License](LICENSE)；数据按各来源许可使用。
