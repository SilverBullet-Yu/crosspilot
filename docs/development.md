# 开发与复现

## 提交前自检

```bash
# 后端、契约与数据：Ruff、mypy strict、pytest、Schema 指纹、演示/fixtures 复现、11 来源结构/时间/质量
bash scripts/check.sh

# 前端：vue-tsc、生产构建与 SSR 冒烟
bash scripts/check_web.sh

# 前端纯函数单测
cd apps/web && npm test

# 浏览器 E2E（首次运行先安装 Chromium）
npx playwright install chromium
npm run test:e2e
```

本地 `check.sh` 执行严格数据校验。公开仓库 CI 使用 `validate_sources.py --public` 与 `validate_quality.py --public`，明确跳过按许可不分发的 MARC 主表和未分发 raw，其余结构、覆盖与质量校验照常执行。

## 当前验证基线（2026-12-03）

- `check.sh`：八道全绿，Ruff、mypy strict（27 文件）、454 项 pytest、Schema、演示/fixtures 与 11 来源结构/时间/质量校验通过。
- `check_web.sh`：vue-tsc、生产构建与 118/118 SSR 断言通过。
- Vitest：48/48；Chromium E2E：22/22（`npm run test:e2e -- --workers=1`，5 个测试文件）。浏览器套件用 `apps/web/e2e/mock-api.mjs`，不是 FastAPI 真联调、知乎实时检索、真人运营试用或公网部署。当前 Playwright 配置在 CI 使用 1 worker、失败最多重试 2 次。
- 2026-11-30 旧版 Lighthouse 桌面快照（六页改版后未重测）：可访问性、最佳实践、SEO、代理可访问性树均为 100。
- CI 使用 `python -m ruff` 并输出 GitHub 注解；带 shebang 的 Python CLI 脚本必须在 Git 中保留可执行模式，否则 Linux Ruff `EXE001` 会失败。
- Ruff 配置统一由仓库根 `ruff.toml` 提供，是全仓库唯一来源（显式列出 440 条规则代码，line-length 100、target py312）；`apps/api/pyproject.toml` 不再单独声明 `[tool.ruff]`。CI 与 `scripts/check.sh` 均显式 `--config ruff.toml`，本机与 CI 使用同一份配置、同一 Ruff 版本（`apps/api/requirements.lock` 锁定 0.17.6）。`scripts/**` 与 `data/sources/_scripts/**` 对 E402（先 `sys.path` 注入再导入）与 E501（长 SQL/字面量）显式豁免，核对依据见 `docs/reports/CrossPilot_2.0_Ruff配置统一与改动核对清单.md`。升级 Ruff 时必须人工审查新增规则并同步更新 `ruff.toml` 与核对清单；显式规则集是防漂移门槛，不是自动覆盖新规则的机制。
- 2026-12-01 数据/代码提交 `57c8b0c` 已推送；修复提交 `52f042a` 消除了新增脚本的 `EXE001`，该提交 CI `api` / `web` 均 success。真实案例 readiness 仍为 `blocked`。

## Git 远端与 CI 查询

- 本机直连 GitHub 不稳定：直连会出现 `curl 28 Recv failure: Connection was reset`，走 schannel 的 push 可能报 `server closed abruptly`，改走 openssl 后仍偶发 `TLS connect error: unexpected eof`。仓库级 `.git/config` 已固定 `http.proxy=http://127.0.0.1:7897`、`https.proxy` 同值、`http.sslBackend=openssl`、`http.version=HTTP/1.1`、`http.postBuffer=524288000`，优先在 Git for Windows Bash 中运行 `git fetch origin`，用 `git merge --ff-only origin/main` 同步，核对范围后用 `git push origin main`；传输失败时不能仅凭本地 `origin/main` 判定远端已更新；改动前备份见 `.git/config.bak-2026-12-01`（不入库）。
- 代理端口变化或需要直连时用脚本切换，不要手工拼参数：`python scripts/git_sync.py fetch|pull|push|status`，可选 `--proxy-port <端口>`、`--direct`、`--print`（只打印命令不执行）。脚本依次按显式参数、代理环境变量、常用端口探测。
- 代理链路仍可能偶发中断，脚本对失败默认重试 2 次（退避 3 秒、6 秒），用 `--retries N` 调整；裸 `git push` 遇 TLS EOF 时可直接重试。
- 查 GitHub Actions 结论用 `python scripts/ci_status.py [--limit N] [--sha <短 SHA>]`，只读公开 API，无需安装 `gh`；`--sha` 走 GitHub 的 `head_sha` 过滤，精确到该提交的运行，不受列表条数限制；最新一次运行失败时返回退出码 1，可直接用于脚本判断。

## 页面与证据复现

- 六个产品页及路由见[项目首页](../README.md)；`/workbench`、`/history` 保持兼容。SSR 保留核心页面/数据契约断言；六页新增交互和布局由浏览器套件覆盖。
- 默认离线场景中，`real` 的德国 L1=0、知乎 L2=3、L3=8。`/zhihu`、`/research` 读取本地真实快照；手动链接只带入会话；`/embed` 与新建准备页不连接外部服务。
- `NUXT_PUBLIC_API_BASE` 指向本地 FastAPI 只切换支持 API 的页面；要复现真实 API 快照，按[演示说明](demo/演示说明.md)单独联调，不能用 Mock E2E 代替。

## 依赖与契约

- Python 依赖由 `apps/api/requirements.lock` 固定版本与 SHA-256；bootstrap/CI 使用 `pip install --require-hashes` 安装并执行 `pip check`。
- 更新 Python 依赖后，用 `uv pip compile apps/api/pyproject.toml --extra dev --generate-hashes --universal --python-version 3.12 --output-file apps/api/requirements.lock` 重新生成锁文件。
- 共享证据 Schema 使用 `scripts/check_contract_schema.py` 计算规范指纹并锁定安全不变量；语义兼容性另由领域测试覆盖。经人工复核后可用 `--write` 显式更新 `data/contracts/manifest.json`。

## 资源与版本边界

- 去重/冲突检测最多 1000 张卡；轮次归档目录最多 5 MiB；单次 SSR/API 证据包最多 300 张卡。超限显式拒绝，不静默截断。
- 前端保持 Nuxt 4.6。Nuxt 4.7 已完成临时副本评估：类型检查与构建通过，但 audit 风险未下降且新增弃用警告，因此不升级。
- 知乎捕获脚本的 `content_sha256` 重算缺陷已修复，并补“生成→加载”回归测试；live 首跑仍待 Access Secret 与端点响应核验。

## 相关文档

- [当前状态与交接](status/STATUS.md)
- [接入数据与启用前清单](checklists/CrossPilot_接入数据与启用前操作清单.md)
- [开发日志](devlog/2026-11.md)
