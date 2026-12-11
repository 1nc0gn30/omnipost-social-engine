"""
Unit tests for Omnipost Studio UI Server and REST APIs in omnipost_social_engine.
"""

import json
import time
import urllib.error
import urllib.request
import pytest

from omnipost_social_engine.ui_server import OmnipostServer


@pytest.fixture(scope="module")
def running_server():
    """Start an OmnipostServer on an ephemeral port for testing and stop after tests."""
    server = OmnipostServer(host="127.0.0.1", port=0)
    server.start(background=True)
    # Give server a moment to bind and listen
    time.sleep(0.1)
    yield server
    server.stop()


class TestStudioServerEndpoints:
    def test_get_root_serves_html(self, running_server):
        req = urllib.request.Request(f"{running_server.url}/")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            assert "text/html" in resp.headers.get("Content-Type", "")
            body = resp.read().decode("utf-8")
            assert "Omnipost" in body

    def test_get_api_health(self, running_server):
        req = urllib.request.Request(f"{running_server.url}/api/health")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["status"] == "ok"
            assert data["service"] == "omnipost-studio"

    def test_get_api_mcp_config(self, running_server):
        req = urllib.request.Request(f"{running_server.url}/api/mcp/config")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "claude_desktop" in data
            assert "cursor" in data

    def test_get_api_diagnostics(self, running_server):
        req = urllib.request.Request(f"{running_server.url}/api/diagnostics?platform=twitter")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["engine"] == "Omnipost Social Engine"
            assert "twitter" in data["platform_limits"]

    def test_get_api_hooks(self, running_server):
        req = urllib.request.Request(f"{running_server.url}/api/hooks?topic=DeveloperTools&count=4")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert len(data["hooks"]) == 4

    def test_post_api_format(self, running_server):
        payload = json.dumps({
            "text": "Server format test",
            "platform": "twitter",
            "style": "bold",
            "hashtags": ["api"],
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/format",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "𝗦𝗲𝗿𝘃𝗲𝗿" in data["text"]
            assert data["is_valid"] is True

    def test_post_api_split(self, running_server):
        payload = json.dumps({
            "text": "Paragraph A.\n\nParagraph B.\n\nParagraph C.",
            "limit": 25,
            "numbering": True,
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/split",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["total_posts"] >= 3

    def test_post_api_hooks(self, running_server):
        payload = json.dumps({
            "topic": "Python Performance",
            "niche": "backend",
            "count": 6,
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/hooks",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert len(data["hooks"]) == 6

    def test_post_api_analyze(self, running_server):
        payload = json.dumps({
            "text": "Are you using Python stdlib? Let me know below 👇",
            "platform": "twitter",
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/analyze",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "score" in data
            assert data["metrics"]["has_cta"] is True

    def test_post_api_export(self, running_server):
        payload = json.dumps({
            "campaign": "sample",
            "format": "csv",
            "preset": "buffer",
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/export",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "Date,Text,Media,Campaign" in data["content"]

    def test_options_cors(self, running_server):
        req = urllib.request.Request(f"{running_server.url}/api/health", method="OPTIONS")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 204
            assert resp.headers.get("Access-Control-Allow-Origin") == "http://127.0.0.1"

    def test_invalid_json_payload_returns_400(self, running_server):
        req = urllib.request.Request(
            f"{running_server.url}/api/format",
            data=b"invalid json bytes",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(req)
        assert exc_info.value.code == 400

    def test_not_found_endpoint_returns_404(self, running_server):
        req = urllib.request.Request(f"{running_server.url}/api/non_existent_route", method="POST")
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(req)
        assert exc_info.value.code == 404

    def test_get_api_accessibility(self, running_server):
        import urllib.parse
        q = urllib.parse.urlencode({"alt": "Diagram of neural network layers", "post": "Deep learning paper update"})
        req = urllib.request.Request(f"{running_server.url}/api/accessibility?{q}")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["alt_evaluation"]["is_valid_length"] is True

    def test_post_api_accessibility(self, running_server):
        payload = json.dumps({
            "alt": "Photo of Mars rover landing.",
            "post": "Big news regarding the rover mission!",
            "platform": "bluesky",
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/accessibility",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["cleaned_alt_text"] == "Mars rover landing."
            assert data["platform"] == "bluesky"

    def test_post_api_utm_build(self, running_server):
        payload = json.dumps({
            "base_url": "https://myapp.com/features",
            "source": "twitter",
            "medium": "social",
            "campaign": "v4_launch",
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/utm/build",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "utm_source=twitter" in data["final_url"]
            assert "utm_campaign=v4_launch" in data["final_url"]

    def test_post_api_utm_sanitize(self, running_server):
        payload = json.dumps({
            "url": "https://myapp.com?fbclid=xyz&utm_source=newsletter",
            "keep_utm": True,
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/utm/sanitize",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["stripped"] is True
            assert "fbclid" not in data["cleansed_url"]
            assert "utm_source=newsletter" in data["cleansed_url"]

    def test_post_api_utm_campaign_links(self, running_server):
        payload = json.dumps({
            "base_url": "https://myapp.com",
            "campaign": "promo",
            "platforms": ["twitter", "linkedin"],
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/utm/campaign-links",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "twitter" in data["links"]
            assert "linkedin" in data["links"]

    def test_post_api_utm_tag_post(self, running_server):
        payload = json.dumps({
            "text": "Check out https://myapp.com now!",
            "platform": "twitter",
            "campaign": "launch",
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/utm/tag-post",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "utm_source=twitter" in data["tagged_text"]

    def test_post_api_utm_vanity(self, running_server):
        payload = json.dumps({
            "target_url": "https://myapp.com",
            "title": "Welcome Page",
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{running_server.url}/api/utm/vanity",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "<!DOCTYPE html>" in data["html"]
            assert "Welcome Page" in data["html"]


class TestLoopbackGuards:
    """DNS-rebinding, origin, body-cap, and header regression tests (audit #065)."""

    @staticmethod
    def _raw(host, port, method, path, body=None, extra_headers=None):
        import http.client as _httpc
        conn = _httpc.HTTPConnection(host, port, timeout=10)
        headers = {"Host": f"{host}:{port}", "Connection": "close"}
        if extra_headers:
            headers.update(extra_headers)
        try:
            conn.request(method, path, body=body, headers=headers)
        except (BrokenPipeError, ConnectionResetError):
            pass
        resp = conn.getresponse()
        data = resp.read()
        conn.close()
        return resp.status, {k.lower(): v for k, v in resp.getheaders()}, data

    @staticmethod
    def _spoofed(port, method, path, host, body=None, extra_headers=None):
        import http.client as _httpc
        conn = _httpc.HTTPConnection("127.0.0.1", port, timeout=10)
        headers = {"Host": host, "Connection": "close"}
        if extra_headers:
            headers.update(extra_headers)
        try:
            conn.request(method, path, body=body, headers=headers)
        except (BrokenPipeError, ConnectionResetError):
            pass
        resp = conn.getresponse()
        data = resp.read()
        conn.close()
        return resp.status, {k.lower(): v for k, v in resp.getheaders()}, data

    def test_evil_host_rejected(self, running_server):
        status, _, _ = self._spoofed(running_server.port, "GET", "/api/health", "evil.example.invalid")
        assert status == 403
        status, _, _ = self._spoofed(
            running_server.port, "POST", "/api/format", "evil.example.invalid",
            body=b"{}", extra_headers={"Content-Type": "application/json"},
        )
        assert status == 403

    def test_evil_origin_post_rejected(self, running_server):
        status, _, _ = self._raw(
            "127.0.0.1", running_server.port, "POST", "/api/format",
            body=b'{"text": "hi"}',
            extra_headers={"Content-Type": "application/json", "Origin": "https://evil.example.invalid"},
        )
        assert status == 403

    def test_security_headers_and_banner(self, running_server):
        import urllib.request as _u
        with _u.urlopen(f"{running_server.url}/api/health") as resp:
            assert resp.status == 200
            assert resp.headers.get("X-Frame-Options") is None
            assert resp.headers.get("X-Content-Type-Options") == "nosniff"
            assert "strict-origin" in (resp.headers.get("Referrer-Policy") or "")
            csp = resp.headers.get("Content-Security-Policy") or ""
            assert "frame-ancestors" in csp and "http://127.0.0.1:3000" in csp
            assert resp.headers.get("Server", "").startswith("OmniPost")
            assert "Python" not in resp.headers.get("Server", "")

    def test_body_cap_and_bad_length(self, running_server):
        big = b"x" * (1_048_576 + 8)
        status, _, _ = self._raw(
            "127.0.0.1", running_server.port, "POST", "/api/format",
            body=big, extra_headers={"Content-Type": "application/json"},
        )
        assert status == 413

    def test_invalid_count_param_rejected(self, running_server):
        import urllib.request as _u
        import urllib.error as _e
        req = _u.Request(f"{running_server.url}/api/hooks?topic=t&count=notanint")
        try:
            with _u.urlopen(req) as resp:
                status = resp.status
        except _e.HTTPError as he:
            status = he.code
        assert status == 400

