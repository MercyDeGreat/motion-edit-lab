#!/usr/bin/env python3
"""Zero-repetition audio stem picker for the Motion Edit Lab audio pack.

Reads audio/manifest.json and audio/usage_log.json (paths resolved relative to
the repository root by default) and selects stems by category, mood, or free
text. With --log-project the selection is recorded so stems are not reused by
later projects.

Usage:
    python3 scripts/audio_picker.py --verify
    python3 scripts/audio_picker.py --list-categories
    python3 scripts/audio_picker.py --category 05 --mood editorial --count 2 --exclude-used
    python3 scripts/audio_picker.py --query "paper" --count 3 --exclude-used --log-project my_launch_film

Exit codes: 0 success, 1 verification failed or not enough stems, 2 usage error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MANIFEST = os.path.join(REPO_ROOT, "audio", "manifest.json")
DEFAULT_USAGE = os.path.join(REPO_ROOT, "audio", "usage_log.json")


def load_json(path, default=None):
    if not os.path.exists(path):
        if default is not None:
            return default
        raise SystemExit(f"File not found: {path}")
    with open(path) as fh:
        return json.load(fh)


def stem_key(path_or_name):
    return os.path.splitext(os.path.basename(path_or_name))[0].lower()


def used_index(usage):
    """Map stem key -> list of projects that used it."""
    idx = {}
    for entry in usage.get("entries", []):
        for p in entry.get("files_used", []):
            idx.setdefault(stem_key(p), []).append(entry.get("project", "?"))
    return idx


def resolve(path):
    return path if os.path.isabs(path) else os.path.join(REPO_ROOT, path)


def verify(manifest, usage):
    problems = []
    files = manifest.get("files", [])
    for f in files:
        p = resolve(f["path"])
        if not os.path.isfile(p):
            problems.append(f"missing stem: {f['path']}")
        if f["path"].startswith("/") or "/workspace/" in f["path"]:
            problems.append(f"non repo-relative path: {f['path']}")
    ids = [f["id"] for f in files]
    if len(ids) != len(set(ids)):
        problems.append("duplicate stem ids in manifest")
    idx = used_index(usage)
    overlaps = {k: v for k, v in idx.items() if len(v) > 1}
    for k, v in sorted(overlaps.items()):
        problems.append(f"stem reused across projects: {k} in {', '.join(v)}")
    cats = sorted({f["category"] for f in files})
    return {
        "manifest_stems": len(files),
        "categories": len(cats),
        "projects_logged": len(usage.get("entries", [])),
        "stems_logged": len(idx),
        "overlaps": len(overlaps),
        "problems": problems,
        "ok": not problems,
    }


def matches(f, category, mood, query, kind):
    if category:
        c = category.lower()
        if not (f["category"].lower().startswith(c) or c in f["category"].lower()):
            return False
    if kind and f.get("type") != kind:
        return False
    hay = " ".join([
        f.get("filename", ""), f.get("category", ""), f.get("sonic_character", ""),
        " ".join(f.get("best_for", [])), f.get("type", ""),
    ]).lower()
    if mood and mood.lower().replace(" ", "_") not in hay.replace(" ", "_") and mood.lower() not in hay:
        return False
    if query:
        terms = [t for t in query.lower().split() if t]
        if not all(t in hay for t in terms):
            return False
    return True


def score(f, mood, query):
    s = 0
    best = " ".join(f.get("best_for", [])).lower()
    if mood and mood.lower().replace(" ", "_") in best:
        s += 2
    if query and query.lower() in f.get("filename", "").lower():
        s += 1
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description="Zero-repetition audio stem picker.")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST, help="path to audio/manifest.json")
    ap.add_argument("--usage-log", default=DEFAULT_USAGE, help="path to audio/usage_log.json")
    ap.add_argument("--category", help="category prefix or substring, e.g. 05 or whooshes")
    ap.add_argument("--mood", help="mood or visual world tag, e.g. 2d_sumi_ink, editorial, zen")
    ap.add_argument("--query", help="free-text search across filename, character, and tags")
    ap.add_argument("--type", choices=["sfx", "music_bed", "ambience"], help="restrict to one stem type")
    ap.add_argument("--count", type=int, default=1, help="number of stems to return (default 1)")
    ap.add_argument("--exclude-used", action="store_true", help="skip stems already logged in usage_log.json")
    ap.add_argument("--avoid-never-use", action="store_true", help="drop stems whose never_use_for matches --mood")
    ap.add_argument("--log-project", help="record the selected stems under this project name in usage_log.json")
    ap.add_argument("--verify", action="store_true", help="check stems exist and usage log has zero overlap")
    ap.add_argument("--list-categories", action="store_true")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = ap.parse_args(argv)

    manifest = load_json(args.manifest)
    usage = load_json(args.usage_log, default={"entries": []})

    if args.verify:
        res = verify(manifest, usage)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"Manifest stems: {res['manifest_stems']} across {res['categories']} categories")
            print(f"Usage log: {res['projects_logged']} projects, {res['stems_logged']} distinct stems, {res['overlaps']} overlaps")
            for p in res["problems"]:
                print("  PROBLEM: " + p)
            print("VERIFY: " + ("OK" if res["ok"] else "FAILED"))
        return 0 if res["ok"] else 1

    files = manifest.get("files", [])
    if args.list_categories:
        cats = {}
        for f in files:
            cats[f["category"]] = cats.get(f["category"], 0) + 1
        for c, n in sorted(cats.items()):
            print(f"{c}: {n}")
        return 0

    idx = used_index(usage)
    cands = [f for f in files if matches(f, args.category, args.mood, args.query, args.type)]
    if args.avoid_never_use and args.mood:
        m = args.mood.lower().replace(" ", "_")
        cands = [f for f in cands if m not in [x.lower() for x in f.get("never_use_for", [])]]
    skipped_used = 0
    if args.exclude_used:
        before = len(cands)
        cands = [f for f in cands if stem_key(f["filename"]) not in idx]
        skipped_used = before - len(cands)
    cands.sort(key=lambda f: (-score(f, args.mood, args.query), f["id"]))

    if args.log_project and any(e.get("project") == args.log_project for e in usage.get("entries", [])):
        print(f"Project already logged: {args.log_project}. Use a new project name.", file=sys.stderr)
        return 2

    if len(cands) < args.count:
        print(f"Only {len(cands)} matching unused stem(s), requested {args.count}. "
              f"Relax filters or expand the pack (see audio/README.md).", file=sys.stderr)
        if not cands:
            return 1
    picked = cands[: args.count]

    if args.log_project and picked:
        usage.setdefault("entries", []).append({
            "project": args.log_project,
            "logged_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "files_used": [f["path"] for f in picked],
        })
        idx2 = used_index(usage)
        usage["zero_overlap_verified"] = all(len(v) == 1 for v in idx2.values())
        usage["updated_at_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(args.usage_log, "w") as fh:
            json.dump(usage, fh, indent=2)
            fh.write("\n")

    if args.json:
        print(json.dumps({"selected": picked, "skipped_already_used": skipped_used,
                          "logged_project": args.log_project if picked else None}, indent=2))
    else:
        if skipped_used:
            print(f"Skipped {skipped_used} stem(s) already used by earlier projects.")
        for f in picked:
            print(f"{f['id']}\t{f['path']}\t{f['type']}\t{f['duration_sec']}s\t{f['sonic_character']}")
        if args.log_project and picked:
            print(f"Logged {len(picked)} stem(s) under project '{args.log_project}'.")
    return 0 if len(picked) >= args.count else 1


if __name__ == "__main__":
    sys.exit(main())
