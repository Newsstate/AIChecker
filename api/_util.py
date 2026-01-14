import json
import re
import time
import logging

logging.basicConfig(level=logging.DEBUG)

def _read_body(req):
    length = int(req.headers.get("content-length", "0") or "0")
    raw = req.rfile.read(length) if length > 0 else b""
    try:
        return json.loads(raw.decode("utf-8") or "{}")
    except Exception as e:
        logging.error("json_parse_error=%s", str(e))
        return {}

def _send_json(req, status, obj):
    payload = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    req.send_response(status)
    req.send_header("Content-Type", "application/json; charset=utf-8")
    req.send_header("Cache-Control", "no-store")
    req.send_header("Access-Control-Allow-Origin", "*")
    req.send_header("Access-Control-Allow-Methods", "POST, OPTIONS, GET")
    req.send_header("Access-Control-Allow-Headers", "Content-Type")
    req.end_headers()
    req.wfile.write(payload)

def _send_text(req, status, text, content_type="text/plain; charset=utf-8"):
    payload = (text or "").encode("utf-8")
    req.send_response(status)
    req.send_header("Content-Type", content_type)
    req.send_header("Cache-Control", "no-store")
    req.send_header("Access-Control-Allow-Origin", "*")
    req.send_header("Access-Control-Allow-Methods", "POST, OPTIONS, GET")
    req.send_header("Access-Control-Allow-Headers", "Content-Type")
    req.end_headers()
    req.wfile.write(payload)

def _normalize_url(u):
    u = (u or "").strip()
    if not u:
        return ""
    if not re.match(r"^https?://", u, re.I):
        u = "https://" + u
    return u

def _now_ms():
    return int(time.time() * 1000)
