"""封装 GitHub 远端操作：自动探测本机代理并固定可用的 SSL/HTTP 参数。

本机直连 GitHub 会被重置，schannel 也可能中断推送。本脚本探测可用的本地
代理端口，统一拼装 `git -c` 参数，避免每次手工附加代理与 SSL 选项。

用法：
    python scripts/git_sync.py fetch
    python scripts/git_sync.py pull --rebase
    python scripts/git_sync.py push
    python scripts/git_sync.py status
    python scripts/git_sync.py --direct fetch
    python scripts/git_sync.py --proxy-port 7890 fetch
    python scripts/git_sync.py --print fetch
"""

from __future__ import annotations

import argparse
import os
import socket
import subprocess
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PROXY_HOST = "127.0.0.1"
CANDIDATE_PORTS = (7897, 7890, 7891, 10809, 10808, 1080, 8080, 8888)
PROXY_ENV_NAMES = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy")
SSL_BACKEND = "openssl"
HTTP_VERSION = "HTTP/1.1"
POST_BUFFER = "524288000"


def port_is_open(port: int, timeout: float = 0.3) -> bool:
    """判断本机端口上是否有程序在监听。"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((PROXY_HOST, port)) == 0


def parse_port(url: str) -> int | None:
    """从代理 URL 中解析端口号，无法解析时返回 None。"""
    tail = url.rsplit(":", 1)[-1].split("/", 1)[0].strip()
    try:
        port = int(tail)
    except ValueError:
        return None
    return port if 0 < port < 65536 else None


def detect_proxy_port(explicit: int | None = None) -> int | None:
    """返回可用代理端口：显式指定优先，其次环境变量，最后按候选端口探测。"""
    if explicit is not None:
        return explicit
    for name in PROXY_ENV_NAMES:
        found = parse_port(os.environ.get(name, ""))
        if found is not None:
            return found
    for port in CANDIDATE_PORTS:
        if port_is_open(port):
            return port
    return None


def build_command(args: list[str], proxy_port: int | None) -> list[str]:
    """拼装带代理与 SSL 参数的 git 命令行。"""
    command = ["git", "-C", str(REPO_ROOT)]
    if proxy_port is not None:
        proxy = f"http://{PROXY_HOST}:{proxy_port}"
        command += ["-c", f"http.proxy={proxy}", "-c", f"https.proxy={proxy}"]
    command += [
        "-c",
        f"http.sslBackend={SSL_BACKEND}",
        "-c",
        f"http.version={HTTP_VERSION}",
        "-c",
        f"http.postBuffer={POST_BUFFER}",
    ]
    return command + args


def run_with_retry(command: list[str], retries: int) -> int:
    """执行 git 命令；失败时按退避重试，应对代理链路偶发中断。"""
    code = 1
    for attempt in range(1, retries + 2):
        code = subprocess.run(command, cwd=str(REPO_ROOT), check=False).returncode
        if code == 0:
            return 0
        if attempt <= retries:
            delay = 3 * attempt
            print(f"第 {attempt} 次尝试失败（退出码 {code}），{delay} 秒后重试")
            time.sleep(delay)
    return code


def main(argv: list[str] | None = None) -> int:
    """入口：解析参数、探测代理、执行 git 命令并透传退出码。"""
    parser = argparse.ArgumentParser(description="带代理探测的 Git 远端操作封装")
    parser.add_argument(
        "action",
        choices=["fetch", "pull", "push", "status", "remote", "log"],
        help="要执行的 git 子命令",
    )
    parser.add_argument("--proxy-port", type=int, default=None, help="显式指定本机代理端口")
    parser.add_argument("--direct", action="store_true", help="忽略代理，直接连接")
    parser.add_argument("--print", dest="dry_run", action="store_true", help="只打印命令不执行")
    parser.add_argument("--retries", type=int, default=2, help="失败后的重试次数，默认 2")
    args, extra = parser.parse_known_args(argv)

    proxy_port = None if args.direct else detect_proxy_port(args.proxy_port)
    target = proxy_port if proxy_port is not None else 0
    command = build_command([args.action, *extra], proxy_port)
    print(f"连接方式: {'直连' if proxy_port is None else f'http://{PROXY_HOST}:{target}'}")
    print("命令:", " ".join(command))
    if args.dry_run:
        return 0
    return run_with_retry(command, max(0, args.retries))


if __name__ == "__main__":
    raise SystemExit(main())
