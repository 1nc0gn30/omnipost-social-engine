"""Tests for Shareable Compose Links (v2.6.0).

Pins the ?tab=&style=&text=&tags= contract between the copy control, the
one-shot applier, the tab/style allowlists, the direct click wiring (no new
inline handlers), the real control IDs in public/index.html, plus the 2.6.0
release version pins.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HTML = (REPO / "public" / "index.html").read_text()


def test_share_button_present_and_wired():
    assert 'id="copy-compose-link"' in HTML
    assert 'aria-label="Copy shareable compose link"' in HTML
    assert "getElementById('copy-compose-link')" in HTML
    assert "addEventListener('click'" in HTML
    assert 'id="fmt-style"' in HTML
    assert 'id="fmt-text"' in HTML
    assert 'id="fmt-tags"' in HTML


def test_oneshot_applier():
    assert "function applyComposeFromURL()" in HTML
    assert "function copyComposeLink(" in HTML
    assert "function buildComposeLink()" in HTML
    assert "__composeConsumed" in HTML
    assert "applyComposeFromURL();" in HTML
    assert "runFormat();" in HTML


def test_values_validated():
    assert "COMPOSE_TABS.includes(tab)" in HTML
    assert "COMPOSE_STYLES.includes(st)" in HTML
    assert "['composer', 'splitter', 'hooks', 'agent']" in HTML
    assert "'normal', 'bold', 'italic', 'bold_italic', 'monospace', 'underline', 'strikethrough'" in HTML
    assert ".slice(0, 2000)" in HTML
    assert ".slice(0, 200)" in HTML


def test_serialized_ids_exist_in_html():
    for tid in ("composer", "splitter", "hooks", "agent"):
        assert f'id="tab-{tid}"' in HTML, f"missing tab {tid}"


def test_no_new_inline_handlers_for_compose():
    assert HTML.count('id="copy-compose-link"') == 1
    assert "onclick=\"copyComposeLink" not in HTML


def test_version_pinned():
    assert "v2.6 SOVEREIGN" in HTML
    assert "v2.5 SOVEREIGN" not in HTML
    assert '"version": "2.6.0"' in (REPO / "package.json").read_text()
