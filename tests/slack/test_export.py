from datetime import datetime
from pathlib import Path
from unittest.mock import Mock

import pytest

from rapporto.source.slack.core import SlackThreadExporter


@pytest.mark.parametrize(
    ("title", "slug"),
    [("qa-bot 2025W14", "qa-bot-2025w14"), ("测试 / Résumé!", "测试-résumé"), ("", "thread")],
)
def test_export_filenames(tmp_path, monkeypatch, title, slug):
    timestamp = int(datetime(2025, 3, 31, 12, 20).timestamp())
    client = Mock()
    client.conversations_info.return_value = {"channel": {"name": "team-crazy-banana"}}
    client.conversations_replies.return_value = {
        "messages": [{"ts": str(timestamp), "text": title, "files": [{"name": "QA notes (1).pdf"}]}]
    }
    monkeypatch.setattr("rapporto.source.slack.core.SlackClient", lambda token: client)
    exporter = SlackThreadExporter("unused")
    download = Mock(return_value=True)
    monkeypatch.setattr(exporter, "_download_file", download)

    exporter.export_thread(f"https://acme.slack.com/archives/C123/p{timestamp}000000", tmp_path)

    markdown = tmp_path / f"team-crazy-banana_{slug}_2025-03-31_12-20.md"
    attachment = "attachments/qa-notes-1_2025-03-31_12-20_1.pdf"
    assert Path(download.call_args.args[1]) == tmp_path / attachment
    assert f"]({attachment})" in markdown.read_text(encoding="utf-8")
