"""查询 GitHub Actions 最近运行的 CI 结论，无需本机安装 gh CLI。

仅访问公开仓库的只读 API；若设置了 GITHUB_TOKEN 环境变量则附带令牌。
最新一次运行失败时返回退出码 1，便于脚本化判断。

用法：
    python scripts/ci_status.py
    python scripts/ci_status.py --limit 5
    python scripts/ci_status.py --sha 52f042a
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import urllib.error
import urllib.request
from typing import Any

from git_sync import REPO_ROOT, detect_proxy_port

DEFAULT_REPO = "SilverBullet-Yu/crosspilot"
API_ROOT = "https://api.github.com"
USER_AGENT = "crosspilot-ci-status"


def build_opener(proxy_port: int | None) -> urllib.request.OpenerDirector:
    """按可用代理构造 opener；无代理时直连。"""
    if proxy_port is None:
        return urllib.request.build_opener()
    proxy = f"http://127.0.0.1:{proxy_port}"
    handler = urllib.request.ProxyHandler({"http": proxy, "https": proxy})
    return urllib.request.build_opener(handler)


def request_json(opener: urllib.request.OpenerDirector, url: str) -> dict[str, Any]:
    """发起只读 GET 请求并解析 JSON 响应。"""
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with opener.open(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"预期 JSON 对象，实际为 {type(payload).__name__}")
    return payload


def print_runs(runs: list[dict[str, Any]]) -> None:
    """打印每次运行的关键字段。"""
    for run in runs:
        sha = str(run.get("head_sha", ""))[:7]
        print(
            f"{sha} status={run.get('status')} conclusion={run.get('conclusion')} "
            f"{run.get('created_at')} {run.get('html_url', '')}"
        )


def print_jobs(
    opener: urllib.request.OpenerDirector, repo: str, run_id: int
) -> None:
    """打印指定运行的 job 结论。"""
    payload = request_json(opener, f"{API_ROOT}/repos/{repo}/actions/runs/{run_id}/jobs")
    for job in payload.get("jobs", []):
        print(f"  job {job.get('name')}: {job.get('status')}/{job.get('conclusion')}")


def resolve_sha(sha: str) -> str:
    """把短 SHA 解析为完整 SHA；本地无法解析时原样返回。"""
    completed = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "rev-parse", sha],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode == 0:
        resolved = completed.stdout.strip()
        if resolved:
            return resolved
    return sha


def main(argv: list[str] | None = None) -> int:
    """入口：查询运行列表，按需展开 job 明细并给出退出码。"""
    parser = argparse.ArgumentParser(description="查询 GitHub Actions CI 状态")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="owner/name，默认本仓库")
    parser.add_argument("--limit", type=int, default=5, help="查询的运行条数")
    parser.add_argument("--sha", default=None, help="只展开该提交的运行与 job 明细")
    args = parser.parse_args(argv)

    opener = build_opener(detect_proxy_port())
    url = f"{API_ROOT}/repos/{args.repo}/actions/runs?per_page={max(1, args.limit)}"
    if args.sha:
        url += f"&head_sha={resolve_sha(args.sha)}"
    try:
        payload = request_json(opener, url)
    except (urllib.error.URLError, TimeoutError, TypeError, ValueError) as error:
        print(f"查询失败: {error}")
        return 2

    runs = [run for run in payload.get("workflow_runs", []) if isinstance(run, dict)]
    print(f"仓库: {args.repo}（最近 {len(runs)} 次运行）")
    print_runs(runs)

    if args.sha:
        matched = [run for run in runs if str(run.get("head_sha", "")).startswith(args.sha)]
        for run in matched:
            print(f"提交 {args.sha} 的 job 明细:")
            print_jobs(opener, args.repo, int(run.get("id", 0)))
        if not matched:
            print(f"没有找到提交 {args.sha} 对应的运行记录")

    if not runs:
        return 0
    latest = runs[0]
    if latest.get("status") != "completed":
        print("最新运行尚未结束")
        return 0
    return 1 if latest.get("conclusion") == "failure" else 0


if __name__ == "__main__":
    raise SystemExit(main())
