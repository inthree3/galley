#!/usr/bin/env python3
"""Word-level authorship provenance tracking for LaTeX projects.

Tracks which agent/person wrote each character of every .tex/.bib file in
<project>/.provenance/<file>.json:
  - user  : edits saved through the localhost editor (preview.py)
  - agent : external changes detected on disk (e.g. direct edits by an AI agent)
  - pre   : content that already existed when tracking started

Diffs run at token granularity (whitespace vs non-whitespace tokens). Unchanged
tokens keep their original author and timestamp; inserted or modified tokens
receive the new author and timestamp.

Usage:
  python3 provenance.py [--dir PATH] sync [FILE...]
  python3 provenance.py [--dir PATH] show FILE [--all]
  python3 provenance.py [--dir PATH] stats
"""
import argparse
import difflib
import json
import os
import re
import sys
import threading
import time

ROOT = os.path.realpath(os.getcwd())
DIR = os.path.join(ROOT, ".provenance")
TRACKED_EXT = (".tex", ".bib")
_lock = threading.RLock()
_TOK = re.compile(r"\s+|[^\s]+")


def set_root(path):
    """Set the project root directory where .provenance/ data is stored."""
    global ROOT, DIR
    ROOT = os.path.realpath(path)
    DIR = os.path.join(ROOT, ".provenance")


def _safe_rel(rel):
    p = os.path.realpath(os.path.join(ROOT, rel))
    if os.path.commonpath([ROOT, p]) != ROOT:
        raise ValueError(f"Path escapes project root: {rel}")
    return os.path.relpath(p, ROOT)


def _meta_path(rel):
    return os.path.join(DIR, rel + ".json")


def _load(rel):
    p = _meta_path(rel)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def _save(rel, text, spans):
    p = _meta_path(rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(
            {"text": text, "spans": spans, "updated": time.strftime("%Y-%m-%dT%H:%M:%S")},
            fh,
            ensure_ascii=False,
        )
    os.replace(tmp, p)


def _expand(text, spans):
    """Expand [[start, end, author, ts], ...] spans to per-character tuples."""
    out = [("pre", "")] * len(text)
    for s, e, a, ts in spans:
        for i in range(s, min(e, len(text))):
            out[i] = (a, ts)
    return out


def _compress(chars):
    spans = []
    i = 0
    while i < len(chars):
        j = i
        while j < len(chars) and chars[j] == chars[i]:
            j += 1
        spans.append([i, j, chars[i][0], chars[i][1]])
        i = j
    return spans


def _apply(old_text, old_spans, new_text, author):
    old_chars = _expand(old_text, old_spans)
    ot = _TOK.findall(old_text)
    nt = _TOK.findall(new_text)

    def offsets(toks):
        pos = 0
        out = []
        for t in toks:
            out.append(pos)
            pos += len(t)
        return out

    oo = offsets(ot)
    no = offsets(nt)
    ts = time.strftime("%Y-%m-%dT%H:%M:%S")
    new_chars = [(author, ts)] * len(new_text)
    sm = difflib.SequenceMatcher(None, ot, nt, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            continue
        for k in range(i2 - i1):
            a0 = oo[i1 + k]
            b0 = no[j1 + k]
            n = len(ot[i1 + k])
            new_chars[b0 : b0 + n] = old_chars[a0 : a0 + n]
    return _compress(new_chars)


def _log(rel, author):
    os.makedirs(DIR, exist_ok=True)
    with open(os.path.join(DIR, "log.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(
            json.dumps(
                {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "file": rel, "author": author}
            )
            + "\n"
        )


def record(rel, new_text, author):
    """Record new_text against previous provenance, labeling diffs as author."""
    rel = _safe_rel(rel)
    with _lock:
        m = _load(rel)
        if m is None:
            _save(rel, new_text, [[0, len(new_text), "pre", ""]] if new_text else [])
            return
        if m["text"] == new_text:
            return
        _save(rel, new_text, _apply(m["text"], m["spans"], new_text, author))
        _log(rel, author)


def sync(rel):
    """If the file on disk differs from recorded state, label the diff as agent."""
    rel = _safe_rel(rel)
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return
    with open(p, encoding="utf-8") as fh:
        record(rel, fh.read(), "agent")


def tracked_files():
    out = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        for f in files:
            if f.endswith(TRACKED_EXT):
                out.append(os.path.relpath(os.path.join(d, f), ROOT))
    return sorted(out)


def _line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def show(rel, authors=("user",)):
    rel = _safe_rel(rel)
    sync(rel)
    m = _load(rel)
    if m is None:
        print(f"File not found: {rel}", file=sys.stderr)
        return
    text = m["text"]
    # Merge adjacent spans from the same author separated only by single-line whitespace.
    merged = []
    for sp in m["spans"]:
        seg = text[sp[0] : sp[1]]
        if merged and not seg.strip() and "\n\n" not in seg:
            merged[-1] = [merged[-1][0], sp[1], merged[-1][2], merged[-1][3]]
            continue
        if merged and merged[-1][2] == sp[2]:
            merged[-1] = [merged[-1][0], sp[1], sp[2], max(merged[-1][3], sp[3])]
            continue
        merged.append(list(sp))
    for s, e, a, ts in merged:
        if a not in authors or not text[s:e].strip():
            continue
        l1 = _line_of(text, s)
        l2 = _line_of(text, e - 1)
        loc = f"L{l1}" if l1 == l2 else f"L{l1}-{l2}"
        snippet = text[s:e].strip().replace("\n", "⏎ ")
        if len(snippet) > 200:
            snippet = snippet[:200] + "…"
        print(f"[{a}] {loc} {ts}  {snippet}")


def stats():
    for rel in tracked_files():
        sync(rel)
        m = _load(rel)
        if m is None:
            continue
        cnt = {}
        for s, e, a, _ in m["spans"]:
            n = len(m["text"][s:e].split())
            cnt[a] = cnt.get(a, 0) + n
        tot = sum(cnt.values()) or 1
        summary = "  ".join(f"{a} {n} words ({100 * n / tot:.0f}%)" for a, n in sorted(cnt.items()))
        print(rel, summary)


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--dir",
        default=argparse.SUPPRESS,
        help="Project directory containing LaTeX files (default: current directory)",
    )

    ap = argparse.ArgumentParser(
        description="Track word-level user vs. agent authorship in LaTeX files.",
        parents=[common],
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_sync = sub.add_parser("sync", parents=[common], help="Record external disk changes as agent")
    p_sync.add_argument("files", nargs="*", help="Files to sync (default: all tracked files)")

    p_show = sub.add_parser("show", parents=[common], help="Show attributed spans for a file")
    p_show.add_argument("file", help="Path relative to project directory")
    p_show.add_argument("--all", action="store_true", help="Show user, agent, and pre spans")

    sub.add_parser("stats", parents=[common], help="Print word-count breakdown per file")

    args = ap.parse_args()
    if hasattr(args, "dir"):
        set_root(args.dir)

    if args.cmd == "sync":
        for rel in args.files or tracked_files():
            sync(rel)
    elif args.cmd == "show":
        show(args.file, ("user", "agent", "pre") if args.all else ("user",))
    else:
        stats()


if __name__ == "__main__":
    main()
