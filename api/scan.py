from http.server import BaseHTTPRequestHandler
import logging
from ._util import _read_body, _send_json, _normalize_url, _now_ms
from .extract import fetch_and_extract
from .scoring import analyze

logging.basicConfig(level=logging.DEBUG)

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        _send_json(self, 200, {"ok": True})

    def do_POST(self):
        body = _read_body(self)
        urls = body.get("urls") or []
        if not isinstance(urls, list):
            return _send_json(self, 400, {"ok": False, "error": "urls_must_be_list"})

        urls = [_normalize_url(u) for u in urls]
        urls = [u for u in urls if u]
        if len(urls) == 0:
            return _send_json(self, 400, {"ok": False, "error": "no_urls"})

        urls = urls[:50]

        started = _now_ms()
        results = []
        for u in urls:
            ex = fetch_and_extract(u)
            if not ex.get("ok"):
                results.append({"url": u, "ok": False, "error": ex.get("error")})
                continue
            s = analyze(ex.get("text",""), title=ex.get("title",""), meta_desc=ex.get("metaDescription",""), headings=ex.get("headings") or [])
            results.append({
                "url": u,
                "ok": True,
                "title": ex.get("title",""),
                "metaDescription": ex.get("metaDescription",""),
                "score": s["score"],
                "risk": s["risk"],
                "metrics": s["metrics"],
                "reasons": s["reasons"],
                "suggestions": s["suggestions"],
            })

        took_ms = _now_ms() - started
        _send_json(self, 200, {"ok": True, "count": len(results), "tookMs": took_ms, "results": results})
