# 开发与复现

## 提交前自检

```bash
# 后端、契约与数据：Ruff、mypy strict、pytest、Schema 指纹、演示/fixtures 复现、9 来源结构/时间/质量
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

## 依赖与契约

- Python 依赖由 `apps/api/requirements.lock` 固定版本与 SHA-256；bootstrap/CI 使用 `pip install --require-hashes` 安装并执行 `pip check`。
- 更新 Python 依赖后，用 `uv pip compile apps/api/pyproject.toml --extra dev --generate-hashes --universal --python-version 3.12 --output-file apps/api/requirements.lock` 重新生成锁文件。
- 共享证据 Schema 使用 `scripts/check_contract_schema.py` 计算规范指纹并锁定安全不变量；语义兼容性另由领域测试覆盖。经人工复核后可用 `--write` 显式更新 `data/contracts/manifest.json`。

## 资源与版本边界

- 去重/冲突检测最多 1000 张卡；轮次归档目录最多 5 MiB；单次 SSR/API 证据包最多 300 张卡。超限显式拒绝，不静默截断。
- 前端保持 Nuxt 4.6。Nuxt 4.7 已完成临时副本评估：类型检查与构建通过，但 audit 风险未下降且新增弃用警告，因此不升级。

## 相关文档

- [当前状态与交接](status/STATUS.md)
- [接入数据与启用前清单](checklists/CrossPilot_接入数据与启用前操作清单.md)
- [开发日志](devlog/2026-11.md)
