"""Read-only, dependency-free retrieval over this repository's two JSONL indexes."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[1]
INDEXES = {
    "notes": ("AI行业扫描_keywords.jsonl", "AI行业扫描_md"),
    "bookmarks": ("bookmarks_keywords.jsonl", "bookmarks_md"),
}
# Query language belongs here, never concrete record IDs or expected results.
ALIASES = {
    "按结果付费": ("结果买单", "按结果收费", "按效果付费", "按成果付费", "outcome-based pricing"),
    "上下文工程": ("context engineering",),
    "项目说明": ("agents.md", "仓库级上下文"),
    "评测": ("评估", "evaluation", "evals"),
    "提示词缓存": ("prompt caching", "prompt cache"),
    "数据库持久性": ("数据持久化", "数据库持久化"),
    "刷新页面": ("重新加载页面", "reload the page"),
    "企业落地": ("企业交付", "前线部署", "fde"),
}


def variants(query):
    for key, aliases in ALIASES.items():
        if query in (key, *aliases):
            return (query, key, *aliases)
    return (query,)


def canonical(url):
    """Keep meaningful query parameters, strip fragments and common tracking keys."""
    parts = urlsplit(url.strip())
    params = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
              if not k.lower().startswith("utm_") and k.lower() not in ("fbclid", "gclid")]
    return parts.netloc.lower(), parts.path.rstrip("/"), urlencode(params)


def records(args):
    for source, (name, _) in INDEXES.items():
        if args.source not in ("all", source):
            continue
        with (ROOT / source / name).open(encoding="utf-8-sig") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                date = (row.get("date") or row.get("updated_at") or "")[:7]
                if (args.since and date < args.since) or (args.until and (not date or date > args.until)):
                    continue
                yield source, row, date


def paths(source, row):
    base = ROOT / source
    directory = base / INDEXES[source][1]
    raw = row.get("md_path") or []
    for item in [raw] if isinstance(raw, str) else raw:
        path = (ROOT if item.startswith(source + "/") else base) / item
        if (path.suffix.lower() != ".md" or path.parent != directory
                or not path.resolve().is_relative_to(directory)
                or not path.is_relative_to(ROOT)):
            yield None
        else:
            yield path


def inspect_file(path):
    if path is None:
        return {"state": "invalid"}, ""
    info = {"path": path.relative_to(ROOT).as_posix()}
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return dict(info, state="missing"), ""
    except (OSError, UnicodeError):
        return dict(info, state="unreadable"), ""
    # Preserve line numbers for citations, excluding metadata and embedded image data.
    header = re.match(r"\A---\n.*?\n---(?:\n|$)", text, re.S)
    if header:
        text = "\n" * header[0].count("\n") + text[header.end():]
    if "base64," in text:
        text = re.sub(r"data:image/[^);]+;base64,[^)\n]+", "", text, flags=re.I)
    if not text.strip():
        return dict(info, state="empty"), ""
    if re.search(r"(?im)^(?:# 登录 X / X|\*?Content fetch failed|没有权限访问|暂无权限查看文件信息)", text):
        return dict(info, state="blocked"), ""
    if "Abstract page for arXiv paper" in (header[0] if header else ""):
        info["state"] = "abstract"
    elif not re.sub(r"(?m)^#.*$|!\[[^]]*\]\([^)]*\)|\s+", "", text):
        return dict(info, state="empty"), ""
    else:
        info["state"] = "text"
    return info, text


def metadata(row, groups):
    fields = [
        ("title", row["title"] or "", 6),
        ("keywords", " ".join(row.get("keywords") or row.get("llm_keywords") or []), 4),
        ("domain", row.get("domain") or "", 3),
        ("why" if "why" in row else "summary", row.get("why") or row.get("summary") or "", 2),
    ]
    score, reasons, missing = 0, [], []
    for group in groups:
        for field, text, weight in fields:
            term = next((t for t in group if t in text.casefold()), None)
            if term:
                score += weight + (term == group[0]) + 3 * (field == "title" and term == text.casefold())
                reasons.append(f"{field}:{term}")
                break
        else:
            missing.append(group)
    return score, reasons, missing


def examine(hit, groups):
    """Match all remaining concepts within a single document. Return a bounded extract."""
    files = []
    for path in paths(hit["source"], hit):
        info, text = inspect_file(path)
        files.append(info)
        if not groups or not text or "evidence" in hit:
            continue
        folded = text.lower()
        terms = [next((t for t in group if t in folded), None) for group in groups]
        if all(terms):
            pos = folded.index(terms[-1])
            start = max(text.rfind("\n", 0, pos) + 1, pos - 60)
            snippet = text[start:pos + len(terms[-1]) + 90].split("\n")[0]
            hit["evidence"] = {"path": info["path"], "line": text.count("\n", 0, pos) + 1,
                               "snippet": snippet}
            hit["matches"].extend("body:" + term for term in terms)
    hit["files"] = files
    return not groups or "evidence" in hit


def search(args):
    terms = [q.strip().lower() for q in args.query]
    single = terms[0] if len(terms) == 1 else ""
    key = re.fullmatch(r"(bm-|#)?([0-9]+)", single)
    url = canonical(args.query[0]) if single.startswith(("https://", "http://")) else None
    groups = [variants(t) for t in terms]
    hits, pending = [], []
    for source, row, date in records(args):
        urls = re.findall(r"https?://[^\s<>]+", row.get("url") or "")
        if key:
            number = int(key[2])
            if row["id"] != (f"bm-{number:06d}" if key[1] == "bm-" else number):
                continue
        elif url:
            if url not in map(canonical, urls):
                continue
        elif row.get("status", "active") != "active" and not args.include_hold:
            continue

        if key or url:
            score, reasons, missing = 1, ["id" if key else "url"], []
        else:
            score, reasons, missing = metadata(row, groups)
        hit = dict(row, source=source, urls=urls, matches=reasons, related=[])
        hit["_rank"] = (score, source == "notes", row.get("status", "active") == "active",
                        row.get("retrieval_weight") or 0, date)
        if missing:
            pending.append((hit, missing))
        else:
            hits.append(hit)

    if args.fulltext == "always" or (not hits and args.fulltext == "auto"):
        for hit, missing in pending:
            if examine(hit, missing):
                hits.append(hit)

    # Prefer an author's note for each source, retaining the best match's rank.
    # Multi-link notes can cover different papers. Never merge two author comments.
    unique, seen = [], {}
    for hit in sorted(hits, key=lambda h: (h["source"] == "notes", h["_rank"]), reverse=True):
        identity = canonical(hit["urls"][0]) if len(hit["urls"]) == 1 else None
        previous = seen.get(identity)
        if previous and hit["source"] == "bookmarks":
            previous["related"].append(hit["id"])
            previous["_rank"] = max(previous["_rank"], hit["_rank"])
            continue
        if identity:
            seen.setdefault(identity, hit)
        unique.append(hit)

    results = []
    for hit in sorted(unique, key=lambda h: h["_rank"], reverse=True)[:args.limit]:
        if "files" not in hit:
            # Probe the last (detail) term even when the index already satisfied the query.
            probe = args.fulltext == "always" and not (key or url)
            examine(hit, groups[-1:] if probe else [])
        keep = ["source", "id", "date", "updated_at", "title", "urls", "status", "quality_tier",
                "matches", "related", "files", "evidence"]
        if args.detail:
            keep.extend(["why", "summary", "review_note"])
        results.append({k: hit[k] for k in keep if k in hit})
    return results


def month(value):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value):
        raise argparse.ArgumentTypeError("expected YYYY-MM")
    return value


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="+", help="ID, URL or terms (AND). Quote phrases.")
    parser.add_argument("--source", choices=("all", *INDEXES), default="all")
    parser.add_argument("--fulltext", choices=("auto", "always", "never"), default="auto",
                        help="Search indexed bodies for missing terms. Default: on no index hits.")
    parser.add_argument("--since", type=month, help="inclusive YYYY-MM")
    parser.add_argument("--until", type=month, help="inclusive YYYY-MM")
    parser.add_argument("--include-hold", action="store_true")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--detail", action="store_true", help="include full why or summary")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not all(q.strip() for q in args.query) or args.limit < 1:
        parser.error("provide non-empty terms and a positive limit")
    if args.since and args.until and args.since > args.until:
        parser.error("--since is later than --until")
    results = search(args)
    if args.json:
        print(json.dumps(results, ensure_ascii=False))
        return
    if not results:
        print("无命中。核对库、日期、别名和原文可用性。")
    for hit in results:
        print(hit["source"], hit["id"], hit.get("date") or hit.get("updated_at") or "-",
              hit["title"], hit.get("status", ""), hit.get("quality_tier", ""))
        print("  命中", ", ".join(hit["matches"]), "同源", hit["related"] or "-")
        for url in hit["urls"]:
            print(" ", url)
        for file in hit["files"]:
            print(" ", file["state"], file.get("path", ""))
        if not hit["files"]:
            print("  仅有索引")
        if "evidence" in hit:
            print("  {path}:{line}  {snippet}".format(**hit["evidence"]))
        for field in ("why", "summary", "review_note"):
            if hit.get(field):
                print(f"  {field}: {hit[field]}")


if __name__ == "__main__":
    main()
