from __future__ import annotations

import csv
import importlib.util
import json
import sys
import urllib.error
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Self

import pytest

SCRIPTS = Path(__file__).resolve().parents[3] / "data" / "sources" / "_scripts"
INDEX_BODY = b"""<weeklyReports><weeklyReport>
<year>2026</year><week>1</week><publicationDate>2026-01-08</publicationDate>
<reference>REF-101</reference>
<URL>https://example.test/report/101?lang=en&amp;view=full,</URL>
</weeklyReport></weeklyReports>"""
REPORT_BODY = b"""<report><notifications>
<caseNumber>CASE-101</caseNumber><reference>A12/0001/26</reference>
<category>Toys</category><product>Travel bag</product><name>Test bag</name>
<brand>Test brand</brand><riskType>Injury</riskType><level>Serious</level>
<danger>Test danger</danger><measures>Test measures</measures>
<notifyingCountry>Germany</notifyingCountry><countryOfOrigin>China</countryOfOrigin>
</notifications></report>"""


def _load_script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


common = _load_script("common")
rebuild = _load_script("rebuild_from_raw")
resume = _load_script("resume_safety_gate")
comext = _load_script("fetch_eu_comext")


class _Response:
    status = 200

    def __init__(self, body: bytes) -> None:
        self.body = body

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def read(self) -> bytes:
        return self.body


def _responses(
    monkeypatch: pytest.MonkeyPatch, outcomes: Iterator[bytes | Exception]
) -> None:
    def urlopen(_request: object, *, timeout: int) -> _Response:
        assert timeout > 0
        outcome = next(outcomes)
        if isinstance(outcome, Exception):
            raise outcome
        return _Response(outcome)

    monkeypatch.setattr(common.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(common.time, "sleep", lambda _seconds: None)


def _always_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    def urlopen(_request: object, *, timeout: int) -> _Response:
        assert timeout > 0
        raise urllib.error.URLError("offline regression fixture")

    monkeypatch.setattr(common.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(common.time, "sleep", lambda _seconds: None)


def _safety_gate_out(tmp_path: Path) -> Path:
    out = tmp_path / "eu_safety_gate"
    raw = out / "raw"
    raw.mkdir(parents=True)
    (raw / "weekly_report_index.xml").write_bytes(INDEX_BODY)
    return out


def _write_old_outputs(out: Path) -> tuple[Path, Path]:
    table = out / "safety_gate_de_alerts_2021_2026.csv"
    manifest = out / "manifest.json"
    table.write_bytes(b"old,published\nkeep,me\n")
    manifest.write_bytes(b'{"old": true}\n')
    return table, manifest


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _comext_doc() -> bytes:
    dimensions = {
        "freq": {"A": 0},
        "time": {"2025": 0},
        "reporter": {"DE": 0},
        "partner": {"CN": 0},
        "flow": {"1": 0},
        "product": {"4202": 0},
        "indicators": {"VALUE_EUR": 0},
    }
    return json.dumps({
        "version": "2.0",
        "class": "dataset",
        "id": list(dimensions),
        "size": [1] * len(dimensions),
        "dimension": {
            name: {"category": {"index": {code: index},
                                 "label": {code: code}}}
            for name, values in dimensions.items()
            for code, index in values.items()
        },
        "value": {"0": 12345},
    }).encode()


def _write_csv(path: Path, rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle).writerows(rows)


def test_resume_report_failure_is_nonzero_and_keeps_old_table(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = _safety_gate_out(tmp_path)
    table, manifest = _write_old_outputs(out)
    monkeypatch.setattr(resume, "OUT", out)
    monkeypatch.setattr(rebuild, "SOURCES", tmp_path)
    monkeypatch.setattr(
        resume, "rebuild_safety_gate", lambda: pytest.fail("失败后不得重建"), raising=False
    )
    _always_fail(monkeypatch)

    assert resume.main() == 1
    assert table.read_bytes() == b"old,published\nkeep,me\n"
    assert manifest.read_bytes() == b'{"old": true}\n'
    assert not (out / "raw" / "report_101.xml").exists()
    calls = _read_csv(out / "provenance_resume.csv")
    assert len(calls) == 3
    assert [call["http_status"] for call in calls] == ["ERR"] * 3
    assert [call["note"] for call in calls] == [
        "resume REF-101 attempt=1 URLError",
        "resume REF-101 attempt=2 URLError",
        "resume REF-101 attempt=3 URLError",
    ]


def test_resume_index_failure_is_nonzero_and_records_attempts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "eu_safety_gate"
    out.mkdir()
    table, _manifest = _write_old_outputs(out)
    monkeypatch.setattr(resume, "OUT", out)
    monkeypatch.setattr(
        resume, "rebuild_safety_gate", lambda: pytest.fail("失败后不得重建"), raising=False
    )
    _always_fail(monkeypatch)

    assert resume.main() == 1
    assert table.read_bytes() == b"old,published\nkeep,me\n"
    calls = _read_csv(out / "provenance_resume.csv")
    assert len(calls) == 3
    assert all(call["http_status"] == "ERR" for call in calls)


def test_resume_success_downloads_and_rebuilds_offline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = _safety_gate_out(tmp_path)
    monkeypatch.setattr(resume, "OUT", out)
    monkeypatch.setattr(rebuild, "SOURCES", tmp_path)
    _responses(monkeypatch, iter([REPORT_BODY]))

    assert resume.main() == 0
    assert (out / "raw" / "report_101.xml").read_bytes() == REPORT_BODY
    rows = _read_csv(out / "safety_gate_de_alerts_2021_2026.csv")
    assert len(rows) == 1
    assert rows[0]["case_number"] == "CASE-101"
    assert rows[0]["source_url"] == "A12/0001/26"
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["coverage_complete"] is True
    assert manifest["rebuilt_from_raw"] is True
    calls = _read_csv(out / "provenance_resume.csv")
    assert len(calls) == 1
    assert calls[0]["http_status"] == "200"


def test_resume_corrupt_download_fails_rebuild_and_keeps_old_table(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = _safety_gate_out(tmp_path)
    table, manifest = _write_old_outputs(out)
    monkeypatch.setattr(resume, "OUT", out)
    monkeypatch.setattr(rebuild, "SOURCES", tmp_path)
    _responses(monkeypatch, iter([b"<broken>"]))

    assert resume.main() == 1
    assert (out / "raw" / "report_101.xml").read_bytes() == b"<broken>"
    assert table.read_bytes() == b"old,published\nkeep,me\n"
    assert manifest.read_bytes() == b'{"old": true}\n'
    assert len(_read_csv(out / "provenance_resume.csv")) == 1


def test_rebuild_corrupt_xml_does_not_publish_or_replace_outputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = _safety_gate_out(tmp_path)
    table, manifest = _write_old_outputs(out)
    (out / "raw" / "report_101.xml").write_bytes(REPORT_BODY)
    (out / "raw" / "report_999.xml").write_bytes(b"<broken>")
    monkeypatch.setattr(rebuild, "SOURCES", tmp_path)

    assert rebuild.rebuild_safety_gate() == -1
    assert table.read_bytes() == b"old,published\nkeep,me\n"
    assert manifest.read_bytes() == b'{"old": true}\n'
    assert not (out / "provenance_from_raw.csv").exists()


def test_rebuild_valid_xml_publishes_table_and_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = _safety_gate_out(tmp_path)
    table, _manifest = _write_old_outputs(out)
    (out / "raw" / "report_101.xml").write_bytes(REPORT_BODY)
    monkeypatch.setattr(rebuild, "SOURCES", tmp_path)

    assert rebuild.rebuild_safety_gate() == 1
    rows = _read_csv(table)
    assert len(rows) == 1
    assert rows[0]["case_number"] == "CASE-101"
    assert rows[0]["report_reference"] == "REF-101"
    assert rows[0]["source_url"] == "A12/0001/26"
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["reports_fetched"] == 1
    assert manifest["coverage_complete"] is True
    assert manifest["de_rows"] == 1


def test_comext_retry_appends_failed_and_successful_same_url_calls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "eu_comext"
    out.mkdir()
    url = comext.build_url("A", "4202")
    old_rows = [
        ["eu_comext", url, "503", "0", "1.00", "old-sha", "2026-01-01T00:00:00Z",
         "old attempt"],
        ["eu_comext", "https://example.test/other", "200", "10", "1.00", "other-sha",
         "2026-01-01T00:00:01Z", "other call"],
    ]
    _write_csv(out / "provenance.csv", [[
        "source", "url", "http_status", "bytes", "elapsed_s", "sha256",
        "fetched_at_utc", "note",
    ], *old_rows])
    monkeypatch.setattr(comext, "OUT", out)
    monkeypatch.setattr(comext, "RAW_DIR", out / "raw")
    monkeypatch.setattr(comext, "FREQS", ("A",))
    monkeypatch.setattr(comext, "PRODUCTS", ("4202",))
    _responses(monkeypatch, iter([urllib.error.URLError("retry"), _comext_doc()]))

    assert comext.main() == 0
    rows = _read_csv(out / "provenance.csv")
    assert rows[:2] == [dict(zip(rows[0], row, strict=True)) for row in old_rows]
    assert [row["http_status"] for row in rows[2:]] == ["ERR", "200"]
    assert [row["note"] for row in rows[2:]] == [
        "A_4202 attempt=1 URLError",
        "A_4202 attempt=2",
    ]
    assert rows[0]["url"] == rows[2]["url"] == rows[3]["url"] == url
    table_rows = _read_csv(out / comext.MAIN_TABLE)
    assert len(table_rows) == 1
    assert table_rows[0]["value"] == "12345"


def test_comext_no_new_calls_preserves_provenance_and_succeeds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "eu_comext"
    out.mkdir()
    provenance = out / "provenance.csv"
    original = (
        b"source,url,http_status,bytes,elapsed_s,sha256,fetched_at_utc,note\r\n"
        b"eu_comext,https://example.test/old,200,10,1.00,old,2026-01-01T00:00:00Z,old\r\n"
    )
    provenance.write_bytes(original)
    monkeypatch.setattr(comext, "OUT", out)
    monkeypatch.setattr(comext, "RAW_DIR", out / "raw")
    monkeypatch.setattr(comext, "FREQS", ("A",))
    monkeypatch.setattr(comext, "PRODUCTS", ("4202",))
    comext.save_raw(out, comext.raw_path("A", "4202").name, _comext_doc())
    monkeypatch.setattr(
        comext, "fetch", lambda *_args, **_kwargs: pytest.fail("不得重复抓取")
    )

    assert comext.main() == 0
    assert provenance.read_bytes() == original
    assert len(_read_csv(out / comext.MAIN_TABLE)) == 1
