from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import httpx
import pytest

from crosspilot_api.services import zhihu_snapshot
from crosspilot_api.services.pii import contains_pii
from crosspilot_api.services.stance_llm import StanceInputError, classify_stance_llm
from crosspilot_api.services.zhihu_client import ZhihuExtraction, sanitize_excerpt

CFG = {"api_base": "https://api.example.com/v1", "api_key": "test", "model": "test"}


@pytest.mark.parametrize(
    "text",
    [
        "联系 test@example.com",
        "电话 +49 30 12345678",
        "手机号 13800138000",
        "住址 北京市朝阳区建国路88号",
        "证件号 11010519491231002X",
        "我叫张三",
    ],
)
def test_shared_pii_patterns_cover_contact_and_chinese_identity(text: str) -> None:
    assert contains_pii(text)


def test_llm_rejects_pii_before_transport() -> None:
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(500)

    transport = httpx.MockTransport(handler)
    with pytest.raises(StanceInputError, match="个人数据"):
        classify_stance_llm("住址 北京市朝阳区建国路88号", transport=transport, **CFG)
    assert calls == []


def test_snapshot_loader_rewashes_and_rejects_tampering(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    doc = zhihu_snapshot.build_snapshot_document(
        "测试",
        [
            ZhihuExtraction(
                "标题",
                "普通从业经验",
                "https://www.zhihu.com/question/1",
                date(2026, 1, 1),
                "zh-author:test",
            ),
        ],
    )
    path = tmp_path / "snapshot.json"
    path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(zhihu_snapshot, "snapshot_path", lambda query: path)
    cards, notice = zhihu_snapshot.load_zhihu_snapshot("测试")
    assert notice is None and len(cards) == 1

    doc["cards"][0]["excerpt"] = "篡改后的内容"
    path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    cards, notice = zhihu_snapshot.load_zhihu_snapshot("测试")
    assert cards == [] and notice and "content_sha256" in notice


def test_snapshot_loader_rejects_unwashed_chinese_pii(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    doc = zhihu_snapshot.build_snapshot_document(
        "测试",
        [
            ZhihuExtraction(
                "标题",
                "普通从业经验",
                "https://www.zhihu.com/question/1",
                date(2026, 1, 1),
                "zh-author:test",
            ),
        ],
    )
    doc["cards"][0]["excerpt"] = "住址 北京市朝阳区建国路88号"
    doc["content_sha256"] = zhihu_snapshot.snapshot_content_sha256(doc)
    path = tmp_path / "snapshot.json"
    path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(zhihu_snapshot, "snapshot_path", lambda query: path)
    cards, notice = zhihu_snapshot.load_zhihu_snapshot("测试")
    assert cards == [] and notice and "隐私规则" in notice
    assert contains_pii(sanitize_excerpt("住址 北京市朝阳区建国路88号")) is False
