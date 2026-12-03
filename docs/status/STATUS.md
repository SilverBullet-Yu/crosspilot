# 交接状态页

**唯一事实来源。** 接手第一件事读本页，交班最后一件事更新本页。

> 本文件位于仓库内 `docs/status/`；文中 `apps/`、`docs/`、`data/`、`scripts/` 等路径均相对仓库根目录。
>
> 2026-11-25 工作区整理：GitHub 开发区统一为 `crosspilot/`，交接材料移至 `handover/`；本页后续项目状态仍需当值负责人按最新代码复核。
>
> 2026-11-26 托管状态：GitHub public 仓库 <https://github.com/SilverBullet-Yu/crosspilot>，main 已推送，CI 首跑 success。
>
> 2026-11-26 文档归位：交接材料自仓库外 `handover/` 迁入 `docs/`（status / checklists / requirements / research / reports），随仓库分发。

## 2026-12-03 当前基线

- **前端代码**：GitHub `main` 已含 `8a54534`。六个产品入口为 `/`、`/zhihu`、`/workspace`、`/research`、`/projects`、`/embed`；兼容 `/workbench`、`/history`，保留 `/review` 和 `/ui` 工具。
- **真实与演示分开**：`real` 固定离线快照 L1=0、L2=3、L3=8，三个预置卖点均为证据不足。知乎带入来源不参与偏好判定，Mock 与真实快照不混算。知乎实时检索、官方小分栏接入、新建项目保存不属于本轮已交付能力。
- **验证**：本地生产构建、SSR 118/118、Vitest 48/48 与 Chromium 22/22 通过（浏览器套件使用 Mock API）。后端和数据基线见下表。
- **未完成或未核验**：授权德国 L1、真实运营试用与目标域 LLM 评测未完成，真实案例仍为 `blocked`。本轮未验证知乎 live、真实端到端业务链或公网 Demo；源代码已推送与服务已部署是两件事。

## 此前更新（历史记录）

2026-11-29 更新（**全项目审计与修复 + 待办处置 + 第一性原理全量核查/对抗审查**：完成后端、前端、数据脚本、契约、CI 与文档四路审计，修复证据包络信任降级、L1 复核血缘、知乎快照原始响应校验、PII 共享检测、原子/追加式数据留痕、fixture 漂移检查、UI 键盘与焦点行为、SSR 门禁误判等问题；新增 10 张主表 manifest 行数核对与 PII 残留扫描。本轮将 Safety Gate 官方 `<reference>` 持久化进主表 `source_url`，运行期移除 raw 依赖与未验证推导 URL，缺失或异常链接 fail-closed；新增演示数据确定性清单与 SHA-256 复现门禁，前端 fixtures 绑定同一哈希。全量核查确认演示链路可条件放行，但发现数据脚本失败仍成功、前端验证标签页失效、契约约束漂移、授权信任根自证、readiness 状态/范围语义缺口等 P0/P1 待处理项，真实案例完成与公开部署暂不放行。`check.sh` 七道全绿：ruff、mypy strict（27 文件）、**400 测试**、演示数据/fixtures 复现校验、9 来源结构/时间覆盖/质量校验；`check_web.sh` 类型检查、生产构建与 **100/100 SSR 断言**通过；三份 fixtures 与 API 一致，`pip check` 无冲突。真实德国 L1、真人运营试用与 LLM 真实评测仍未完成；依赖漏洞、部署边界、性能与许可口径等列入待负责人决策，不以测试通过替代外部验收） ｜ 当值：待指派 ｜ 距提交截止（12-07 10:00）**8 天**

**功能验收更新：2026-11-30（功能验收、可访问性与 CI 收口）**：新增 Vitest 纯函数测试与 Playwright Chromium E2E，并纳入 CI；修复夜间模式辅助文字对比度、`html lang`、meta description、Logo/主题按钮可访问名称、证据区域与引导弹窗语义，新增 `robots.txt` / `llms.txt`。浏览器实测工作台假设编辑/自定义创建/行动勾选/轮次草稿/运营记录持久化与隐私拦截，390px 下五个页面无横向溢出；Lighthouse 桌面快照的可访问性、最佳实践、SEO、代理可访问性树均为 100。CI 的 Ruff 调用改为 Python 模块入口并输出 GitHub 注解，5 个带 shebang 的 Python CLI 脚本补齐可执行模式，解决 Linux `EXE001`。当前 `check.sh` 八道全绿（Ruff、mypy strict 27 文件、**451 测试**、Schema、演示/fixtures、9 来源结构/时间/质量）；`check_web.sh` 通过 vue-tsc、生产构建与 **118/118 SSR**；前端单元 **48/48**、Chromium E2E **10/10**。`main` 已推送并与 `origin/main` 同步，最新 CI `api` / `web` 均 success。真实德国 L1、人工复核/样本门禁、真人运营试用与 LLM 真实评测仍未完成，readiness 保持 `blocked`。

**开发文档全量复核与 Git 整理（2026-11-30）**：完成根 README、`docs/`、数据源说明、ADR、需求、演示、研究、设计规范与环境模板的全量复核，修正授权证据复核门禁、API 包络字段、conflict 34 张卡、Comtrade/DeepL/eBay 的实现边界、GERestaurant/USAGE 保守许可、GDELT `34/730=4.7%` 覆盖、Amazon 整片重下、失效路径与来源时效口径；`.gitignore` 补齐运营/轮次 pending 草稿。临时复现确认 `capture_zhihu_snapshot.py` 在治理字段写入后未重算 `content_sha256`，生成快照无法加载，当时已列为 P1 阻塞并禁止 `--overwrite`；该缺陷已在下一轮修复。本轮 `check.sh` 八道全绿（Ruff、mypy strict 27 文件、**451 测试**、Schema、演示/fixtures、9 来源结构/时间/质量）；`check_web.sh` **118/118 SSR**；Vitest **48/48**；E2E 首次默认 8 worker 有 1 项超时，单项与完整串行复跑均 **10/10**。GitHub API 确认当前已推送提交 `0120372` 的 `api` / `web` CI 均 success；本地与 `origin/main` 同步，工作区干净。42 个 Markdown 文件相对链接与标题锚点零断链；真实案例 readiness 仍 `blocked`，`--require-ready` 返回 1。

**历史更新：2026-11-30（两路执行：工程收口 + 真实案例材料）**：A 路修复知乎捕获脚本在治理字段写入后未重算 `content_sha256` 的缺陷，复用加载器算法并补“生成→加载”回归；`check.sh` 八道全绿（Ruff、mypy strict 27 文件、**452 测试**、Schema、演示/fixtures、9 来源结构/时间/质量），`check_web.sh` 通过 vue-tsc、生产构建与 **118/118 SSR**，Vitest **48/48**，Chromium E2E 串行 **10/10**。B 路在 `docs/research/CrossPilot_证据_dim03_德国反馈获取路径.md` 补齐离线 JSON/CSV 模板、采样旁表、授权与数据处理确认单、运营现场分工和同组原型观察表；未生成或伪造真实 L1、运营轮次和评测报告。GitHub API 确认上一已推送提交 `0120372` 的 `api` / `web` CI 均 success；该轮代码与文档改动已纳入数据/代码提交 `57c8b0c`。真实案例 readiness 仍 `blocked`；赛事规则要求网页类提供公网可访问 Demo，托管按 2026-11-30 负责人指示视为已处理，不再列为项目阻塞，实际提交链接由负责人维护。

**阻塞复检（2026-11-30，提交前快照）**：知乎 capture `--dry-run` 成功且零写入；`plan_l1_sample.py`、`eval_stance_baseline.py --dataset l1 --query`、`audit_case.py --require-ready` 均按预期返回 1，失败原因均为缺少授权德国 L1。`data/snapshots/l1/`、`data/validation_rounds/`、`data/reports/l1/` 仍不存在，`_eval_cache` 为空；知乎与 LLM 等凭据均未配置，`.env` 不存在。Qoder Sites 当前账号没有 CrossPilot 站点，本地也无 `.qoder.site` 描述符；公网 Demo 托管按负责人指示视为已处理，不再列为阻塞，实际提交链接由负责人维护。`main` 与 `origin/main` 均为 `0120372`，工作区含 30 个待提交文件；真实 L1、运营试用、模型实测与外部凭据仍是剩余阻塞。

**公开德国 L1 数据复检（2026-11-30）**：未找到同时满足“德国市场 + 旅行收纳包 + 逐条日期 + 原始评论 ID/出处 + 允许公开展示”的开放许可数据集。Amazon Reviews 2023 为 Apache-2.0，但官方字段无 marketplace/language，数据为 Amazon.com 美国站；MARC 含德语商品评论，但研究许可禁止重发布且无逐条日期；Amazon Customer Reviews PDS 虽含 marketplace/review_date，但公开卡片仍为学术研究用途并限制重发布。非商业不自动豁免平台条款、著作权或 GDPR。坚持不取得品牌授权时，可行替代是自行招募德国用户并取得明确同意后收集一手反馈，或把案例切换到已有开放许可覆盖的市场/品类；否则保持真实 L1 blocked。

**无授权自动化路线复检（2026-11-30）**：① **美国 Amazon Reviews 2023**：Apache-2.0、可自动下载、含商品 ID/时间戳/评论文本，已接入试点；但官方无 marketplace/language，只能作为美国案例，不能冒充德国。② **中国京东评论数据集**：ModelScope `DAMO_NLP/jd` 标 Apache-2.0，含商品 ID、评论时间戳、标题、正文与评分，可自动获取；但数据为 2011–2014 中国电商，需整体切换目标市场与品类。③ **Steam 官方评测 API**：可自动分页获取评测、语言、时间与推荐 ID，但仅适合游戏/软件数字产品，且 API 条款与订户协议仍限制内容使用和公开展示，不能直接当作自由许可数据。④ **德国/欧盟开放 L2/L3**：Safety Gate、Comext、Eurostat、OpenAlex、GDELT 等可自动采集，但只能提供语境与待验证问题，不能替代 L1 偏好证据。结论：不改案例就没有满足条件的自动化 L1 路线；改市场/品类则可走美国或中国开放数据集。

**美洲/东南亚路线复检（2026-11-30）**：美洲方面，美国 Amazon Reviews 2023（Apache-2.0）仍是首选；巴西 Olist 数据集为 CC BY-NC-SA 4.0，含 2016–2018 真实匿名订单、`review_id`、评论时间与商品表，可自动下载用于非商业案例，但评论是订单级、一个订单可能多商品，且无公开评论永久链接，需按数据集引用并履行署名/相同方式共享。墨西哥、阿根廷、智利未核到同时满足开放许可、商品归属、日期和原始出处的公开评论集；Mercado Libre 官方 API 需开发者/OAuth 授权，第三方抓取件不算开放数据。东南亚方面，Lazada/Shopee 官方开放平台需开发者账号、应用审核和 API 凭据，不等同于无需授权；公开 GitHub/Kaggle 评论集多存在许可不明、缺原始链接或仅情感标签的问题。已核到的印尼时尚评论集仅 2,000 条，含 `review_id`/日期/商品名，但许可与来源未确认，不作为正式 L1。结论：绝对无需账号/授权时，优先美国 Amazon Reviews 2023；能接受非商业 ShareAlike 时，可增加巴西 Olist；东南亚暂无可直接复用路线。

**历史更新：2026-11-30（美国/巴西公开数据获取与入库）**：新增 `amazon_us_travel` 与 `olist_brazil` 两个 L1 数据源。美国从 Amazon Reviews 2023 的 Amazon_Fashion 完整 raw（约 2.5GB）中按商品元数据关键词与排除词筛出 **2,550 条评论 / 774 商品**，覆盖 2021-01 至 2023-08，时间密度 81.8%；巴西 Olist Version 2 全量 9 个 CSV 落盘，评论主表 **98,410 行**、评论—商品映射 **101,388 行**，实际评论日期 2016-10 至 2018-08。两国均已完成 provenance、manifest、README、PII 清洗与 raw 哈希校验，并登记 REGISTRY；Olist 按 CC BY-NC-SA 4.0 非商业/署名/相同方式共享执行。`check.sh` 八道全绿（Ruff、mypy strict 27 文件、**454 测试**、Schema、演示/fixtures、**11 来源**结构/时间/质量）。两国数据均未接入德国证据 API，真实德国 L1 仍为零样本。数据/代码提交 `57c8b0c` 已推送；首次 CI 的 `api` job 因新增脚本缺少可执行位触发 `EXE001`，已在提交 `52f042a` 修正，该提交 CI `api` / `web` 均 success（2026-12-01 确认）。L3 深度安全审查 0 findings。
**历史更新：2026-12-01（Git 同步收口与剩余风险处置）**：确认修复提交 `52f042a`（把 `fetch_amazon_us_travel.py` / `fetch_olist.py` 的 Git 模式改为 `100755`，消除 Linux Ruff `EXE001`）已推送至 `main`，其 GitHub Actions `api` / `web` 两个 job 全部步骤通过。直连 GitHub 存在连接重置与 schannel 中断，已在仓库级 `.git/config` 固化 `http.proxy` / `https.proxy`（`http://127.0.0.1:7897`）、`http.sslBackend=openssl`、`http.version=HTTP/1.1`、`http.postBuffer`，普通 `git fetch` / `git push` 不再需要手工附加 `-c` 参数（走 openssl 仍偶发 TLS EOF，脚本默认重试 2 次）（改动前备份于 `.git/config.bak-2026-12-01`，不入库；全局 `~/.gitconfig` 未改）。新增 `scripts/git_sync.py`（代理端口自动探测与 fetch/pull/push 封装，支持 `--proxy-port` / `--direct` / `--print`）与 `scripts/ci_status.py`（只读 GitHub API 查询 CI 结论，`--sha` 走 `head_sha` 精确过滤，替代本机缺失的 `gh` CLI，最新运行失败时返回退出码 1）；两脚本在 Ruff 默认与严格两套配置下零告警，实跑通过。原先待定的 CI 结论共 7 处已落定为具体提交号与 success 结论。真实德国 L1、人工复核/样本门禁、真人运营试用与 LLM 真实评测仍未完成，readiness 保持 `blocked`。
**历史更新：2026-12-01（Ruff 配置统一）**：此前仓库内 Ruff 实际生效两套互不包含的规则集——`apps/api` 用 `E,F,I,UP,B`（147 条，line-length 100），`scripts` 与 `data/sources/_scripts` 因仓库根无配置而落到 Ruff 0.17 默认集（407 条，line-length 88）；两套冲突，`ISC004` 等从未约束过 `apps/api`，`E402`/`E501` 从未约束过脚本目录。已新增仓库根 `ruff.toml` 作为唯一来源：显式列出两套并集 440 条规则代码、line-length 100、target py312，并声明 isort 第一方包识别（`known-local-folder`/`known-first-party`，替代原先由 `apps/api/pyproject.toml` 包布局隐式提供的推断）。`apps/api/pyproject.toml` 删除 `[tool.ruff]`，CI 与 `scripts/check.sh` 均改为显式 `--config ruff.toml`。按“不降低任何目录现有强度”处理：`apps/api` 的 82 处（ISC004 73、I001 2、FURB162 4、PERF102/C405/PIE808/PYI034/SIM102 各 1）完成修正，其中 ISC004 由 Ruff 自动加括号、FURB162 改用 Python 3.11+ 原生支持的 `fromisoformat`（已实测 `Z` 后缀等价）；`scripts`/`data/sources/_scripts` 的 103 处 E402/E501 因 `sys.path` 注入与长 SQL 字面量属结构性约束，做显式 `per-file-ignores` 豁免（这两条在统一前不在任何生效规则集中，豁免不损失强度）。本机 Ruff 由 0.17.5 升至 lock 锁定的 0.17.6，与 CI 同版本。`ruff check apps/api scripts data/sources/_scripts` 零错误，pytest 454 项与 mypy strict 27 文件全绿；逐项核对清单见 `docs/reports/CrossPilot_2.0_Ruff配置统一与改动核对清单.md`。真实德国 L1、人工复核/样本门禁、真人运营试用与 LLM 真实评测仍未完成，readiness 保持 `blocked`。

---

**历史更新：2026-12-01（剩余风险处置）**：`data/test/` 已核对为可追踪的脱敏离线 UI 回归样本与验收清单（JSON/CSV 各 8 条，README 明确美国样本不得冒充德国 L1、不得直接导入德国快照），当时已加入 Git 暂存区、未提交；后续已由 `5ca8b2d` 纳入跟踪。`ruff.toml` 与 `docs/development.md` 已补充维护约束：升级 Ruff 后必须人工审查新增规则、同步规则清单并通过本地与 CI 门禁；不改 `apps/api/requirements.lock`，本机版本变化不入库。JSON/CSV 对齐检查、`ruff check --config ruff.toml apps/api scripts data/sources/_scripts` 与 `pytest apps/api -q` 均通过（454 passed）；pytest 仍有既有 Starlette 弃用警告。

## 一、一句话现状

**证据方法链已贯通，真实德国消费者闭环仍未完成**：L3 监管语境（Safety Gate 519 条）+ L3 贸易语境（Comext HS4202 中国→德国，2025 年 9.50 亿欧元）+ L2 中文侧（真实采集片段快照 + 双语检索式）+ 按卖点假设独立判定 + 跨来源待验证问题 + 立场基线**双域评测**（餐厅 0.610 / 商品域 MARC 0.580）。授权 L1 的规则票已按卖点术语选择相关从句，未命中时回退整条并强制复核；该卖点级规则尚未独立评测。德国 L1 仍为零样本；Amazon.de 公开评论候选因使用条件禁止未经书面许可的系统性提取、数据挖掘与商业再利用而否决，自动提取数据已删除。真实案例 readiness CLI/API 已上线并返回 `snapshot_sha256` 与 `rounds_archive_sha256`，支持用活跃 `claim_id` 集合审计自定义-only 案例；授权证据 SHA-256、复核人与有效复核日期必须齐全，且只证明本地声明已复核，不独立验证授权真实性；人工复核仅认可 `manual + review_required=false + 非空说明`，规则低优先级与 LLM 不得绕过；当前实测 `blocked`。自检 **454 项后端测试、48 项前端单元测试、118/118 SSR 断言、10/10 Chromium E2E、11 来源合规全绿**。**剩余阻塞：取得品牌授权评论或 Amazon 书面许可、完成复核与样本门禁、执行运营试用**。

## 二、当前阶段

| 项 | 状态 |
|---|---|
| 阶段 | 证据方法链与演示场景就绪；真实德国 L1 待授权，运营试用待执行 |
| 代码状态 | ✅ 检索、证据 API、演示状态、知乎适配器、立场基线、**前端六页离线流程与工作台**、判定链（Wilson/去重/四态/卖点级 claim_decisions）、**德国 L1 本地导入（强制授权依据、结构化用途范围、SHA-256 防覆盖）**、**人工立场覆盖（复核说明必填）与规则票保留**、**卖点级规则票与回退复核**、**保守规则复核分流**、**结构化 L1/L2 跨来源对照**、**不相关评论与相关但未归属评论独立保留**、**当前假设动态验证计划**、**本地自定义假设与 claim_id 归属**、**假设编辑与行动勾选本地持久化**、**假设级验证轮次与历史回看**、**version 2 同组双条件原型观察**、**轮次 CLI 校验与不可变归档（跨文件 ID 唯一）**、**真实案例 readiness CLI/API（活跃卖点范围）**、**本机 L1 人工复核队列**、**案例证据包导出**、**本地运营试用表单（含完整性校验）**、**项目级设计规范与 Cp* UI 组件库**已实现；六页改版本轮验证限离线快照及 Mock API；❌ 授权德国评论入库、服务端项目/权限持久化、服务端实验结果回填（P1）、真人运营试用未完成 |
| 自检 | `bash scripts/check.sh` 八道全绿：ruff + mypy strict（27 文件）+ **454 测试** + Schema 契约指纹 + 演示/fixtures 复现 + 结构校验（**11 来源**）+ 时间覆盖 + 质量；前端 `check_web.sh` 通过 vue-tsc、生产构建与 **118 断言**；Vitest **48 项**、Playwright Chromium E2E **22 项**（Mock API） |
| 数据区 | `data/sources/` **11 来源**：记录/评论级 **143,233** 行（主表口径 167,292；全部 CSV 行 269,913）；`data/snapshots/zhihu/` 含真实知乎快照；`data/snapshots/l1/` 当前不存在 |
| 注册表 | **20 项**（2026-11-30 新增 amazon_us_travel / olist_brazil），marc / usage_bielefeld / eu_comext note 已回填实测结论 |
| 开发环境 | 后端 8000 + 前端 3000 联调环境可用；知乎 capture 脚本哈希缺陷已修复并补生成→加载回归，live 首跑仍待 Access Secret 与端点核验 |
| 版本控制 | 当前代码基线 `8a54534` 已在 `origin/main`；历史 CI 结果不等于最新提交已通过。**GitHub public 仓库已就绪**：<https://github.com/SilverBullet-Yu/crosspilot>；数据/代码提交 `57c8b0c` 与修复提交 `52f042a` 均已推送，后者 CI `api` / `web` 均 success。本仓库 `.git/config` 已固化代理与 SSL 参数（`http.proxy`/`https.proxy`=`http://127.0.0.1:7897`、`http.sslBackend=openssl`、`http.version=HTTP/1.1`、`http.postBuffer`），并提供 `scripts/git_sync.py`（代理自动探测与远端操作封装）与 `scripts/ci_status.py`（只读 CI 查询，替代本机缺失的 `gh` CLI）。MARC 零跟踪且历史无残留 |
| 提交窗口 | 12-05 10:00 开放，12-07 10:00 截止，逾期不可修改 |

## 二·补、原始 idea 对齐评估（2026-11-28）

**结论：开发方向与原始 idea 的核心一致，但当前仍是固定商品/市场 MVP；真实消费者案例与运营试用尚未完成，不能据此声称市场效果。**

| 原始 idea 要求 | 当前实现 | 证据与剩余缺口 |
|---|---|---|
| ① 先写下要验证的假设 | **已实现本地最小闭环** | 左栏可新增、编辑自定义假设，按场景保存并显示 `claim_id`；授权导入接受自定义 ID，后端自动返回独立判定。仍无服务端项目、账户与权限持久化 |
| ② 整理消费者评论，分支持/反对/不相关，保留原文出处 | **已实现主链路** | 授权导入保留 `review_id`、原文、日期、来源、市场与授权依据；前端分支持/反对，并将不相关与相关但未归属独立展示。内置卖点规则票只统计命中该卖点术语的从句，跨卖点极性不混入；未命中术语或自定义卖点回退整条并强制复核。相关性和卖点归属仍依赖输入/规则；立场可人工覆盖并保留规则票与复核说明 |
| ③ 证据不足时给出访谈、原型测试或两版文案 | **已实现当前假设动态计划** | `validation-plan.ts` 按假设、状态和 L1 原文生成访谈、多隔层/开放空间等原型任务、A/B 草案与三步行动；假设级验证轮次可追加观察、决定、理由和下一步，并通过 CLI 校验、哈希归档。version 2 原型按测试组、参与者、顺序分别记录多隔层版与开放空间版的装载、取物、麻烦点；冲突卖点缺完整配对结果不得达到 `trial_complete`。仍是规则模板与本地/文件归档，尚无服务端实验模型 |
| 知乎经验与消费者反馈对照、保留出处、不混成结论 | **结构化对照已实现，真实对照未完成** | API 按卖点返回 L1 样本分布、L2 线索与双方完整出处；工作台分列展示并生成场景核对/潜在分歧问题，L2 不参与判定。真实场景德国 L1 为零，尚不能完成真实的经验 vs 消费者反馈对照 |
| 三栏网页：假设 / 证据 / 验证计划 | **已实现** | `workbench.vue` 桌面三栏、窄屏三 Tab；本轮右栏直接展示当前假设计划与引用原文 |
| 模拟评论明确标识，不夸大真实性与市场效果 | **已实现** | demo 卡、页面横幅、计划 notice 均明确模拟/待测试边界；真实场景无演示卡 |
| 完成一个真实商品案例，再请跨境运营试用 | **未完成** | `data/snapshots/l1/` 不存在，`docs/demo/validation_log.md` 真人试用仍待执行；readiness 实测 `blocked`，需要品牌授权导出或平台书面许可 |
| 模型分析仍在验证中 | **未完成** | 当前导入默认规则基线，已支持人工立场覆盖、规则票保留与分歧计数；内置卖点按术语选择相关从句；自定义卖点可声明 `claim_terms`，未命中或未声明时回退整条并强制复核。MARC 低优先级覆盖 5.9%、准确率 92.4%，但金标是整体星级而非卖点级标签，卖点级规则也未独立评测，不能视为模型准确性证明；新增 `--dataset l1` 授权卖点评测入口，只使用人工复核金标并输出逐卖点指标；规则与 LLM 均支持 claim 上下文，LLM 缓存按文本/卖点/术语隔离，但当前无真实 L1 与凭据可跑。LLM 适配器已有 Mock 测试，评测缓存/抽样复现性已加固，仍未做真实凭据与留出集实测 |

**本轮改动**：新增 `case_readiness.py`、`scripts/audit_case.py` 与 `/api/case/readiness`，将完成口径拆成 blocked / exploratory / decision_ready / trial_complete，并支持活跃 `claim_id` 集合，避免自定义-only 案例被未激活内置三项阻塞。授权 L1、溯源、模拟隔离、未归属、逐卖点 `n≥30` 与 `real` 场景运营确认均进入硬门禁；人工复核要求相关评论 `classification_method=manual`、`review_required=false` 且说明非空，规则低优先级与 LLM 不得冒充；运营轮次必须引用同卖点真实 `review_id: source_url`，演示场景轮次和仅含 `claim_id` 的轮次不计入真实案例；损坏 L1 快照或归档返回 409；任何级别都禁止市场效果声明。`/history` 在 API 模式展示同一门禁，fixtures 模式明确不伪造结果。新增 `comparisons` 契约与工作台 L1/L2 分列面板，按卖点保留双方完整出处、样本分布和场景核对问题，不自动推断 L2 立场。授权 L1 快照新增输入文件与稳定内容 SHA-256，同内容幂等、冲突拒写、加载验哈希；`authorization_scope` 必须覆盖内部产品验证，其他用途分别声明，L1 快照默认不入公开仓库。去重改为同立场聚类，相反立场不会因文本相同或相似被合并。授权 L1 规则票新增卖点级入口：按 `claim_id` 的内置术语表选择相关从句，复用原词典/否定/比较级规则；同一句跨卖点评论可对不同假设形成不同票，自定义卖点可通过 JSON 顶层 `claim_terms` 声明术语并贯通快照哈希、API `aspect_terms` 与复核导出；未命中术语、未归属或未声明术语的自定义卖点回退整条并强制人工复核，`review_reasons` 显示相关从句占比与命中术语。`/review` 提供本机 L1 人工复核队列，可修正立场、归属、相关性并导出 JSON 回导；`--versioned` 保留旧快照并加载最新已验证版本。工作台可导出案例证据包，打包全部假设、原文、判定、对照、计划与本机轮次，并写入演示/真实边界；新增 L1 导入模板，自动传递 query 与自定义 `claim_terms`，但评论、来源和授权字段必须由数据提供方补齐。前端 100 断言、生产构建与桌面/移动端浏览器交互通过，后端 367 测试与 9 来源校验全绿；CLI 当前实测 `blocked`。

**代码审查加固（2026-11-28）**：授权复核回导不得改变或扩大来源快照授权范围，必须校验父快照与原文/溯源字段；快照新增 `version_sha256`，时间戳篡改不再能绕过版本校验；真实运营轮次强制 `market=de` 与当前 `l1SnapshotSha256` 绑定；真实包络不再把多卖点或未归属评论汇总成总体判定；运营试用归档强制校验哈希并拒绝覆盖冲突。前端演示轮次派生的总结不得确认为真人记录，损坏的已确认轮次自动降级，运营证据要求 `review_id: source_url` 且拦截联系方式，案例包保留无效卡错误，场景/假设切换关闭旧草稿，复核徽章按实际复核状态显示。后端 367 测试、9 来源校验与前端 100 断言通过；浏览器结构检查确认演示来源记录显示警告并保持待确认，因 Browser 视口未打开未执行指针交互。新增 `--require-trial-complete`，仅真实案例与运营试用闭环达到 `trial_complete` 才返回 0，避免把 `decision_ready` 误报为完成。

**完成审计（2026-11-28）**：原始 idea 的假设输入、评论分组与出处、证据不足计划、L1/L2 分层对照、三栏界面和模拟标识均有代码与测试产物；但 `data/snapshots/l1/`、`data/validation_rounds/`、`data/reports/l1/` 均不存在，LLM 三项环境变量未配置。`--require-trial-complete`、`--dataset l1` 评测与 `plan_l1_sample.py` 当前实测均返回 1。依据“不确定性即未完成”的口径，真实商品案例、真人运营试用与模型真实评测仍未验收，目标不得标记完成。

**下一步优先级（2026-11-29 全量核查后调整）**：先修复 P0 数据失败语义、前端核心交互与证据判定防线，再处理授权/readiness/隐私 P1；真实 L1 与运营试用仍是外部阻塞，但不能用外部阻塞掩盖本地可修复问题。详见 §四。

### 二·补二、第五十三轮进度与同步审计（2026-11-28）

**审计口径**：本轮只核对与修正文档/交接状态，不改变产品代码、数据或已完成功能；以当前工作区、真实命令输出和页面结构为证据，不以历史状态页自述代替验证。

| 检查项 | 实测证据 | 结论 |
|---|---|---|
| 开发进度 | `scripts/check.sh` 六道通过：ruff、mypy strict、367 测试、9 来源结构、时间覆盖、质量校验 | 工程基线绿 |
| 前端进度 | `scripts/check_web.sh` 生产构建通过，100/100 SSR 断言通过；浏览器结构检查确认 real 场景三条卖点均证据不足、无演示卡，history 明确 fixtures 不伪造服务端门禁，控制台无错误 | 演示与真实边界一致；Browser 视口未打开，未执行指针交互与截图 |
| 改动同步 | 61 个已跟踪文件修改 + 27 个新文件已提交为 `36e0120`；Git Bash 重试推送成功，本地与远端 `main` 已同步 | 提交与推送闭环均已成立 |
| 必要文件 | README、STATUS、PRD、简洁版、演示说明、验证日志、开发日志、快照说明、数据区说明、ADR-0005 已复核并修正过期口径 | 本轮文档已同步；后续提交前仍需双自检 |
| 原始 idea ① 假设 | 左栏预置假设 + 本地自定义假设、编辑与 `claim_id` 持久化 | 已实现 |
| 原始 idea ② 评论分组与出处 | 授权导入保留原文、原始 `review_id`、日期、来源、市场和授权；支持/反对/不相关/未归属分开；逐卖点计票与人工复核 | 已实现，真实德国数据未到位 |
| 原始 idea ③ 证据不足与下一步 | 独立空状态；当前假设动态生成访谈、同组双条件原型、两版文案和行动清单 | 已实现，仍是规则模板，不冒充真人实验 |
| 知乎经验 × 消费者反馈 | 结构化 L1/L2 分列对照、双方完整出处、场景核对问题；L2 不进入偏好判定 | 方法链已实现，真实对照未完成 |
| 三栏与模拟标识 | 桌面三栏、窄屏三 Tab；conflict/limited 显式模拟，real 无演示卡 | 已实现并联调 |
| 真实商品案例 + 运营试用 | `data/snapshots/l1/`、`data/validation_rounds/`、`data/reports/l1/` 均为 0 文件；readiness=`blocked`，`--require-trial-complete` 返回 1 | **未完成，属外部数据与真人执行阻塞** |
| 模型真实评测 | `--dataset l1` 返回 1；无授权 L1、人工金标与 LLM 凭据 | **未完成** |

**本轮修正的不同步项**：README 商品级演示判定与卖点级结论混写；STATUS 残留关键词归属、双语检索未实现、fixtures/API 零命中旧描述与迁移后失效路径；PRD/简洁版测试计数停留在 340/361；PRD 自定义假设、本地导入与历史轮次能力自相矛盾；快照说明遗漏版本化 L1 与治理哈希；演示说明遗漏 `/review` 与新工作台入口，`refuted` 演示步骤不符合 n≥30 门禁；ADR-0005 的 `20:10` 边界仍写旧值；数据区说明仍称品牌授权是唯一路径。

**审计结论**：开发主线没有偏离原始 idea，核心证据链与三栏原型已落地；当前差距不是再堆演示功能，而是取得授权德国 L1、完成逐卖点人工复核与 `n≥30` 样本、执行真人运营/原型试用，并完成模型真实评测。上述缺口未消除前，不得把项目标为真实案例或市场效果完成。

### 二·补三、第五十四轮：原始 idea 二次评估与同组双条件原型（2026-11-28）

**结论：核心开发方向围绕原始 idea；本轮修正了“同组原型记录不够结构化”这一实质缺口，并收紧了文档与完成口径。**

| 原始 idea 要求 | 当前交付物 | 证据 / 状态 |
|---|---|---|
| ① 先写下要验证的假设 | 工作台左栏预置假设、本地自定义假设、编辑与 `claim_id` 持久化 | 已实现；无服务端账户/项目持久化 |
| ② 整理消费者评论，分支持/反对/不相关并保留出处 | 授权 L1 导入、六字段证据卡、支持/反对/不相关/未归属分组、人工复核 | 已实现；真实德国 L1 仍为零 |
| ③ 证据不足时给访谈、原型或两版文案 | 当前假设动态计划、结构化轮次、version 2 同组双条件原型、A/B 草案 | 已实现；真人测试未执行 |
| 同一组人分别试用多隔层与开放空间 | `groupId` + `participantCode` + `order` + 两个条件各自的装载/取物/麻烦点 | 本轮补齐；旧版混合记录不计为配对证据 |
| 知乎经验与消费者反馈对照、不混成结论 | `comparisons` 契约、L1/L2 分列面板、完整出处、L2 判定防火墙 | 方法链已实现；真实对照未完成 |
| 三栏网页原型 | `/workbench` 桌面三栏、窄屏三 Tab | 已实现并联调 |
| 演示评论明确标识 | 演示卡斜纹/角标/分隔条、页面横幅、`example.com` 占位链接说明 | 已实现；不构成真实出处 |
| 先真实案例，再运营试用 | `--require-ready` 验收第一阶段；`--require-trial-complete` 验收第二阶段 | 口径已区分；当前实测 `blocked` |
| 不夸大市场效果 | readiness 永远返回 `market_effect_claim_allowed=false`；Runbook 删除未证实商业/竞品绝对化表述 | 已实现并复核 |

**本轮改动**：前端新增双条件原型表单、历史/轮次分列展示、旧版记录标识与完整导出；后端新增 version 2 解析、嵌套 PII 校验、完整配对判断与 `paired_prototype` readiness 检查；冲突卖点缺完整配对结果时保持 `decision_ready`，不得达到 `trial_complete`。同步新增 `DESIGN.md`、`Cp*` UI 组件库和 `/ui` 陈列页，并修正 PRD、Runbook、验证日志、接入清单与研究执行包中的过期或过度表述。

**验证证据**：`check.sh` 六道全绿（ruff、mypy strict、**374 测试**、9 来源结构/时间覆盖/质量校验）；`check_web.sh` 生产构建与 **100/100 SSR 断言**通过。`audit_case.py` 当前返回 `blocked`，`--dataset l1` 与 L1 采样命令均因快照不存在返回 1；`data/snapshots/l1/`、`data/validation_rounds/`、`data/reports/l1/` 仍无真人产物。

**二次审查**：已完成（Correctness / Maintainability / Security / Tests）。发现并修复旧版归档哈希兼容与 UI info 徽标语义两处问题；补测后 63 项定向测试、374 项完整后端测试与 100 项前端断言通过，无剩余 Critical / Improvements。

**仍未完成**：授权德国 L1、逐卖点人工复核与 `n≥30` 样本、真实同组原型测试、跨境运营试用、rule/LLM 真实卖点评测。上述项属外部数据、真人执行或凭据阻塞，不以测试通过或模拟数据替代。

### 二·补四、全项目审计与修复（2026-11-29）

**审计口径**：通读后端 API/服务、前端应用/组件、数据脚本/契约、文档/配置/CI 四条链路；只自动修复可复现、可验证且不改变产品边界的问题，涉及许可、部署、性能策略或验收语义的项保留给负责人决策。

| 审计面 | 已修复的高把握问题 | 验证 |
|---|---|---|
| 后端与契约 | 前端包络信任降级与真实/演示隔离；L1 复核父子快照 `review_id` 集合必须一致，禁止选择性删除不利评论；知乎响应类型、时间戳与原始快照 query/URL 校验；共享 PII 检测；损坏归档受控报错；LLM 评测使用与生产一致的 300 字摘录策略 | 389 项后端测试、ruff、mypy strict 通过 |
| 前端与可访问性 |  Nuxt 重复导出告警；嵌套证据 schema 严格校验；复核页按草稿状态统计；本地草稿与轮次容量限制；确认前校验；模态焦点陷阱与背景 inert；Tab 键键盘导航；移动端触控尺寸与 reduced-motion；页面/组件语义修正 | TypeScript、生产构建、100/100 SSR 断言通过；浏览器视口不可用，未声称完成指针/截图测试 |
| 数据与脚本 | provenance 改为追加式，raw/CSV/manifest 原子写入；Amazon 下载尺寸校验；MARC/GERestaurant/USAGE 留痕不再覆盖；OpenAlex 不完整重建拒发；manifest 行数核对扩展到 10 张主表；知乎 raw 字段白名单与覆盖保护；采样框精确配额与稳定 ID；fixture `--check` 漂移检测 | 9 来源结构/时间覆盖/质量校验通过；三份 fixtures 与 API 一致；`pip check` 无冲突 |
| CI 与工程 | CI 最小权限、job 超时、Ruff/mypy 覆盖扩展；前端 typecheck/build/SSR 与 fixture 漂移纳入 CI；bootstrap 使用 `npm ci` 并预检 Node；SSR 检查使用临时端口、子进程存活与 CrossPilot 标记，避免误命中其他服务 | 双自检通过；未推送远端 |

**文档同步**：当前计数更新为 400 测试、27 个 mypy 源文件、100 项前端断言；历史轮次保留当时口径。`docs/requirements/deliverables/` 的 DOCX 为 2026-11-26 历史快照，当前验收以 Markdown 源文件与本页为准。

**待负责人决策（未自行改动）**：

1. **授权信任根**：接受“本地声明 + 负责人复核清单”，还是要求外部授权文件哈希/签名？在无服务端账户体系前，readiness 不得声称已独立验证授权。
2. **依赖与部署边界**：`npm audit --omit=dev` 实测 Nuxt/Nitro 链 8 个 moderate、0 high、0 critical；自动修复会升级到 Nuxt 4.7，需另行评估。API 认证、限流、公开部署边界尚未设计。
3. **readiness 语义**：已确认轮次状态与当前卖点判定冲突时，是拒绝计入、要求复核，还是允许保留为历史观察；活跃卖点子集完成必须在输出中显式标识。
4. **性能策略**：去重为二次复杂度，归档重复解析；全卡 SSR 在真实 L1 增大后需评估懒加载/虚拟化，并先设卡数/字节上限。
5. **隐私与许可**：LLM 外发前是否强制拒绝 PII；知乎快照是否接受无原始 payload 的转录件；MARC 报告摘录、GERestaurant/USAGE 许可与 raw 分发范围需合规确认；GERestaurant 脚本不得覆盖保守许可。
6. **留存与范围**：确认轮次归档保留期限、历史轮次是否纳入当前案例包、固定商品范围是否允许任意 API 检索，以及运营“confirmed”与 readiness 完成的最终语义。
7. **前端测试深度**：`tsc` 不覆盖 Vue SFC 模板类型；CpTabs 已实测失效，需 `vue-tsc` 与点击/键盘/AX 回归；指针、截图与跨浏览器测试仍未完整执行。

### 二·补五、Safety Gate 出处信任降级修复（2026-11-29）

**决策与实现**：采用“持久化已核验官方 URL + 运行期 fail-closed”，不再保留未验证的推导链接。抓取与重建脚本把 raw XML 每条 `<notifications>` 的官方 `<reference>` 原样写入主表新增列 `source_url`；检索服务只读主表，URL 缺失、非官方通知页格式或带首尾空白时抛 `ValueError`，不生成占位链接。fresh clone 无需 raw 即可使用相同出处。

**验证证据**：Safety Gate 主表重建为 3,255 行，3,255 个 `source_url` 全部非空、唯一且完整匹配官方通知页与数字警报 ID 格式；新增全表校验、缺失/错误/占位/空 ID/路径穿越/查询参数 URL 拒绝测试。`check.sh` 六道全绿（ruff、mypy strict 27 文件、**400 测试**、9 来源结构/时间覆盖/质量校验）；`check_web.sh` 类型检查、生产构建与 **100/100 SSR 断言**通过。未做 HTTP 可达性抽查，不把“来源字段官方”表述为“已联网验证可打开”。

### 二·补六、演示数据可复现与可追溯门禁（2026-11-29）

**边界**：只覆盖现有 conflict / limited / L2 演示卡，不新增随机生成、不采集真实评论、不改 API 契约、不改 readiness 语义。演示卡继续全部为 `is_demo_data=true` 与 `example.com` 占位出处，不得进入真实案例证据包。

**实现**：新增 `scripts/check_demo_dataset.py`，把 `demo_evidence.py` 作为唯一事实源，规范化序列化后计算逐场景与总 `content_sha256`，清单写入 `data/demo/manifest.json`。清单明确 `synthetic_only=true`、`market_effect_claim_allowed=false`、`random_generation=false`；现有数据是确定性手写合成内容，因此不虚构随机种子。`gen_web_fixtures.py` 将同一哈希写入演示 fixture 的 `fixture_note`，前端 fixture 与后端演示卡之间形成可追溯绑定。

**门禁**：`check.sh` 新增“演示数据与前端 fixtures 复现校验”，依次执行清单 `--check` 与 fixtures `--check`；CI 增加独立清单检查。演示内容或清单变化而未显式更新时返回非零，避免静默漂移。正常交付只运行 `--check`，`--write` 仅用于人工复核后的显式更新。

**对抗性验证（2026-11-29）**：临时副本中篡改 manifest 哈希、演示正文、合成标识和 fixture 内容/哈希备注，均被非零门禁拦截；3,255 条 Safety Gate `source_url` 与 302 份 raw XML 逐条匹配，非法协议、空 ID、路径穿越、查询参数、首尾空白和 Unicode 数字均被拒绝。导出 211 个工作区文件模拟 fresh clone，在无 Safety Gate raw 条件下通过 Ruff、mypy strict、400 项测试、演示清单和 fixtures 检查。独立审查无阻塞问题，仅修正本页 395→400 的文档计数残留。已接受边界：fixtures 的 `generated_at` / `fixture_generated_at` 属易变时间戳，不参与漂移比较；哈希防意外漂移，不防止人工同时修改数据与清单的有意更新。

### 二·补七、第一性原理全量核查与对抗性审查（2026-11-29）

**结论**：当前无已确认的 Critical 生产漏洞；演示链路可有条件放行，但“真实案例完成”和“公开部署”暂不放行。完整预检通过（400 后端测试、9 来源校验、100/100 SSR），但测试全绿不能替代以下语义与失败路径修复。

| 优先级 | 待处理项 | 对抗证据 / 影响 | 负责人 |
|---|---|---|---|
| ✅ P0-1（已完成） | 数据脚本失败语义：补抓失败非零、损坏 XML 拒发、保留旧主表、provenance 追加 | 已复现并修复；成功路径自动离线重建，失败路径保留旧产物 |
| ✅ P0-2（已完成） | 修复验证建议 `CpTabs`，补 SFC 类型检查与点击/键盘/AX 测试 | 标签字段与 SSR 已修复；浏览器点击/AX 已实测，键盘方向/Home/End/禁用跳过已纳入自动回归 |
| ✅ P0-3（已完成） | 统一证据契约与前端判定：拒绝负样本量/null stance/缺溯源 L1、混合 demo、NaN 计数 | 领域/Pydantic/TS/schema 对抗测试通过；非法包络 fail-closed |
| ✅ P1-1（已完成） | 授权信任根采用本地声明＋证据 SHA-256＋复核人/日期；readiness 明确未独立验证授权 | 旧快照可读但阻塞；新快照写入复核元数据；回导不得篡改 |
| ✅ P1-2（已完成） | readiness 活跃范围显式输出；状态不一致旧轮次排除出完成门禁并保留历史 | `audited_claim_ids` / `scope_is_subset`；`test_stale_status_round_is_preserved_but_not_counted` |
| ✅ P1-3（已完成） | 隐私边界：LLM 适配器内部强制 PII 拒绝；知乎快照完整性校验并装载时复洗；补齐中文 PII | 71 项定向测试通过 |
| ✅ P1-4（已完成） | GERestaurant 许可脚本与 manifest 对齐 | 脚本恢复“上游 LICENSE 待确认/不可商用保守处理” |
| ✅ P2-1（已完成） | Python 哈希锁、Schema 指纹门禁、CI 公开数据质量/覆盖门禁；Nuxt 4.7 已评估不升级 | 新环境 441 项测试通过；fresh clone 数据门禁通过；4.7 audit 仍 8 moderate |
| ✅ P2-2（已完成） | 去重/冲突检测 1000 卡、轮次归档总 5 MiB、SSR/API 300 卡上限 | 超限显式拒绝；定向测试与全量 441 项通过 |
| ✅ P2-3（已完成） | 文档同步：PRD/演示说明/README 的当前测试计数、草稿版本与 CI 口径已更新 | STATUS §二·补八 |
| ✅ P2-4（已完成） | 防御纵深与导出边界：demo 不支撑偏好、L2/L3 stance 归一、包络计数/摘要一致性校验 | 441 项后端与 102 项前端断言通过 |

**已验证的正面控制**：L2/L3 不进入偏好判定；真实案例当前 `blocked`；Safety Gate URL 与 raw 逐条一致且 fail-closed；demo/fixtures 篡改可检出；未发现 SQL 注入或路径穿越；Chrome 抽查未发现存储型 XSS、hydration 异常或 390px 横向溢出。真实知乎/LLM live 因无凭据未调用，跨浏览器指针回归仍未完整执行。

### 二·补八、P0/P1 优先项处置与后验证（2026-11-29）

| 项目 | 本轮结果 | 验证证据 |
|---|---|---|
| P0-1 数据失败语义 | 补抓失败/索引失败非零并追加独立留痕；成功后离线重建；损坏 XML 或空结果拒绝发布并保留旧表；Comext 同 URL 重试历史不再覆盖 | `test_data_pipeline_safety.py` 覆盖失败、成功、损坏、重试与无新调用路径；`check.sh` 全绿 |
| P0-2 前端标签与 SFC 类型 | `QuestionsColumn` 改用 `value`；启用 `vue-tsc`；修复模板透传与索引类型错误；SSR 检查四个标签 ID 且拒绝 `undefined` | `check_web.sh` 通过；102/102 SSR；键盘方向/Home/End/禁用跳过纳入自动回归；内置浏览器实测点击“访谈”后面板与 ARIA 绑定正确。真实浏览器键盘/跨浏览器手动验收仍受视口限制 |
| P0-3 证据契约 | 拒绝 `stance=null`、负/非整数样本量与缺溯源真实 L1；混合真实/演示卡 fail-closed；前端重算判定，只接受与卡面计数一致的摘要 | 后端领域/Pydantic/TS/schema 对抗测试；441 项后端测试全绿 |
| P1 隐私与完整性 | LLM 触网前拒绝邮箱/电话/中文地址/证件号/姓名；知乎装载复洗并校验 `content_sha256`；GERestaurant 脚本恢复保守许可口径 | 71 项定向测试通过；真实与演示知乎快照均已补内容哈希 |
| P1 readiness 范围 | API/CLI 输出 `audited_claim_ids` 与 `scope_is_subset`，活跃卖点子集不再只靠调用方推断 | `test_active_claim_scope_is_explicit`；实测输出三条活跃 ID、`scope_is_subset=false` |
| 文档同步 | README、PRD、简洁版、演示说明与 STATUS 的当前计数/CI/草稿口径已更新 | `git diff --check` 通过 |

**剩余边界**：公开部署/认证/限流、归档留存期限和固定商品范围仍待负责人决策。真实德国 L1、人工复核/样本门禁、真人运营试用和 LLM 真实评测仍为外部阻塞；`audit_case.py --require-ready` 实测返回 1 / `blocked`。本轮未提交或推送 Git。

### 二·补九、工程复现与验收边界处置（2026-11-29）

| 项目 | 决策/实现 | 验证 |
|---|---|---|
| Python 依赖锁 | `uv pip compile --universal --generate-hashes` 生成 `apps/api/requirements.lock`；bootstrap/CI 用 pip `--require-hashes` 安装并 `pip check` | 全新 Python 3.12 环境安装成功；441 项测试通过；pip dry-run 哈希解析通过 |
| Schema 门禁 | `scripts/check_contract_schema.py` 计算规范 SHA-256 并锁定 sample_size、stance、L1 溯源等安全不变量；明确不冒充语义 diff | 4 项对抗测试；当前指纹 `5c947e35…ffeb9`；CI 已纳入 |
| CI 数据门禁 | 新增 `--public` 模式：MARC 主表与未分发 raw 明确告警跳过，其余结构/覆盖/质量校验照常 | 模拟 fresh clone 通过 9 来源结构、覆盖、7 项公开质量校验 |
| 授权信任根 | 采用负责人确认的“本地声明＋证据 SHA-256＋复核人/日期”；旧快照可读但 readiness 阻塞；回导继承且不得篡改 | 导入/加载/血缘/readiness 测试通过；输出 `authorization_review_complete` |
| 旧轮次冲突 | 状态与当前判定不一致的 confirmed 轮次保留历史，但不计入 `trial_complete` | `test_stale_status_round_is_preserved_but_not_counted` |
| 性能上限 | 去重/冲突检测 1000 卡；归档目录总 5 MiB；SSR/API L1+L2+L3 总 300 卡；超限显式拒绝 | 去重、归档、API 413 对抗测试通过 |
| Nuxt 升级评估 | 官方推荐 `npx nuxt upgrade`；临时 4.7 副本类型检查/构建成功，但 audit 仍 8 moderate 且新增 `css.devSourcemap` 弃用警告 | 无安全收益，保持 4.6；保留只读标签数组兼容修复 |

**官方依据**：[Nuxt Upgrade Guide](https://nuxt.com/docs/4.x/getting-started/upgrade)、[pip Requirements Files](https://pip.pypa.io/en/stable/user_guide/#requirements-files)、[uv Projects](https://docs.astral.sh/uv/guides/projects/#managing-dependencies)、[JSON Schema: What is a schema?](https://json-schema.org/understanding-json-schema/about)。JSON Schema 官方说明结构校验之外仍需语义校验，因此本项目用规范哈希＋安全不变量＋领域测试三层门禁，不声称实现完整语义 diff。

## 三、数据区盘点

| 目录 | 层级 | 行数 | 年份覆盖 | 时间密度 | 可用性 |
|---|---|---|---|---|---|
| `eu_safety_gate/` | L3 | **3,255** | 2021–2026 六年 | 97.7% | ✅ 302/302 期完整 |
| `eurostat_isoc/` | L3 | 13,093 | 2021–2025 | 83.3% | ✅ 2026 源端未发布 |
| `openalex/` | L3 | 2,454 | 2021–2026 六年 | 56.2% | ✅ 每主题前 500 条；raw 25/25 页完整，可离线重建 |
| `amazon_reviews_2023/` | L1（美国市场） | 6,146 | 2021–2023-08 | 91.5% | ⚠️ 对德国不构成 L1（见 3.3）；已按稳定 `review_id` 去重 |
| `amazon_us_travel/` | L1（美国市场） | **2,550** | 2021–2023-08 | 81.8% | ⚠️ Amazon_Fashion 内旅行收纳关键词子集；774 商品；无原生评论 permalink |
| `olist_brazil/` | L1（巴西市场） | **98,410**（+101,388 映射） | 2016–2018 | 不适用（历史快照） | ⚠️ CC BY-NC-SA 4.0；订单级评论、多商品共现、无公开评论永久链接 |
| `gerestaurant/` | BENCHMARK | 3,078 | —（语料无日期） | 不适用 | ✅ 已入库；**注意：数据原件取自同期 fork**（上游仓库不含标注数据），证据链见其 README |
| `eu_comext/` | L3 | 1,924 | 2021–2026 | 100%（6/6 年） | ✅ HS4202 中国→德国贸易；CN8 细目 API 不可得（bulk 未取） |
| `marc/` | BENCHMARK | 10,000 | —（语料无日期） | 不适用 | ✅ 德语商品评论金标；**研究许可（硬约束 2）**，不进证据卡 |
| `usage_bielefeld/` | BENCHMARK | 1,233（+25,292 span 标注） | — | 不适用 | ✅ 英德立场标注基准（ODC-By 1.0）；**公开件不含评论原文**，只有标注层 |
| `gdelt/` | L3 | 1,090 | 2021–2022 | **15.1%** | ⚠️ 见 3.1 |

### 3.1 GDELT 的使用禁令（务必先读）

`sort=datedesc` + `maxrecords=250` 使每窗只取末端 250 条，2023–2026 全缺，全表时间覆盖仅 15.1%。**禁止**用于趋势分析、跨时间比较、报道量级统计；**可以**用于验证检索式、取定性示例。详见 `data/sources/gdelt/README.md` §2。

### 3.2 Safety Gate 的使用提醒

Motor vehicles 占 1,504 / 3,255（46%），品类分析前必须先过滤。旅行收纳包近邻品类（Toys / Childcare / Chemical products / Clothing, textiles and fashion items / Hobby/sports equipment）合计 **519 条**（检索服务与测试以此为断言）。

### 3.3 Amazon Reviews 2023：美国市场 L1 试点

hf-mirror.com → 官方 CDN 分片直下路径已打通（SHA-256 逐字节一致），但数据集为 Amazon.com 全站、无 language/marketplace 列，**无法筛德国子集**（manifest `tier_caveat`）。德国 L1 当前仍为零样本，只接受品牌授权导出或 Amazon 书面许可。2026-11-30 新增的 `amazon_us_travel` 是从 Amazon_Fashion 完整 raw 筛选的美国旅行收纳子集（2,550 条），仍不是德国证据；`olist_brazil` 是巴西历史快照（98,410 条订单级评论），同样不进入德国证据 API。

### 3.4 知乎快照区（`data/snapshots/`）

**`旅行收纳包.json` 已是真实数据**（`is_demo_data=false`）：转录自 2026-11-18 zhihu-cli v0.6.3 的真实采集（消耗 3/10 次搜索额度），引文/链接/AuthorityLevel/赞同数/时间戳逐字保留，溯源材料见 `docs/research/CrossPilot_证据_dim04_知乎实查记录.md` §4.1。收录 A/B/D 三条（发布日期 2026-11-11 / 2026-10-10 / 2026-07-29）；**C/E 两条无发布日期元数据暂不收录**（不以捕获日冒充发布日），待凭据重采补齐。演示撰写的样例已迁至 `apps/api/tests/fixtures/zhihu/`（测试专用）。real 场景前端与 API 已全部为真实数据，演示标识只剩 conflict/limited 两个演示场景。

## 四、下一步（按优先级）

| # | 事项 | 负责人 | 为什么是这个顺序 |
|---|---|---|---|
| ✅ P0-1 | 数据脚本失败语义已修复并验证 | 数据开发 | 失败非零、损坏拒发、旧表保留、重试留痕均已覆盖 |
| ✅ P0-2 | 验证建议标签、vue-tsc 与 SSR 标签断言已修复 | 前端开发 | 点击/AX 已实测；键盘导航自动回归通过，真实浏览器手动验收仍受视口限制 |
| ✅ P0-3 | 证据契约与前端判定信任边界已收紧 | 前后端契约负责人 | 非法计数、null stance、缺溯源、混合 demo 均 fail-closed |
| ✅ P1-1 | 授权证据哈希＋复核元数据、旧状态轮次排除策略已实现 | 产品/后端/合规 | readiness 只确认本地声明已复核；旧轮次保留但不计入完成 |
| ✅ P1-2 | LLM PII、知乎完整性/复洗、GERestaurant 保守许可已对齐 | 后端/数据/合规 | 71 项定向测试通过 |
| P1-3 | 取得品牌授权评论导出或 Amazon 书面许可，再邀请 1 位德国站品牌运营完成试用 | 待指派（需数据提供方与运营） | 真实 L1 仍是外部阻塞；没有授权 L1 时不得声称真实案例完成 |
| ✅ P1-4 | 知乎捕获脚本哈希重算与生成→加载回归已修复；申请 Access Secret → live 首跑核验端点 → 重采 C/E 片段 | 开发 + 待指派（需账号） | 本地缺陷已关闭；live 仍须凭据，正式覆盖真实快照须显式 `--overwrite` |
| P1-5 | LLM 立场抽取真实双域/卖点实测 | 待指派（需 LLM key） | 先完成 PII 边界，再导出 `LLM_API_BASE` / `LLM_API_KEY` / `LLM_MODEL`；对照 GERestaurant 0.610 / MARC 0.580 |
| ✅ P2-1 | Python 哈希锁、Schema 门禁与 CI 公开数据校验已完成；Nuxt 4.7 评估后保持 4.6 | 工程负责人 | 454 项后端、118 项 SSR、48 项单元、22 项 Mock E2E、11 来源数据门禁通过 |
| ✅ P2-2 | 去重 1000 卡、归档 5 MiB、SSR 300 卡上限已实现 | 开发/文档 | 超限显式拒绝，不静默截断；全量测试通过 |
| P2-3 | 注册 Destatis / Comtrade / OpenAlex / eBay / DeepL key，并向知乎确认参赛配额与 Token 补贴 | 待指派（需账号） | 均属外部凭据；eBay 只进企业假设栏，不进入消费者证据 |
| 暂缓 | 录制演示视频 | 暂缓 | 按 2026-11-21 指示不录屏；提交窗口前再决定恢复，恢复时重跑双自检 |
| 已完成 | GitHub public 仓库与 main 推送 | — | 数据/代码提交 `57c8b0c` 与修复提交 `52f042a` 均已推送；首次 CI 的新增脚本 `EXE001` 已修复，该提交 CI `api` / `web` 均 success（2026-12-01 确认） |

**外部待办处置审计（2026-11-29，历史记录；当前优先级见上表）**：

| # | 本轮处置 | 剩余边界 / 解除条件 |
|---|---|---|
| 1 | 保留未完成 | 需品牌授权评论导出或 Amazon 书面许可，并由 1 位德国站品牌运营实际执行试用；不能以模拟数据替代 |
| 2 | 保留未完成 | 需知乎账号 Access Secret；先 dry-run，再 live 首跑核验端点并重采 C/E，演示不阻塞于此 |
| 3 | 维持暂缓 | 按 2026-11-21 指示不录屏；提交窗口前再决定恢复 |
| 4 | 保留未完成 | 需 `LLM_API_BASE` / `LLM_API_KEY` / `LLM_MODEL` 凭据；适配器与评测入口已就绪 |
| 5 | 保留未完成 | 需负责人或授权账号完成 Destatis / Comtrade / OpenAlex / eBay / DeepL 注册与 key 配置 |
| 6 | 保留未完成 | 需向知乎官方确认参赛配额与 Token 补贴细则 |
| 7 | 已完成 | public 仓库与 main 推送已完成；`origin/main=0120372` 的 CI `api` / `web` 均 success，本地与远端同步 |

**公开 L1 证据核验（2026-11-27）**：`amazon_reviews_multi` 官方停托管、许可仅限非商业学术研究且缺日期/商品信息；`amazon-reviews-pds` 未核验到合法德国旅行收纳子集；`paulsamuel-we/E-commerce-Customer-Behaviour-Dataset` 为合成数据。Amazon.de 商品公开评论候选经官方使用条件复核后否决：§3 禁止未经书面许可的系统性提取、数据挖掘与自动化收集，§5 仅授予非商业使用并禁止商业再利用；自动提取原文与元数据已删除，未进入仓库。真实 L1 只接受品牌授权导出或 Amazon 书面许可。2026-11-27 二次核验：USAGE 不公开 Amazon 原文且无日期；Mendeley v2 虽为 CC BY 4.0，但德国市场、日期、逐条来源与 `review_id` 未证实，文件端点返回 HTML 而非 XLSX；Allegro Reviews 为波兰语，Ciao 许可与德国子集未核实；Apple 德国区 App Store RSS 虽含日期、评论 ID 与原文，但官方条款仅限个人非商业使用并禁止自动抓取、复制与分析，均未准入。Hugging Face 德语关键词索引候选经核验为 AI 合成、无许可/日期/市场、Amazon 派生或商品描述，同样未准入。原始 `review_id` 已贯通授权导入、快照、API 与卡面，禁止用数组下标重写。核验来源：[Amazon.de 使用条件](https://www.amazon.de/gp/help/customer/display.html?nodeId=201909000)、[AWS Registry](https://registry.opendata.aws/amazon-reviews-ml/)、[Hugging Face 数据集卡](https://huggingface.co/datasets/amazon_reviews_multi)、[合成数据仓库说明](https://github.com/paulsamuel-we/E-commerce-Customer-Behaviour-Dataset)。

**算法工程子表（零训练 · 无凭据依赖；设计与六条对齐规则见 ADR-0005。**✅ A0–A6 已于 2026-11-22 第十轮落地，A7 可选项未做）：**

| # | 事项 | 为什么是这个顺序 | 成本 |
|---|---|---|---|
| A0 | **演示夹具扩卡迁移（ADR-0005 验证发现，必做）**：demo conflict/limited 从单卡（n=4/n=2）扩到 n≥30 分层模拟评论（星级/时间分层）；**三状态演示设计（对抗审查修正）**：conflict 15/15→`conflicting`（并排）、limited 21/30→`supported`（Wilson 下界 0.521 刚过线，「有限」=区间宽的量化表达）、real 场景→`insufficient`，三场景各演示一种状态；20/30（下界 0.488）跨阈值作边界测试用例；连带同步 `StanceBanner`（新增 conflicting 分支）/`EvidenceStance` 类型/演示说明/录屏脚本/`check_web.sh` 断言（state 拆分**不是向后兼容变更**，现状冲突→oppose） | R3 门禁（n<30→insufficient）会把两个演示场景全部打成 insufficient，不迁移演示叙事崩塌；三状态设计让判定公式化成果直接变成演示亮点且前端文案改动最小 | 2–4 小时含测试 |
| A1 | 契约先行，**按层级拆两处落点（对抗审查修正：判定级字段不进卡片 schema）**：①卡级字段进 `packages/contracts/evidence-card.schema.json` + `EvidenceCard` dataclass + 前端卡校验（`dedup` / `stance_votes` / `annotator_agreement` / `grade`+`downgrade_reasons`，全 optional，`additionalProperties:false` 拒绝未登记字段，三处同批改）；②判定级字段进包络 `EvidenceResponse` + 前端响应校验（`state` 唯一枚举 / `stance_interval` / `gate_status` / `recommended_tier`） | 判定是卡集合的函数，按 ADR 原文塞进每张卡会产生全卡 `state=null` 脏字段 | 随 A2 |
| A2 | 统计层 `services/stats.py`（新）：判定映射公式（**对抗审查修正后口径**）——门禁（**n=去重后有极性样本数**≥30 且 level=L1；insufficient 比例单独报告）→ Wilson 95% 区间（分母同门禁）→ support 下界>0.5 → `supported` / oppose 下界>0.5 → `refuted` / **support 区间与 oppose 区间重叠 → `conflicting`**（「区间含 0.5」判据在 20:10 主导场景误判，弃用）/ 否则 `insufficient`；公式与边界用例（20:10→conflicting、21:30→supported、15:15→conflicting）写入测试；+ 最小样本量门禁 + 功效分析注记 | 「证据不足从口径变公式」的核心；三项口径歧义已由对抗审查堵死 | 半天+测试 |
| A3 | 信号层 `services/evidence_dedup.py`（新）：近重复去重——L1 规模 ≤数百时用**精确字符 3-gram Jaccard 全对比 + 并查集聚类**（精确相似度值可入 provenance，~30 行；MinHash 近似留作规模化升级路径）；**短文本守卫（对抗审查新增）**：<20 字符不参与聚类 + 相似度阈值取高（0.85+，宁少合并 R6），短通用好评（"Sehr gut!"/"Super gut!"）误聚案例写入测试；**同立场才可合并**，防止支持/反对被文本相似度误吞并；**去重先于计数**（R2） | 精确值比 MinHash 估计更可信可追溯、实现减半；无守卫则短模板评论虚增一致性 | ~1 小时 |
| A4 | 证据层 `services/stance_aggregate.py`（新）：固定规则聚合，**两票制（对抗审查修正：原三票引用了不存在的「双语词表」标注器）**——`stance_votes {rule, llm}`，llm 凭据缺省时 `votes.llm=null`（R6 显式传播）；两票一致→该立场，分歧→`annotator_agreement=false` 推向 insufficient（R4），**不学权重** | LLM 与规则融合备胎；标注冲突≠证据冲突的纪律落点；两票制零新增标注器成本 | ~1 小时 |
| A5 | **授权 L1 确定性分层采样清单**：`plan_l1_sample.py` 按卖点 × 立场 × 发布月份、固定种子与去重 canonical 卡生成可复现清单；不足时明确 `sufficient=false`。星级/变体字段当前契约缺失，报告列为 unavailable，需数据提供方另附 | 采样纪律提升 n=30 证据价值；只生成清单，不修改快照或结论 | 已实现，待真实 L1 实测 |
| A6 | 叙事批（纯文档）：GRADE 定位、AVeriTeC 四标签口径、评级状态机（Watch/NM）、SR 11-7 治理、不对称损失、选择偏差声明、「挖掘管输入 / NLP 管解读 / 金融管决策」三层定位句 → 演示说明 8.2/8.5 | 零成本可信度加分，冻结前文档批一并做 | 2–3 小时 |
| A7 | （可选，时间富余）Apriori 关联挖掘：L3 hazard 共现 → 自动生成右栏待验证问题（**旁路通道，绝不进判定管道**，ADR-0005 R5） | 问题栏从手写变 mined；不依赖凭据 | ~1 天 |

**判定链实数据跑通（2026-11-22 验证补充）**：德国 L1 到位前，A0–A4 判定链用**美国市场 L1 试点**（`amazon_reviews_2023`，去重后 6,146 行已在库）做端到端真实输入（去重→抽取→区间→门禁→四状态），避免判定链沦为只被测试覆盖的死代码；对外叙事遵守 manifest 既有 `tier_caveat`（美国试点≠德国结论，不进德国偏好判定）。

凭据到位后同框架启用（ADR-0005 决策 7）：辩论式 prompt 升级 `stance_llm` → 零样本 NLI 归属替换关键词启发式 → X-Stance 第三域评测 → `--classifier ensemble` 固定聚合档。Roadmap（不实现）：完整 Black-Litterman、conformal 弃权、PSI 漂移监测、启发式异常标记。

**边界调整（按各轮成果累计修订）：**
- 卡片归属以显式 `claim_id` 为第一优先级；只有旧卡缺少 `claim_id` 时才回退关键词。显式未知 ID 进入「未归属证据」，不静默猜测；授权 L1 导入必须提供卖点归属或明确标为 `unassigned`。
- 中英文查询已实现双语扩展：API 模式使用 `expand_query()` 同时检索英文 L3 与中文 L2；命中卡语言可能与页面查询词不同，属于如实呈现。live 模式仍遵守配额纪律，不自动扩展知乎请求。
- fixtures 与真实 API 在固定 `旅行收纳包` 查询下保持同源；未预跑查询词在 fixtures 中不检索任意商品，API 模式则显式返回 `l1_notice` / `l2_notice`，不静默返回空结果。
- 录制成片发布前必须重跑 `check_web.sh` + `check.sh`，确认成片与最终代码一致。
- **叙事层调整（第六轮，纯文档）**：对外定位统一为「出海卖点的上线前尽职调查」（演示说明 8.1）；新增相关工作对比（8.2）、判定→建议动作映射（8.3）、术语约定（8.4，不以 "vibe selling" 指代本项目）与高频质疑预案（8.5）。**L1 零样本对外按 problem statement 口径处理**（8.5），不再作为纯缺陷叙述。闭环下游以验证日志留痕：新增 `docs/demo/validation_log.md`。镜 2 旧旁白「L2 演示数据」表述与真实快照现状矛盾，已修正（成片一致性要求）。代码与数据行为零变更。
- **开发优先级调整（第八轮，2026-11-21 用户指示）**：录屏/演示视频暂缓，工作重心转向代码与数据开发（LLM 立场抽取先行）；演示物料保留不删，提交窗口开启前恢复录制即可。
- **零训练硬约束（2026-11-22 用户确立）**：全链路不训练任何模型参数——规则基线 + LLM 零样本推理 + 纯统计。含拟合成分的方案一律替换或排除：弱监督权重学习 → 固定规则投票；孤立森林 → 零参数启发式；排除 MTAB / 少样本跨语言增强 / 微调 NLI / 完整 Snorkel / 任何 fine-tune。LLM API 调用属推理不属训练。「零训练」本身入叙事（可审计 / 可复现 / 不受 L1 稀缺制约 / 部署轻），见 ADR-0005。
- **方法组合契约（ADR-0005，2026-11-22）**：多领域方法（统计区间 / 去重 / 聚合 / 评级状态机 / 动作分级）统一挂接既有 evidence-card 契约，不新造框架；六条对齐规则（单一枚举 / 去重先于计数 / 置信语义分字段 / 标注冲突≠证据冲突 / 旁路防火墙 / 降级显式传播）约束全部新增字段与阶段顺序。
- **ADR-0005 验证（2026-11-22，代码现状核对）**：方案主体成立——契约挂接已被 l2_cards/l2_notice 包络扩展实证、零训练与代码现状一致、成本估计合理、AVeriTeC/GRADE/Wilson/SR 11-7 引用无误。三项修正回写子表：①演示夹具单卡（n=4/n=2）与 R3 门禁直接冲突，新增 A0 扩卡迁移；②state 映射公式与 insufficient 分母口径留白，A2 描述已补全；③A3 在 L1 小样本下用精确 3-gram Jaccard 替代 MinHash 近似（精确、可追溯、实现减半）。另确认：state 四值拆分**不向后兼容**（现状冲突→oppose），需 schema→dataclass→出参→前端→check_web.sh 一次性同步。
- **判定链行为变更口径（2026-11-22 第十轮）**：判定状态从三值改四值（冲突不再=oppose）；单条 support 卡不再判 support（门禁 n≥30，公式化 insufficient）；demo 夹具扩卡且 fixtures 由脚本同源生成（改 demo 数据后必须重跑 gen_web_fixtures.py）；「样本量未知·有偏差风险」标注在扩卡 demo 中不再出现（全部卡 n=1），相关验收口径已迁移。美国 L1 试点清单仅供方法演练，不得写入德国偏好结论。
- **ADR-0005 对抗性审查（2026-11-22 第二轮，实现前堵漏）**：进度核实 A0–A7 全部未开始（git 仅 v0 提交，工作区纯文档改动），check.sh 实测 117 测试全绿、9 来源合规，STATUS 事实声称属实。四项实质修正回写子表：④A4 三票制引用了不存在的「双语词表」标注器 → 改两票 {rule, llm}（llm 缺省 null，R6）；⑤A1 判定级字段（state/stance_interval/gate_status）层级错位 → 拆分包络落点，不进卡片 schema；⑥A2 conflicting「区间含 0.5」判据在 20:10 主导场景误判 → 改两份额区间重叠判据，边界用例（20:10→conflicting / 21:30→supported / 15:15→conflicting）入测试；⑦A2 门禁 n 口径统一为去重后有极性样本数。A0 目标映射升级为三状态演示设计（conflict→conflicting / limited 21:30→supported / real→insufficient），前端文案改动最小。A3 增短文本守卫（<20 字符不聚类、阈值 0.85+）。
- **前端多页化口径（2026-11-22 第十二轮，用户给定目标设计图）**：场景深链从 `/?scenario=…` 变为 `/workbench?scenario=…`（落地页自动跳转兼容旧链）；check_web.sh 断言 URL 随之修改（断言逻辑未动，42→51 条）；组级假设标签从判定词改构成词「支持 / 反对并存」等（组级仍是布尔并集展示口径，判定唯一出口不变，ADR-0005 R1 不受影响）；产品概览落地页含自撰演示内容（卖点假设/支持/反对观点卡），全部带「模拟示例」标识、不含任何真实数据表述；工作台节头统计瓦片为**卡面计数**（含演示场景未去重卡），判定样本口径仍以横幅可追溯小字行（去重后 n）为准，两者并存不冲突。

## 五、已知阻塞与解除条件

| 阻塞 | 严重度 | 解除条件 |
|---|---|---|
| **德国消费者一手反馈零样本（L1）** | **最高** | 品牌方提供德国站反馈导出（含站点、时间、样本量字段） |
| 知乎 live 端点响应结构未核验（无凭据） | 中 | 申请 Access Secret 后 export → capture 脚本首跑核验；不符则修订 zhihu_client.py。无凭据报错路径已实测（exit 2 显式指引，不触网不耗额度）；**演示已不依赖此项**（真实快照已就位） |
| ~~知乎捕获脚本快照哈希顺序错误~~ | 已解除 | 2026-11-30 已重算治理字段后的 `content_sha256` 并补生成→加载回归；live 仍待凭据与端点核验 |
| LLM Token 补贴细则不明 | 中 | 向官方确认；**开发层已就绪**（ADR-0004：适配器 + 评测 `--classifier llm` + 缓存），凭据到位即可双域实测，期间立场抽取用规则基线（已建） |
| 知乎 API 实测额度 10 次/日 | 中 | 官方确认参赛额度；Demo 默认 snapshot（ADR-0002） |
| GERestaurant 许可书面确认（上游无 LICENSE 文件） | 低 | 正式商用前向作者确认；CC-BY-4.0 为推定依据，当前 `commercial_ok=false` |
| GDELT 时间覆盖稀 | 中 | 改用官方 ngrams 数据集或细化窗格（非本阶段阻塞） |
| Destatis 匿名取数被重定向 | 低 | 注册 GENESIS 账号（genesis.destatis.de） |
| ~~HF 本机不可达~~ | 已解除 | hf-mirror→官方 CDN 路径（余限制：datasets-server 不代理） |
| ~~知乎适配器零实现~~ / ~~立场抽取零实现~~ | 已解除 | 双路径适配器 + 规则基线落地 |

## 六、成果清单（按轮次与里程碑）

| 模块 | 内容 |
|---|---|
| 知乎 L2 侧（第三轮） | `zhihu_client.py`（Bearer+时间戳鉴权、配额守卫 30001→QuotaExhaustedError、PII 剔除先于截断、摘录≤300 不落全文、作者匿名化）+ `zhihu_snapshot.py`（快照 schema 校验、显式降级）+ capture 脚本（--dry-run 预检）+ 21 测试 |
| 包络扩展 | `/api/evidence` 追加 `l2_cards` / `l2_notice`（向后兼容，/demo 端点零改动）；L2 不进 resolve_stance 输入（含对抗断言） |
| 前端 L2 | 右栏「中文侧经验（L2·知乎）」小节：降级黄条 + 卡渲染 + 契约校验占位，三夹具镜像新包络 |
| 立场基线 | `stance_baseline.py`（~170 词词典、否定窗口翻转、ß/ss 与 ae/oe/ue 折叠、比较级负面规则、RuleHit 可解释）+ GERestaurant 全量评测（accuracy 0.610 / 宏 F1 0.533）+ 固定子集指标下限回归（13 测试） |
| 演示物料 | `docs/demo/`：演示说明（Runbook+合规自查）、录屏脚本（7 镜 170 秒）、三场景截图（目检确认）；`scripts/check_web.sh` 冒烟（37 断言 / 15s，未并入 check.sh） |
| 数据 | gerestaurant 四件套入库（fork 溯源如实记录） |
| 真实快照（第四轮） | 知乎快照换真实数据：11-18 CLI 采集片段 A/B/D 转录入库（引文/链接/时间戳逐字保留、作者匿名化），演示样例迁入测试夹具，real 场景前端/API/截图全部真实化，新增真实快照守护测试 |
| 数据源扩展（第五轮） | eu_comext 1,924 行（HS4202 中国→德国，月度求和与年度逐位互验 + 双数据集交叉校验）；marc 10,000 行（mteb 镜像路径，SHA-256 全留痕，域退化如实入档）；usage_bielefeld 查证入库（LREC 2014 / ODC-By 1.0，三判据精确命中，公开件不含原文如实声明）；双语检索式（中文查询 0→8 命中，词表对齐库内实测词频） |
| 叙事闭环（第六轮，纯文档） | 演示说明第八节：定位句（上线前尽职调查）／相关工作对比（逐行来源性质标注）／判定→建议动作映射／术语与引用规范／高频质疑预案／roadmap 一句话；录屏脚本改 8 镜 ≤180 秒（新增镜 7 验证日志闭环镜，镜 2 旁白按真实快照口径修正）；新增 `docs/demo/validation_log.md`（假设→判定→建议→决定→下一步留痕，首行用 2026-11-18 真实验证过程回填）；代码与数据零变更 |
| 文档统一（第七轮，纯文档） | 全库文档对齐至当前事实：README（硬约束 5 条、目录地图补 data/sources 与 docs/demo、自检含 check_web.sh）；data/sources/README.md（补 marc/eu_comext 来源行、合计 66,394 行及口径注、Motor vehicles 修正 1,504/3,255、补域退化与 CN8 缺口行、脚本表补全、章节重号修复）；CONSTRAINTS 层级表（L1 美国试点标注、L3 补 Comext）；演示说明前置（9 来源）；根目录数据源清单入库状态回填；devlog 补第六轮记录；工作区整理（docx 重命名）。**一致性审计收尾**：演示文档 real 场景「演示卡」旧口径修正（演示说明 §三表与 §七条 3、录屏脚本镜 3——real 夹具实测 6/6 全真实）；仓库外引用修正（STATUS §七 根目录清单路径、research/ 注记、快照 README 同步）；§二/§六 轮次指代明确化；README 自检描述去硬编码测试数。代码与数据零变更，check.sh + check_web.sh 全绿 |
| LLM 立场抽取适配层（第八轮，开发） | `services/stance_llm.py`：OpenAI 兼容 chat/completions 适配器（LLM_API_BASE/KEY/MODEL 三项齐备才可用），JSON 契约强制（stance 三类口径对齐 + reason 必填可解释），运行时故障逐条回退规则基线并显式标记，输入守卫 ≤300 清洗摘录、空文本短路、超长不触网；eval 脚本重构为可插拔 classifier（rule 模式报告逐字节不变，0.610/0.580 复现），新增 `--classifier llm`（磁盘缓存 data/sources/_eval_cache/ 可中断续跑、`--limit` 成本守卫、回退率统计入报告、报告写 llm_baseline_eval.md 不覆盖规则基线报告）；14 个新测试全离线（MockTransport）；ADR-0004；config 增 llm_* 三项 + .env.example 同步。**本机无凭据未做真实调用核验**（如实声明），凭据到位后零改动实测 |
| 公开上传准备（2026-11-22，第九轮） | 安全隐私审计全干净（无密钥/无真实邮箱/无路径泄露）；**MARC 从全部 git 历史移除**（禁再发布，filter-repo 重写，本地凭 raw 离线还原且 0.580/0.530 复现）；MIT LICENSE；多余文件与缓存清理（回收站）；README 公开化（简介配图 + 克隆须知 + 许可与数据节）；**fresh clone 冒烟抓到 L3 URL 隐藏依赖并修复**——克隆后 CI 同款三道全绿（117 测试）；分支统一 main |
| 算法工程规划（2026-11-22，文档） | 三领域（NLP / 量化金融 / 数据挖掘）可迁移方案收敛为统一框架写入 **ADR-0005**：五段管道+两横切+旁路、统一数据模型、六条对齐规则、**零训练硬约束**、代码落点与执行子表（A1–A7）入「下一步」；代码与数据零变更 |
| **判定链全量落地（2026-11-22，第十轮开发）** | **A2** `services/stats.py`（Wilson 95% 区间 + 门禁 + 决定线 decisive_share + 功效注记；对抗审查 C3/C4 修正口径：冲突=两份额区间重叠、门禁 n=有极性样本）；**A3** `services/evidence_dedup.py`（精确 3-gram Jaccard 全对比 + 并查集 + 短文本守卫 <20 字符 + 阈值 0.85 宁少合并）；**domain** `DecisionState` 四值（supported/refuted/insufficient/conflicting）+ `decide()` 管道（L1 过滤→去重→计数→门禁→区间→映射，R2 顺序内嵌不可绕过）+ 卡级字段（dedup/stance_votes/annotator_agreement/grade/downgrade_reasons）+ `stance_of_card` 承接单卡归一；**A4** `services/stance_aggregate.py` 两票制 {rule, llm}（C1 修正；llm 缺席 R6 显式传播，分歧→insufficient R4）；**A1** 契约分层落地（卡级进 schema+dataclass+前端校验；判定级 DecisionOut 进包络——C2 修正）；**A0** demo 扩卡（conflict 15:15+2 重复摘录→conflicting、limited 21:9→supported，30 条手写互异德语评论）；前端四值同步（DecisionState/StanceBanner 四键+判定可追溯小字行/TS 侧 Wilson 镜像 fallback/hypotheses 组级展示口径）；**夹具同源生成** `scripts/gen_web_fixtures.py`（fixtures=后端响应快照，消除漂移）；**A5** `scripts/build_l1_sample_frame.py`（美国试点星级×时间分层 30 条精确达标，tier_caveat 入清单）；**A6** 叙事批（演示说明 8.2.1 三层定位/AVeriTeC 收紧/GRADE 如实定位、8.5 新增 5 条质疑预案、2.2-2.4 验收清单重写、录屏脚本扩卡注记、validation_log 第 2 行闭环留痕）；**测试 117→169**（test_stats/test_dedup/test_aggregate/test_decision 边界用例 20:10→conflicting、21:9→supported、R2 端到端黄金用例「30 条复制→门禁拦下」）；check_web 37→42 断言 |
| **前端统一设计系统（2026-11-22，第十一轮开发）** | 布局四落地：`main.css` 全量重写为 **tokens 化设计系统**（灰阶三层 bg/panel/line、唯一品牌强调色 --accent、统一 6px 圆角、字阶 11/12/13/15/17、tabular 数字、两级间距节奏 8-12/20、全交互元素 hover 态）；**结构**：三栏平铺 → 判定仪表带（深色锚点，三态=左边框+标题色，可追溯小字保留）+ 左假设导航（sticky 紧凑行）+ 证据分节面板（支持/反对中缝线对照，证据卡→32px 行式）+ 附录两列（L2 知乎 + 待验证问题与节同形态）；**合规不动**：三态色系统、演示卡斜纹底+角标、`?scenario=` URL、六必现字段、契约占位——**全部组件 DOM 与类名零变更，check_web.sh 42 断言零修改全绿**；设计依据：Awwwards SOTM 三站气质借鉴（Dropbox 色块分类学/Anime.js 蓝图溯源/Terminal 克制排版）+ 8 灵感站实测（Siteinspire/Mobbin/Refero 等单点缀色·灰阶三层·hover 纪律），预览稿与过程稿已随 2026-11-25 交接区清理移除；SOTM 第三方参考图与 QA 验收截图已于 2026-11-26 清理 |
| **产品级多页工作台改版（2026-11-22，第十二轮开发）** | 用户给定目标设计图（产品工作台 + 左右布局），两轮预览稿后落地：①**多页外壳** `AppShell.vue`（侧栏：teal logo + 2.0 徽标 + 我的工作空间卡（可折叠 64px 图标栏）+ 当时三项导航（产品概览/卖点验证工作台/历史验证项目；现为四项，另含 L1 人工复核） + 底部实验室语块与「极客松演示版本 MVP」徽标；顶栏：面包屑 + 「演示模式 · Mock 数据」chip + 用户位）；②**产品概览落地页** `/`（hero 卖点之问 + 「一次卖点验证，如何发生」模拟示例卡 + 四步方法 + 判定→动作 CTA，品牌色切换 teal `#087f75`，演示内容全带「模拟示例」标识）；③**工作台迁 `/workbench`**（工具行=场景切换+产品×市场检索；判定带 meta 简化，数据模式/来源/生成时间移侧栏底部；节头统计瓦片 支持/反对/语境三格计数，组头黑块计数取消；**空组不再渲染占位**，黄底空状态卡承担空态；未归属证据 `<details>` 默认收起；证据卡来源链接单行域名化+完整 URL 进 href，每卡合规长文案收进侧栏页面级提示条一处）；④**历史验证项目 `/history`** 诚实空态（演示构建不持久化，不虚构数据）；⑤**语义修正**：组级假设标签改构成词「支持 / 反对并存 / 有一手支持 / 缺 L1 一手反馈」（`hypotheses.ts` STATUS_META），与判定带结论词区分，消除 limited 场景红绿打架；结论词统一 `useEvidence.DECISION_LABEL`；⑥**兼容**：旧深链 `/?scenario=…` 在落地页自动跳 `/workbench?scenario=…`；⑦ check_web.sh **42→51 断言**（URL 改 `/workbench` + 9 条落地页断言），51/51 全绿；三场景截图重拍进 `docs/demo/screenshots/`（新增 landing.png），演示说明/录屏脚本 URL、左中右栏措辞、卡底合规说明位置、组级 pill 口径全部同步；**合规不动**：三态色、斜纹+角标、六必现字段、契约占位、深色判定带唯一锚点、`?scenario=` 语义 |
| **全应用统一设计规范 + 判定带仪表化（2026-11-23，第十三轮开发）** | 用户指令「整个应用的样式都要有统一的规范和风格」+ Awwwards SOTM 检索（31 站筛 8 候选，Terminal Industries/Anime.js/Oryzo/Kriss.ai 等模式提炼）后落地：①**统一规范入 tokens**：`main.css` 头注释扩为全应用规范（色彩：teal 只作品牌色、三态语义专用绿/红/黄、模拟示例语境一律橙；圆角两级 12/6；徽标三形态 status-pill/badge/tag 不混用；字阶 11/12/13/15/17/22/42；交互纪律 hover+全局 `:focus-visible`）；修正真实不一致：落地页 tag--ok 原 teal 底 → 统一三态绿（tag--conflict 删除，ACTIONS「证据冲突」改 tag--bad 红）；②**判定带仪表化**（Anime.js 刻度盘 + Oryzo 测量手柄语言）：新组件 `IntervalGauge.vue`（纯 SVG 零依赖，band/plain 两色板一份几何）——判定带 trace 文字行下新增 Wilson 区间标尺（支持绿/反对红 whisker 跨决定线 0.5，冲突=重叠、有限支持=下界刚过线、real=空轨道+门禁提示），trace 文字保留（断言依赖）；③**判定公式唯一出口**：`useEvidence.decideFromVotes` 导出（fallbackDecision 重构为调用它），工作台兜底与落地页演示器共用一份口径；④**落地页「样本量→判定」交互演示器**（Terminal ROI 计算器模式的诚实版）：滑块 n/k 实时跑产品真实公式，三个 `test_decision.py` 同款真实边界用例预设（15:15/21:9/9:21），带「模拟示例 · 公式为产品真实口径」标识、零编造数字；⑤**FAQ 手风琴**（`<details>`，4 条 = 演示说明 8.5 质疑预案）；⑥**四步方法升级编号大卡**；⑦ check_web **51→56 断言**全绿；四张演示截图重拍（landing 新增验收小节 2.0 + 三场景补标尺验收条目）；**合规不动**：三态色/斜纹角标/六必现字段/契约占位/深色判定带唯一锚点 |
| **启用前清单逐项核对 + 许可原件补齐（2026-11-23，第十四轮）** | 按 `checklists/CrossPilot_接入数据与启用前操作清单.md` 逐项核对（详见 devlog 当日条）：①修复两缺口——`data/licenses/` 由空目录补为 7 份许可原件 + README 索引（CC0/Apache/CC-BY 官方文本直存，ODC-By/Eurostat/GDELT 官方页留痕，Amazon 学术许可从 marc raw `_LICENSE` AST 提取），第十二轮新增的 landing.png 补 git add；②核验通过：manifest↔REGISTRY 层级 9/9 一致、Safety Gate 519 品类过滤、GDELT/BENCHMARK/快照降级/混排/配额/前端强制项/署名/marc 出库全部有结构或断言守护；③阻塞如实标注：B1 四项凭据未配置（.env 不存在），路径 B live 重采、LLM live 首跑核验均待凭据；路径 A 无新源待接、路径 C 第十三轮已合规执行。代码与数据行为零变更，双自检复跑全绿 |

| **美国/巴西公开评论数据（2026-11-30，第六十三轮）** | 新增 `amazon_us_travel`（2,550 条美国旅行收纳相关评论 / 774 商品）与 `olist_brazil`（98,410 条评论 + 101,388 条评论—商品映射）；两国 raw、provenance、manifest、README、PII 与许可边界齐全，11 来源结构/时间/质量校验通过。两国数据均不进入德国证据 API |
| **GitHub 公开托管（2026-11-26）** | 创建 public 仓库 `SilverBullet-Yu/crosspilot` 并推送 main（4 提交 / 148 文件）；CI 首跑 success；移除 `provenance_resume.csv` 空壳并同步 manifest / README 的缺口申报（`a844366`）；本仓库配置 `http.version=HTTP/1.1` 以适配本机网络 |

提交署名 Ziyi Shen + Boyu Chen；提交前 `bash scripts/check.sh` 与 `check_web.sh` 必须全绿。

## 七、交接必读

| 文件 | 作用 |
|---|---|
| `README.md` | 产品简介、核心能力、真实性边界、快速使用、页面、文档与许可证 |
| `docs/CONSTRAINTS.md` | **五条硬约束 + 赛事合规红线，改代码前必读** |
| `docs/demo/演示说明.md` | **演示 Runbook 与合规自查清单，路演前必读** |
| `docs/demo/validation_log.md` | 验证闭环留痕：假设→检索→判定→建议→决定→下一步 |
| `data/sources/README.md` | 数据区总索引 |
| `data/sources/<source>/README.md` | 单源字段、许可、约束、复现命令 |
| `data/snapshots/README.md` | 快照区合规状态与预跑替换步骤 |
| `docs/adr/` | 设计决策；ADR-0002 快照模式、ADR-0003 数据区与中断恢复、ADR-0004 LLM 立场抽取适配层、ADR-0005 多领域方法组合与对齐契约（零训练） |
| `docs/devlog/` | 创作真实性佐证，赛事核验用 |
| `docs/checklists/CrossPilot_接入数据与启用前操作清单.md` | 接入新数据源、从演示态切换到投入使用前的逐项核对 |
| `docs/research/CrossPilot_证据调研清单_2026-11-18_回填版.md` | P0 取证现状（2026-11-18 快照，P0 结论仍成立） |
| `docs/requirements/data/CrossPilot_2.0_数据源与交付形式清单.md` | 数据源许可、优先级与交付规格 |

> 注：上表所列清单与调研文档均位于 `docs/` 内；§3.4 的取证材料位于 `docs/research/`。

## 八、数据区操作速查

```
# 八道自检（提交前必跑）
bash scripts/check.sh

# 前端冒烟（录屏/提交前必跑，118 断言：工作台三场景 + 落地页 + 历史页门禁 + L1 复核 + UI 组件库 + 双条件原型契约 + 文档元数据/静态发现文件）
bash scripts/check_web.sh

# 从本地 raw 重建主表，零网络请求
.venv/Scripts/python.exe data/sources/_scripts/rebuild_from_raw.py

# 抓取中断后只补缺失期次，可反复运行
.venv/Scripts/python.exe data/sources/_scripts/resume_safety_gate.py

# Amazon Reviews 试点（镜像路径，中断可续）
.venv/Scripts/python.exe data/sources/_scripts/fetch_amazon_reviews.py

# 知乎快照预跑（凭据经 shell 导出——.env 只是记录模板，脚本不自动加载；无凭据真跑 exit 2 显式报错；先预检再真跑）
export ZHIHU_ACCESS_SECRET=<secret>
.venv/Scripts/python.exe scripts/capture_zhihu_snapshot.py --dry-run
.venv/Scripts/python.exe scripts/capture_zhihu_snapshot.py

# 立场基线评测（全量 GERestaurant；--dataset marc 含两域对照）
.venv/Scripts/python.exe scripts/eval_stance_baseline.py

# LLM 立场抽取双域实测（需先导出 LLM_API_BASE / LLM_API_KEY / LLM_MODEL；--limit 仅成本冒烟）
.venv/Scripts/python.exe scripts/eval_stance_baseline.py --classifier llm --limit 200
.venv/Scripts/python.exe scripts/eval_stance_baseline.py --classifier llm --dataset marc --sample-size 200 --seed 42

# 联调：后端 8000 + 前端 3000
.venv/Scripts/python.exe -m uvicorn crosspilot_api.main:app --app-dir apps/api/src --port 8000
cd apps/web && npm run dev
```

新增数据源时必须同时做三件事，缺一则 `check.sh` 红灯：在 `apps/api/src/crosspilot_api/services/datasets.py:REGISTRY` 登记并由适配器显式调用闸门；产出四件套（README / 主表 / provenance / manifest），raw 本地必须留存且公开仓库默认不分发；覆盖不完整或存在截断时在 manifest 与 README 双向声明（基准语料用 `corpus_type: benchmark` + `time_coverage_applicable: false` 声明）。
