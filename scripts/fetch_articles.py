# -*- coding: utf-8 -*-
"""把课群「站外课程」的文章正文抓成一份可检索的依据文本。

考试题目常出自这些站外新闻页（新华社 / 学习强国 / 中青报 / 人大网 / 公众号），
而不是学习文库里的 PDF。做法：课程列表页（客户端渲染，必须 navigate + eval 读 DOM）
拿 course id 与标题 → 直连 `/group/<gid>/course/<cid>` 读 302 的 Location（带 Cookie）
→ 在浏览器里逐篇打开取 innerText。

用法:
    python fetch_articles.py --tid <TID> --gid 11008858 --out 课程正文.txt
    python fetch_articles.py --tid <TID> --gid 11008858 --only 1771019 1771010

输出：每篇以 `### <course id>_<标题片段> | <URL>` 开头，正文紧随其后 —— 便于 grep 定位出处。
"""
import argparse
import json
import sys
import time
import urllib.error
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
  document.querySelectorAll("div.detail[data-course-id]").forEach(function(d){
    var t=d.querySelector("p.na");
    out.push({id:d.dataset.courseId, title:t?t.innerText.trim():""});
  });
  return JSON.stringify(out);
})()
"""


def course_ids(tid, gid):
    seen, out = set(), []
    for page in range(1, 6):
        cdp("/navigate?target=" + tid, "https://www.yooc.me/group/%s/courses?page=%d" % (gid, page))
        time.sleep(2.5)
        raw = ev(tid, LIST_JS)
        try:
            rows = json.loads(raw) if raw else []
        except Exception:  # noqa: BLE001
            rows = []
        new = [r for r in rows if r["id"] not in seen]
        for r in new:
            seen.add(r["id"])
            out.append((r["id"], r["title"]))
        if len(rows) < 10 or not new:
            break
    return out


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def resolve(gid, cid, cookie):
    url = "https://www.yooc.me/group/%s/course/%s" % (gid, cid)
    req = urllib.request.Request(url, headers={"Cookie": cookie, "User-Agent": UA})
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        r = opener.open(req, timeout=30)
        return r.headers.get("Location") or url
    except urllib.error.HTTPError as e:
        return e.headers.get("Location") or url
    except Exception:  # noqa: BLE001
        return url


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tid", required=True)
    ap.add_argument("--gid", required=True)
    ap.add_argument("--out", default="课程正文.txt")
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()

    cookie = ev(a.tid, "document.cookie") or ""
    if not cookie:
        raise SystemExit("拿不到 Cookie —— 确认 --tid 指向已登录 yooc.me 的 tab")

    items = course_ids(a.tid, a.gid)
    if a.only:
        keep = set(a.only)
        items = [x for x in items if x[0] in keep]
    print("课程 %d 门" % len(items), flush=True)

    lines = []
    for cid, title in items:
        target = resolve(a.gid, cid, cookie)
        print("==> %s %s" % (cid, target[:90]), flush=True)
        cdp("/navigate?target=" + a.tid, target)
        text = ""
        for _ in range(12):
            time.sleep(1.5)
            t = ev(a.tid, "(document.body?document.body.innerText:'')") or ""
            text = t or text
            if len(t) > 400:
                break
        lines += ["### %s_%s | %s" % (cid, (title or "")[:24], target), text.replace("\r", ""), ""]
        print("    chars=%d" % len(text), flush=True)

    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("WROTE %s" % a.out)


if __name__ == "__main__":
    main()
