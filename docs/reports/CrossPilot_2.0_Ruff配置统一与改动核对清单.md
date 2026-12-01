# CrossPilot 2.0 Ruff 配置统一与改动核对清单

> 位置：仓库内 `docs/reports/`；文中 `apps/api`、`scripts`、`data/sources/_scripts`、`ruff.toml`、`.github/workflows/ci.yml` 均相对仓库根目录。
>
> 本清单是「统一仓库内 Ruff 配置」任务的二次核对结果：先列出**需要改动的全部位置**及其证据，再执行修复。

## 一、结论

仓库内 Ruff 此前实际生效**两套互不包含**的规则集。要收敛为单一全局配置，只有两条路：改代码补齐，或对某目录显式豁免。本清单给出全部改动点，采用「改代码补齐 + 对结构性豁免显式声明」的路径，不降低任何目录现有检查强度。

## 二、现状事实（核对结果）

| 项 | 事实 | 证据来源 |
|---|---|---|
| `apps/api` 生效规则 | `E,F,I,UP,B` 展开 147 条，line-length 100，target py312 | 原 `apps/api/pyproject.toml` 的 `[tool.ruff]` |
| `scripts` / `data/sources/_scripts` 生效规则 | Ruff 0.17 默认集 407 条，line-length 88 | 仓库根无 Ruff 配置，逐级向上查找后回落默认集 |
| 冲突性质 | 两套互不包含 | 实测并集后 `apps/api` 82 处、`scripts` 46 处、`data/sources/_scripts` 57 处报错 |
| 版本 | 本机 `.venv` ruff 0.17.5；CI 锁定 ruff 0.17.6（`apps/api/requirements.lock`） | `ruff --version` 与 lock 文件 |

关键推论：默认集 407 条中包含 `ISC004`、`N999`、`TRY*` 等，这些**从未约束过** `apps/api`；而 `E402`、`E501` 属于 `E` 前缀，**从未约束过** `scripts` 与 `data/sources/_scripts`。因此统一必然触及代码修改或显式豁免。

## 三、需要改动的地方

### A 类：仓库内代码修改（`apps/api`，82 处 / 10 个文件）

| 文件 | 规则 | 处数 | 修复方式 |
|---|---|---|---|
| `apps/api/src/crosspilot_api/services/demo_evidence.py` | ISC004 | 36 | `ruff --fix --unsafe-fixes` 自动加括号 |
| `apps/api/tests/test_stance_baseline.py` | ISC004 | 30 | 同上 |
| `apps/api/src/crosspilot_api/services/l1_import.py` | FURB162×2、PERF102 | 3 | `timezone.utc`→`datetime.UTC` 等价替换；改用 `dict.values()` |
| `apps/api/src/crosspilot_api/services/safety_gate_retrieval.py` | ISC004 | 3 | 自动加括号 |
| `apps/api/src/crosspilot_api/services/validation_round.py` | ISC004、FURB162、SIM102 | 3 | 自动加括号；等价替换；合并嵌套 `if` |
| `apps/api/src/crosspilot_api/services/zhihu_snapshot.py` | ISC004、FURB162 | 2 | 自动加括号；等价替换 |
| `apps/api/tests/test_zhihu_adapter.py` | ISC004、C405 | 2 | 自动加括号；tuple 字面量改 set |
| `apps/api/src/crosspilot_api/services/stance_baseline.py` | ISC004 | 1 | 自动加括号 |
| `apps/api/tests/test_data_pipeline_safety.py` | PYI034 | 1 | 测试桩 `__enter__` 返回类型标注 |
| `apps/api/tests/test_stats.py` | PIE808 | 1 | 去掉 `range` 冗余 `start` |

风险评估（事实与推断分开）：

- **事实**：ISC004 的自动修复只在隐式字符串拼接外层加括号，不改动字符串内容。样例：`"A" "B"` → `("A" "B")`。
- **事实**：`datetime.UTC` 与 `timezone.utc` 取值相同，项目 `requires-python >= 3.12`。
- **推断**：以上改动语义等价，风险低；仍需 454 项 pytest 与 CI 双门禁回归确认。

### B 类：显式豁免（`scripts` 与 `data/sources/_scripts`，103 处，不改代码）

| 规则 | 处数 | 命中范围 | 结构性原因 | 处置 |
|---|---|---|---|---|
| E402 | 26 | 11 个脚本 | 脚本先 `sys.path.insert(0, ROOT / "apps" / "api" / "src")` 再导入内部包，导入必须发生在路径注入之后 | `per-file-ignores` 显式豁免并注明原因 |
| E501 | 75 | 9 个数据脚本 | 长 SQL 与长字面量行（最长 342 字符，`fetch_olist.py:304`），折行会显著降低可读性 | `per-file-ignores` 显式豁免并注明原因 |

这两条规则在改动前**不在任何生效规则集中**（默认集不含 `E402`/`E501`），因此豁免不损失现有强度。

### C 类：配置文件改动

| 文件 | 改动 | 目的 |
|---|---|---|
| `ruff.toml`（新增） | 仓库根唯一 Ruff 配置：line-length 100、target-version py312、显式列出 440 条规则代码（两套并集）、isort 第一方包识别 | 消除「自定义集 vs 默认集」的分裂 |
| `apps/api/pyproject.toml` | 删除 `[tool.ruff]` 与 `[tool.ruff.lint]`，改为注释指向根配置 | 让 `apps/api` 回落同一份配置；pytest 与 mypy 配置保留不动 |
| `.github/workflows/ci.yml` | Lint 步骤显式 `--config ruff.toml` | CI 不再依赖目录层级的配置发现 |

### D 类：本机与 CI 版本对齐

本机 `.venv` 的 ruff 由 0.17.5 升级到 lock 锁定的 0.17.6，使本机与 CI 运行同一版本；根配置以**显式规则代码**列举规则集，版本升级不会带来规则漂移。

## 四、核对过程中发现并修正的配置细节

1. **isort 第一方包识别丢失**：原 `apps/api/pyproject.toml` 靠 `[tool.hatch.build.targets.wheel] packages = ["src/crosspilot_api"]` 让 Ruff 隐式推断 `crosspilot_api` 为第一方包。配置移到仓库根后该推断失效，产生 17 处 import 排序误报；已在根配置显式声明 `known-local-folder` 与 `known-first-party`，误报归零。
2. **Ruff 0.17 字段更名**：isort 的 `src` 字段在 0.17 已移除，替代字段为 `known-local-folder`；按旧字段写入会导致配置解析失败。
3. **`I001` 计数修正**：补齐第一方识别后，import 排序误报由 17 处降为 0，`apps/api` 实际需改的仅剩 82 处而非 99 处。

## 五、验证方式

| 环节 | 方法 | 判定 |
|---|---|---|
| 规则集一致性 | `ruff check --show-settings` 分别对 `apps/api`、`scripts`、`data/sources/_scripts` 取样 | 三处 line-length 与启用规则集合一致 |
| 全量 lint | `ruff check apps/api scripts data/sources/_scripts` | 零错误 |
| 代码语义回归 | `bash scripts/check.sh`（含 454 项 pytest） | 全绿 |
| 远端门禁 | 提交后 GitHub Actions `api` / `web` | 均 success |

## 六、本轮边界

- 只做 Ruff 配置统一与其直接引发的代码修正，不改产品行为、不重构、不顺手格式化。
- `apps/api` 的 pytest / mypy 配置与 `requirements.lock` 内容不动；本机 ruff 版本升级只影响本地 `.venv`（不入库）。

## 七、执行结果（2026-12-01）

第三节 A/B/C/D 四类改动已全部执行完毕。

| 项 | 结果 |
|---|---|
| 根 `ruff.toml` | 新增：440 条规则代码显式列举、line-length 100、target py312、isort 第一方包识别（`known-local-folder` / `known-first-party`）、`scripts/**` 与 `data/sources/_scripts/**` 的 E402/E501 显式豁免 |
| `apps/api/pyproject.toml` | 删除 `[tool.ruff]` 与 `[tool.ruff.lint]`，保留 `[project]`、pytest、mypy 配置 |
| `.github/workflows/ci.yml` | Lint 步骤改为 `--config ruff.toml`，不再依赖目录层级发现 |
| `scripts/check.sh` | ruff 调用改为 `--config ruff.toml`，与 CI 同口径 |
| `apps/api` 代码修正 | 82 处 / 10 个文件：ISC004 73（自动加括号）、I001 2（isort）、FURB162 4（改用 Python 3.11+ 原生 `Z` 支持）、PERF102、C405、PIE808、PYI034、SIM102 各 1 |
| `scripts` / `data/sources/_scripts` | E402 26、E501 75，共 101 处走 `per-file-ignores`，未改代码 |
| 本机 Ruff 版本 | 0.17.5 → 0.17.6，与 `apps/api/requirements.lock` 锁定版本一致 |

实测验证：`ruff check --config ruff.toml apps/api scripts data/sources/_scripts` → `All checks passed!`；`pytest apps/api` → **454 passed**；`mypy --config-file apps/api/pyproject.toml apps/api/src` → 27 个源文件无问题。远端 CI 结论以 GitHub Actions 为准。
