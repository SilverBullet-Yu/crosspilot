# CrossPilot 文档索引

> 最后更新：2026-12-03（按 `8a54534` 同步六页入口、演示步骤、验收基线与真实证据边界）

## 交接入口

1. 先读[交接状态页](status/STATUS.md)（当前状态）；安装与页面入口见[项目首页](../README.md)。
2. 启用或接入数据前读 `checklists/CrossPilot_接入数据与启用前操作清单.md`。
3. 需要理解产品方案与需求时读 `requirements/prd/` 与 `requirements/data/`；`requirements/deliverables/` 下的 DOCX 是 2026-11-26 历史交付快照，当前验收以 Markdown 源文件与 `status/STATUS.md` 为准。
4. 需要复核证据与报告时读 `research/`、`reports/`。按日期记录的调研、审计、开发与验证历史保留当时口径，不用它们判断当前前端或 CI 状态。

## 开发文档

| 目录 | 内容 |
|---|---|
| `adr/` | 架构决策记录，一个决策一个文件 |
| `../apps/web/DESIGN.md` | 前端设计规范、组件状态与新增内容边界 |
| `demo/` | [演示 Runbook](demo/演示说明.md)、[录屏脚本](demo/录屏脚本.md)与[验证日志](demo/validation_log.md) |
| `devlog/` | 开发日志，赛事创作真实性佐证 |
| `development.md` | 提交前自检、Vitest/Playwright、依赖锁、Schema 门禁与资源/版本边界 |

## 路径约定

文档中的 `apps/`、`docs/`、`data/`、`scripts/` 等开发路径均相对仓库根目录。
