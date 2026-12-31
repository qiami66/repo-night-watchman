#!/usr/bin/env python3
"""Repo Night Watchman - B-version aligned rule layer (no tokens, no network).
Sprite agent + GitHub connector feeds repo items as JSON at deploy time;
classifies CI failures red, stale PRs yellow, new issues blue.
Read-only, SQLite dedup, static HTML morning page."""
import hashlib, html, json, sqlite3, sys

RED_WORDS = ("crash", "security", "data loss", "broken", "regression", "漏洞", "崩溃")

def classify(item):
    labels = {l.lower() for l in item.get("labels", [])}
    title = (item.get("title") or "").lower()
    if item.get("kind") == "ci" and item.get("conclusion") == "failure":
        return "red", "CI failure"
    if "bug" in labels or any(w in title for w in RED_WORDS):
        return "red", "suspected bug/security"
    if item.get("kind") == "pr":
        return "yellow", "stale PR / awaiting review"
    return "blue", "new issue"

def dedup(items, db_path=":memory:"):
    con = sqlite3.connect(db_path)
    con.execute("CREATE TABLE IF NOT EXISTS seen (h TEXT PRIMARY KEY)")
    fresh = []
    for it in items:
        h = hashlib.sha256(json.dumps(it, sort_keys=True).encode()).hexdigest()
        cur = con.execute("INSERT OR IGNORE INTO seen VALUES (?)", (h,))
        if cur.rowcount:
            fresh.append(it)
    con.commit(); con.close()
    return fresh

def render(items, repo="your/repo"):
    buckets = {"red": [], "yellow": [], "blue": []}
    for it in items:
        color, why = classify(it)
        buckets[color].append((it, why))
    sections = "".join(
        f"<section><h2 style='color:{c}'>{c} ({len(buckets[c])})</h2><ul>"
        + "".join(f"<li>[{html.escape(str(it.get('kind','issue')))}] {html.escape(str(it.get('title','')))} — {html.escape(why)}</li>" for it, why in buckets[c])
        + "</ul></section>"
        for c in ("red", "yellow", "blue"))
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Morning page · {html.escape(repo)}</title></head><body><h1>Morning page · {html.escape(repo)}</h1>{sections}</body></html>", buckets

if __name__ == "__main__":
    data = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else [
        {"kind": "ci", "title": "CI run #42", "conclusion": "failure"},
        {"kind": "pr", "title": "Fix typo in README", "checks": "passing"},
        {"kind": "pr", "title": "Bump deps", "checks": "passing"},
        {"kind": "issue", "title": "Feature idea: dark mode", "labels": []},
    ]
    db = sys.argv[2] if len(sys.argv) > 2 else ":memory:"
    fresh = dedup(data, db)
    page, buckets = render(fresh)
    print(f"fresh={len(fresh)}/{len(data)} red={len(buckets['red'])} yellow={len(buckets['yellow'])} blue={len(buckets['blue'])}")
    print(page)
