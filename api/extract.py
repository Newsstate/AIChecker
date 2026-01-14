import logging
import requests
from bs4 import BeautifulSoup
from readability import Document

logging.basicConfig(level=logging.DEBUG)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

def fetch_and_extract(url, timeout=18):
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=timeout)
        html = r.text or ""
    except Exception as e:
        logging.error("fetch_error url=%s err=%s", url, str(e))
        return {"ok": False, "error": "fetch_failed"}

    try:
        doc = Document(html)
        title = (doc.short_title() or "").strip()
        content_html = doc.summary(html_partial=True)
        soup = BeautifulSoup(content_html, "lxml")
        for tag in soup(["script","style","noscript","iframe"]):
            tag.decompose()
        text = "\n\n".join([p.get_text(" ", strip=True) for p in soup.find_all(["p","li"]) if p.get_text(strip=True)])
        hs = [h.get_text(" ", strip=True) for h in soup.find_all(["h1","h2","h3"]) if h.get_text(strip=True)]
        meta_desc = ""
        try:
            full = BeautifulSoup(html, "lxml")
            md = full.find("meta", attrs={"name":"description"})
            if md and md.get("content"):
                meta_desc = md.get("content").strip()
        except Exception:
            meta_desc = ""
        if not text or len(text) < 200:
            fallback = BeautifulSoup(html, "lxml")
            for tag in fallback(["script","style","noscript","iframe"]):
                tag.decompose()
            text = "\n\n".join([p.get_text(" ", strip=True) for p in fallback.find_all(["p","li"]) if p.get_text(strip=True)])
            hs = [h.get_text(" ", strip=True) for h in fallback.find_all(["h1","h2","h3"]) if h.get_text(strip=True)]
            t = fallback.title.get_text(" ", strip=True) if fallback.title else ""
            title = title or t
        return {"ok": True, "title": title, "metaDescription": meta_desc, "text": text, "headings": hs}
    except Exception as e:
        logging.error("extract_error url=%s err=%s", url, str(e))
        return {"ok": False, "error": "extract_failed"}
