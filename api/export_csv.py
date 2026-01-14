from http.server import BaseHTTPRequestHandler
import csv
import io
import logging
from ._util import _read_body, _send_text

logging.basicConfig(level=logging.DEBUG)

FIELDS = [
    "url","title","score","risk","wordCount","uniqueWordRatio","paragraphs","avgParagraphWords","aiRisk","intentMatch"
]

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        _send_text(self, 200, "", "text/plain; charset=utf-8")

    def do_POST(self):
        body = _read_body(self)
        rows = body.get("results") or []
        if not isinstance(rows, list):
            return _send_text(self, 400, "error: results_must_be_list")

        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            m = r.get("metrics") or {}
            w.writerow({
                "url": r.get("url",""),
                "title": (r.get("title","") or "").replace("\n"," ").strip(),
                "score": r.get("score",""),
                "risk": r.get("risk",""),
                "wordCount": m.get("wordCount",""),
                "uniqueWordRatio": m.get("uniqueWordRatio",""),
                "paragraphs": m.get("paragraphs",""),
                "avgParagraphWords": m.get("avgParagraphWords",""),
                "aiRisk": m.get("aiRisk",""),
                "intentMatch": m.get("intentMatch",""),
            })

        _send_text(self, 200, buf.getvalue(), "text/csv; charset=utf-8")
