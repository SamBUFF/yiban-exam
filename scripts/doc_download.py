# -*- coding: utf-8 -*-
"""易班优课「学习资料 / 学习文库」批量下载。

只下载，不做停留阅读。要点：
  · `/documents` 页的下载链接是**客户端渲染**的，直接 urllib 拉 HTML 拿不到 → 必须先 navigate 再用 eval 读 DOM；
  · 浏览器里 fetch 这些下载链接会 `Failed to fetch`、`/new` 打开也不落盘 → 用「页面 Cookie + urllib 直连 + 跟 301」。

用法:
    python doc_download.py --tid <TID> --gid 11008858 --out 文库资料
    python doc_download.py --tid <TID> --gid 11008858 --out 文库资料 --dry-run

--tid 是已登录优课的 CDP target id；脚本会把它导航到 documents 页（自己开的 tab 才这么做）。
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request

BASE = "http://localhost:3456"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def cdp(path, data="", timeout=90):
    req = urllib.request.Request(BASE + path, data=data.encode("utf-8"), method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def ev(tid, js):
    try:
        return json.loads(cdp("/eval?target=" + tid, js)).get("value")
    except Exception:  # noqa: BLE001
        return None


LIST_JS = """
(function(){
  var out=[];
  document.querySelectorAll("li").forEach(function(li){
    var a=li.querySelector('a[href*="/download"]');
    if(!a) return;
    var m=/document\\/(\\d+)\\/download/.exec(a.getAttribute("href")||"");
    if(!m) return;
    var p=li.querySelector("p.title");
    out.push({id:m[1], title:p?p.innerText.trim():""});
  });
  return JSON.stringify(out);
})()
"""


def list_docs(tid, gid):
    cdp("/navigate?target=" + tid, "https://www.yooc.me/group/%s/documents" % gid)
    for _ in range(10):
        time.sleep(1.5)
        raw = ev(tid, LIST_JS)
        if raw:
            try:
                docs = json.loads(raw)
            except Exception:  # noqa: BLE001
                docs = []
            if docs:
                return docs
    return []


def http(url, cookie, timeout=180):
    req = urllib.request.Request(url, headers={
        "Cookie": cookie,
        "Referer": "https://www.yooc.me/group/",
        "User-Agent": UA,
    })
    return urllib.request.urlopen(req, timeout=timeout)


def safe_name(s, fallback):
    s = re.sub(r'[\\/:*?"<>|\n\r\t]+', "_", s or "").strip()
    s = s[:80] or fallback
    if not s.lower().endswith(".pdf"):
        s += ".pdf"
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tid", required=True)
    ap.add_argument("--gid", required=True)
    ap.add_argument("--out", default="文库资料")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    cookie = ev(a.tid, "document.cookie") or ""
    if not cookie:
        raise SystemExit("拿不到 document.cookie —— 确认 --tid 指向已登录 yooc.me 的 tab")

    docs = list_docs(a.tid, a.gid)
    print("发现 %d 份资料" % len(docs), flush=True)
    if not a.dry_run:
        os.makedirs(a.out, exist_ok=True)

    for i, d in enumerate(docs, 1):
        label = d.get("title") or ("document_%s" % d["id"])
        print("  %d. %s (id=%s)" % (i, label, d["id"]), flush=True)
        if a.dry_run:
            continue
        target = os.path.join(a.out, "%02d_%s" % (i, safe_name(d.get("title"), "doc_%s" % d["id"])))
        url = "https://www.yooc.me/group/%s/document/%s/download" % (a.gid, d["id"])
        try:
            with http(url, cookie) as r:
                data = r.read()
            with open(target, "wb") as f:
                f.write(data)
            print("     -> %s  %d KB" % (target, len(data) // 1024), flush=True)
        except Exception as e:  # noqa: BLE001
            print("     !! 失败: %s" % e, flush=True)
        time.sleep(0.6)

    if a.dry_run:
        print("(dry-run，未写盘)")


if __name__ == "__main__":
    main()
