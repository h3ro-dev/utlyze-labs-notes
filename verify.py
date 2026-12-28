#!/usr/bin/env python3
"""Single-command evidence verifier for h3ro-dev/utlyze-labs-notes.

Zero external dependencies (Python 3.9+ standard library).

Examples:
  python3 -B verify.py                       # verify all notes, playbooks, press kits, hashes, claims, and leak hygiene
  python3 -B verify.py agent-queue           # verify one article in <0.2s
  python3 -B verify.py --online              # also check live utlyze.com pages, RSS feed, GitHub Releases, and Workgrade APIs
  python3 -B verify.py --json                # print a machine-readable receipt (utlyze-labs-verify/1)
  python3 -B verify.py --list                # list all registered slugs and canonical URLs
  python3 -B verify.py --scaffold my-study   # generate an evidence.json entry and starter check.py for the next article
"""
from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

SCHEMA_MANIFEST = "utlyze-labs-evidence/1"
SCHEMA_RECEIPT = "utlyze-labs-verify/1"
BROWSER_UA = "Mozilla/5.0 (compatible; UtlyzeLabsVerify/1.0; +https://github.com/h3ro-dev/utlyze-labs-notes)"

TEXT_EXTENSIONS = {
    ".md", ".csv", ".json", ".html", ".py", ".mjs", ".txt", ".yml", ".yaml", ".xml", ".ipynb",
}
SKIP_DIRS = {".git", "__pycache__", "node_modules", "tests"}

HYGIENE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("macos_user_path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("linux_home_path", re.compile(r"/home/[A-Za-z0-9._-]+/")),
    ("internal_host", re.compile(r"\b[Ss]tudio ?[0-8]\b")),
    ("private_key", re.compile(r"BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY")),
    ("api_token", re.compile(r"\b(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|xoxb-[A-Za-z0-9-]+)\b")),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_sha256sums(path: Path) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$", line)
        if not m:
            raise ValueError(f"{path}:{lineno}: unparseable SHA256SUMS line: {raw!r}")
        entries.append((m.group(1).lower(), m.group(2)))
    return entries


def http_check(url: str, *, use_browser_ua: bool, timeout: float = 20.0) -> tuple[int, str | None]:
    headers = {"User-Agent": BROWSER_UA} if use_browser_ua else {}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return int(resp.status), None
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (403, 405):
                continue
            return int(exc.code), f"HTTP {exc.code}: {exc.reason}"
        except Exception as exc:
            return 0, str(exc)
    return 0, "request failed"


def fetch_text(url: str, *, use_browser_ua: bool = True, timeout: float = 20.0) -> str:
    headers = {"User-Agent": BROWSER_UA} if use_browser_ua else {}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def scan_hygiene(root: Path, targets: list[Path] | None = None) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    files: list[Path] = []
    if targets is None:
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            rel_parts = p.relative_to(root).parts
            if any(part in SKIP_DIRS for part in rel_parts):
                continue
            if p.name == "verify.py" and len(rel_parts) == 1:
                continue
            if p.suffix.lower() in TEXT_EXTENSIONS or p.name.startswith("SHA256SUMS"):
                files.append(p)
    else:
        seen: set[Path] = set()
        for t in targets:
            if t.is_file() and t not in seen:
                seen.add(t)
                files.append(t)
            elif t.is_dir():
                for p in sorted(t.rglob("*")):
                    if not p.is_file() or p in seen:
                        continue
                    rel_parts = p.relative_to(root).parts
                    if any(part in SKIP_DIRS for part in rel_parts):
                        continue
                    if p.suffix.lower() in TEXT_EXTENSIONS or p.name.startswith("SHA256SUMS"):
                        seen.add(p)
                        files.append(p)

    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        rel = p.relative_to(root).as_posix()
        for rule, rx in HYGIENE_PATTERNS:
            m = rx.search(text)
            if m:
                findings.append({"path": rel, "rule": rule, "match": m.group(0)})
    return findings


def run_check_command(
    root: Path,
    check: dict[str, Any],
    *,
    require_node: bool,
    cache: dict[tuple[str, str, tuple[str, ...]], dict[str, Any]],
) -> dict[str, Any]:
    cwd_rel = check.get("cwd", ".")
    runtime = check["runtime"]
    args = list(check["args"])
    key = (cwd_rel, runtime, tuple(args))
    if key in cache:
        return dict(cache[key], cached=True, id=check["id"])

    if runtime == "python":
        argv = [sys.executable, "-B", *args]
    elif runtime == "node":
        node_bin = shutil.which("node")
        if not node_bin:
            res = {
                "id": check["id"],
                "cwd": cwd_rel,
                "runtime": runtime,
                "args": args,
                "status": "fail" if require_node else "skipped",
                "exit_code": None,
                "duration_s": 0.0,
                "stdout": "",
                "stderr": "node runtime not found on PATH",
                "cached": False,
            }
            cache[key] = res
            return res
        argv = [node_bin, *args]
    else:
        raise ValueError(f"unsupported runtime: {runtime!r}")

    cwd = root / cwd_rel
    if not cwd.is_dir():
        res = {
            "id": check["id"],
            "cwd": cwd_rel,
            "runtime": runtime,
            "args": args,
            "status": "fail",
            "exit_code": None,
            "duration_s": 0.0,
            "stdout": "",
            "stderr": f"working directory missing: {cwd_rel}",
            "cached": False,
        }
        cache[key] = res
        return res

    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            argv,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=int(check.get("timeout_s", 60)),
        )
        duration = round(time.monotonic() - t0, 4)
        res = {
            "id": check["id"],
            "cwd": cwd_rel,
            "runtime": runtime,
            "args": args,
            "status": "pass" if proc.returncode == 0 else "fail",
            "exit_code": proc.returncode,
            "duration_s": duration,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "cached": False,
        }
    except subprocess.TimeoutExpired as exc:
        duration = round(time.monotonic() - t0, 4)
        res = {
            "id": check["id"],
            "cwd": cwd_rel,
            "runtime": runtime,
            "args": args,
            "status": "fail",
            "exit_code": None,
            "duration_s": duration,
            "stdout": exc.stdout or "",
            "stderr": f"timeout after {check.get('timeout_s', 60)}s",
            "cached": False,
        }
    cache[key] = res
    return res


def verify_repo(
    root: Path,
    *,
    slugs: list[str] | None = None,
    online: bool = False,
    require_node: bool = False,
    strict_feed: bool = False,
) -> dict[str, Any]:
    t_start = time.monotonic()
    manifest_path = root / "evidence.json"
    if not manifest_path.is_file():
        raise SystemExit(f"evidence.json not found in {root}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != SCHEMA_MANIFEST:
        raise SystemExit(f"unexpected evidence.json schema: {manifest.get('schema')!r}")

    all_entries: list[dict[str, Any]] = manifest["entries"]
    by_slug = {e["slug"]: e for e in all_entries}
    if slugs:
        missing_slugs = [s for s in slugs if s not in by_slug]
        if missing_slugs:
            raise SystemExit(f"unknown slug(s): {', '.join(missing_slugs)} (run with --list to see valid slugs)")
        selected = [by_slug[s] for s in slugs]
    else:
        selected = all_entries

    errors: list[str] = []
    warnings: list[str] = []

    # 1. Coverage completeness (full runs only)
    coverage_errors: list[str] = []
    if not slugs:
        registered_notes = {e["note"] for e in all_entries if e.get("note")}
        disk_notes = {p.relative_to(root).as_posix() for p in sorted((root / "notes").glob("*.md"))} if (root / "notes").is_dir() else set()
        for orphan in sorted(disk_notes - registered_notes):
            msg = f"unregistered note on disk (missing from evidence.json): {orphan}"
            coverage_errors.append(msg)
            errors.append(msg)

        registered_manifests = {
            m for e in all_entries for m in (e.get("checksum_manifests") or [])
        }
        disk_manifests = {
            p.relative_to(root).as_posix()
            for p in sorted(root.rglob("SHA256SUMS"))
            if not any(part in SKIP_DIRS for part in p.relative_to(root).parts)
        }
        for orphan in sorted(disk_manifests - registered_manifests):
            msg = f"unregistered SHA256SUMS manifest on disk: {orphan}"
            coverage_errors.append(msg)
            errors.append(msg)

    # 2. Live RSS feed fetch & reverse-coverage check when --online
    feed_links: set[str] | None = None
    unmirrored_feed_items: list[dict[str, str]] = []
    feed_error: str | None = None
    if online and manifest.get("feed_url"):
        try:
            xml_text = fetch_text(manifest["feed_url"], use_browser_ua=True)
            feed_root = ET.fromstring(xml_text)
            feed_links = set()
            feed_items: list[dict[str, str]] = []
            for item in feed_root.findall(".//item"):
                link_el = item.find("link")
                if link_el is None or not (link_el.text or "").strip():
                    continue
                url = link_el.text.strip().rstrip("/")
                feed_links.add(url)
                title = (item.findtext("title") or "").strip()
                pub_raw = (item.findtext("pubDate") or "").strip()
                pub_iso = ""
                if pub_raw:
                    try:
                        parsed = email.utils.parsedate_to_datetime(pub_raw)
                        if parsed.tzinfo is None:
                            parsed = parsed.replace(tzinfo=dt.timezone.utc)
                        pub_iso = parsed.astimezone(dt.timezone.utc).date().isoformat()
                    except Exception:
                        pub_iso = ""
                feed_items.append({"url": url, "title": title, "pub_date": pub_iso})

            since_str = (manifest.get("feed_coverage_since") or "").strip()
            if not slugs and since_str:
                registered_urls = {
                    (e.get("canonical_url") or "").strip().rstrip("/")
                    for e in all_entries
                    if e.get("canonical_url")
                }
                exempt_urls = {
                    u.strip().rstrip("/")
                    for u in (manifest.get("feed_exempt_urls") or [])
                    if isinstance(u, str) and u.strip()
                }
                for fi in feed_items:
                    if fi["pub_date"] and fi["pub_date"] < since_str:
                        continue
                    if fi["url"] not in registered_urls and fi["url"] not in exempt_urls:
                        unmirrored_feed_items.append(fi)
                        msg = (
                            f"[feed-coverage] live RSS item missing from evidence.json "
                            f"(>= {since_str}): {fi['url']} ({fi['pub_date'] or 'undated'})"
                        )
                        if strict_feed:
                            errors.append(msg)
                        else:
                            warnings.append(msg)
        except Exception as exc:
            feed_error = f"RSS feed fetch failed ({manifest['feed_url']}): {exc}"
            errors.append(feed_error)

    manifest_cache: dict[str, dict[str, Any]] = {}
    file_hash_cache: dict[str, dict[str, Any]] = {}
    check_cache: dict[tuple[str, str, tuple[str, ...]], dict[str, Any]] = {}

    entry_results: list[dict[str, Any]] = []
    total_claims = 0
    passed_claims = 0
    skipped_claims = 0

    for entry in selected:
        slug = entry["slug"]
        e_errors: list[str] = []
        e_warnings: list[str] = []

        # 2a. Verify SHA256SUMS manifests
        manifest_files_ok = 0
        for m_rel in entry.get("checksum_manifests") or []:
            if m_rel not in manifest_cache:
                m_path = root / m_rel
                if not m_path.is_file():
                    manifest_cache[m_rel] = {"ok": False, "count": 0, "errors": [f"missing manifest: {m_rel}"]}
                else:
                    m_errs: list[str] = []
                    pairs = parse_sha256sums(m_path)
                    for expected, rel_item in pairs:
                        target = m_path.parent / rel_item
                        if not target.is_file():
                            m_errs.append(f"{m_rel}: missing file {rel_item}")
                        else:
                            actual = sha256_file(target)
                            if actual != expected:
                                m_errs.append(
                                    f"{m_rel}: SHA-256 mismatch for {rel_item} "
                                    f"(expected {expected[:12]}..., got {actual[:12]}...)"
                                )
                    manifest_cache[m_rel] = {"ok": not m_errs, "count": len(pairs), "errors": m_errs}
            res = manifest_cache[m_rel]
            manifest_files_ok += res["count"]
            if not res["ok"]:
                e_errors.extend(res["errors"])

        # 2b. Verify explicit file hashes
        explicit_files_ok = 0
        for f_rel, expected in (entry.get("files") or {}).items():
            if f_rel not in file_hash_cache:
                target = root / f_rel
                if not target.is_file():
                    file_hash_cache[f_rel] = {"ok": False, "error": f"missing file: {f_rel}"}
                else:
                    actual = sha256_file(target)
                    if actual != expected.lower():
                        file_hash_cache[f_rel] = {
                            "ok": False,
                            "error": f"SHA-256 mismatch for {f_rel} (expected {expected[:12]}..., got {actual[:12]}...)",
                        }
                    else:
                        file_hash_cache[f_rel] = {"ok": True, "error": None}
            f_res = file_hash_cache[f_rel]
            explicit_files_ok += 1
            if not f_res["ok"]:
                e_errors.append(f_res["error"])

        # 2c. Run offline checks
        checks_out: dict[str, dict[str, Any]] = {}
        check_summaries: list[dict[str, Any]] = []
        for chk in entry.get("checks") or []:
            c_res = run_check_command(root, chk, require_node=require_node, cache=check_cache)
            checks_out[chk["id"]] = c_res
            check_summaries.append({
                "id": chk["id"],
                "runtime": c_res["runtime"],
                "cwd": c_res["cwd"],
                "args": c_res["args"],
                "status": c_res["status"],
                "duration_s": c_res["duration_s"],
                "cached": c_res["cached"],
            })
            if c_res["status"] == "fail":
                tail = (c_res["stderr"] or c_res["stdout"]).strip().splitlines()
                detail = tail[-1] if tail else "non-zero exit"
                e_errors.append(f"check {chk['id']} failed: {detail}")
            elif c_res["status"] == "skipped":
                e_warnings.append(f"check {chk['id']} skipped: {c_res['stderr']}")

        # 2d. Verify note existence and machine-checked claims
        note_text: str | None = None
        if entry.get("note"):
            note_path = root / entry["note"]
            if not note_path.is_file():
                e_errors.append(f"missing note file: {entry['note']}")
            else:
                note_text = note_path.read_text(encoding="utf-8")

        claim_results: list[dict[str, Any]] = []
        combined_stdout = "\n".join(c["stdout"] for c in checks_out.values() if c["status"] == "pass")
        for claim in entry.get("claims") or []:
            total_claims += 1
            cid = claim["id"]
            c_errs: list[str] = []
            c_skipped = False

            if claim.get("note_contains"):
                if note_text is None:
                    c_errs.append("no note file to check note_contains")
                else:
                    for needle in claim["note_contains"]:
                        if needle not in note_text:
                            c_errs.append(f"note {entry['note']} missing {needle!r}")

            if claim.get("output_contains"):
                target_id = claim.get("check_id")
                if target_id:
                    target_chk = checks_out.get(target_id)
                    if not target_chk:
                        c_errs.append(f"unknown check_id {target_id!r}")
                    elif target_chk["status"] == "skipped":
                        c_skipped = True
                    elif target_chk["status"] != "pass":
                        c_errs.append(f"referenced check {target_id!r} failed")
                    else:
                        haystack = target_chk["stdout"]
                        for needle in claim["output_contains"]:
                            if needle not in haystack:
                                c_errs.append(f"check {target_id} output missing {needle!r}")
                else:
                    for needle in claim["output_contains"]:
                        if needle not in combined_stdout:
                            c_errs.append(f"verifier output missing {needle!r}")

            for fc in claim.get("file_contains") or []:
                fpath = root / fc["path"]
                if not fpath.is_file():
                    c_errs.append(f"missing file for file_contains: {fc['path']}")
                else:
                    ftext = fpath.read_text(encoding="utf-8", errors="replace")
                    for needle in fc["contains"]:
                        if needle not in ftext:
                            c_errs.append(f"file {fc['path']} missing {needle!r}")

            if c_errs:
                status = "fail"
                for ce in c_errs:
                    e_errors.append(f"claim {cid}: {ce}")
            elif c_skipped:
                status = "skipped"
                skipped_claims += 1
            else:
                status = "pass"
                passed_claims += 1

            claim_results.append({
                "id": cid,
                "summary": claim.get("summary", ""),
                "status": status,
                "errors": c_errs,
            })

        # 2e. Online live verification
        online_results: list[dict[str, Any]] = []
        if online:
            canon = entry.get("canonical_url")
            if canon:
                code, err = http_check(canon, use_browser_ua=True)
                ok = code == 200
                online_results.append({"kind": "canonical_url", "url": canon, "http_status": code, "ok": ok, "error": err})
                if not ok:
                    e_errors.append(f"canonical_url {canon} returned {code} ({err})")
                if entry.get("in_feed") and feed_links is not None:
                    in_live_feed = canon.rstrip("/") in feed_links
                    online_results.append({"kind": "rss_feed", "url": canon, "ok": in_live_feed})
                    if not in_live_feed:
                        e_errors.append(f"canonical_url missing from live RSS feed: {canon}")

            rel_url = entry.get("release_url")
            if rel_url:
                code, err = http_check(rel_url, use_browser_ua=False)
                ok = code == 200
                online_results.append({"kind": "github_release", "url": rel_url, "http_status": code, "ok": ok, "error": err})
                if not ok:
                    e_errors.append(f"anonymous urllib GitHub release check failed ({rel_url}): {code} ({err})")

            for ochk in entry.get("online_checks") or []:
                oc_res = run_check_command(root, ochk, require_node=require_node, cache=check_cache)
                online_results.append({
                    "kind": "online_script",
                    "id": ochk["id"],
                    "status": oc_res["status"],
                    "duration_s": oc_res["duration_s"],
                })
                if oc_res["status"] == "fail":
                    tail = (oc_res["stderr"] or oc_res["stdout"]).strip().splitlines()
                    detail = tail[-1] if tail else "non-zero exit"
                    e_errors.append(f"online check {ochk['id']} failed: {detail}")

        entry_ok = not e_errors
        errors.extend(f"[{slug}] {m}" for m in e_errors)
        warnings.extend(f"[{slug}] {m}" for m in e_warnings)
        entry_results.append({
            "slug": slug,
            "kind": entry.get("kind", "note"),
            "date": entry.get("date"),
            "title": entry.get("title"),
            "canonical_url": entry.get("canonical_url"),
            "release_tag": entry.get("release_tag"),
            "limits": entry.get("limits"),
            "ok": entry_ok,
            "checksum_files_checked": manifest_files_ok + explicit_files_ok,
            "checks": check_summaries,
            "claims": claim_results,
            "online": online_results,
            "errors": e_errors,
            "warnings": e_warnings,
        })

    # 3. Privacy & path hygiene scan
    if slugs:
        targets: list[Path] = []
        for entry in selected:
            if entry.get("note"):
                targets.append(root / entry["note"])
            if entry.get("data_dir"):
                targets.append(root / entry["data_dir"])
            for f_rel in (entry.get("files") or {}):
                targets.append(root / f_rel)
        hygiene_findings = scan_hygiene(root, targets)
    else:
        hygiene_findings = scan_hygiene(root, None)

    for hf in hygiene_findings:
        errors.append(f"[hygiene] {hf['path']}: matched {hf['rule']} ({hf['match']!r})")

    unique_manifest_files = sum(v["count"] for v in manifest_cache.values())
    unique_explicit_files = len(file_hash_cache)
    unique_checks_run = len(check_cache)

    receipt = {
        "schema": SCHEMA_RECEIPT,
        "ok": len(errors) == 0,
        "verified_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "duration_s": round(time.monotonic() - t_start, 3),
        "mode": "online" if online else "offline",
        "scope": slugs or "all",
        "summary": {
            "entries_checked": len(entry_results),
            "entries_passed": sum(1 for e in entry_results if e["ok"]),
            "checksum_manifests_checked": len(manifest_cache),
            "unique_files_hashed": unique_manifest_files + unique_explicit_files,
            "unique_scripts_executed": unique_checks_run,
            "claims_total": total_claims,
            "claims_passed": passed_claims,
            "claims_skipped": skipped_claims,
            "hygiene_findings": len(hygiene_findings),
            "unmirrored_feed_items": len(unmirrored_feed_items),
            "error_count": len(errors),
            "warning_count": len(warnings),
        },
        "coverage_errors": coverage_errors,
        "unmirrored_feed_items": unmirrored_feed_items,
        "hygiene_findings": hygiene_findings,
        "errors": errors,
        "warnings": warnings,
        "entries": entry_results,
    }
    return receipt


def scaffold_packet(
    root: Path,
    slug: str,
    *,
    title: str,
    date_str: str,
    data_dir: str,
    write: bool,
) -> dict[str, Any]:
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        raise SystemExit("slug must contain only lowercase letters, digits, and hyphens")
    entry = {
        "slug": slug,
        "kind": "note",
        "date": date_str,
        "title": title,
        "note": f"notes/{slug}.md",
        "data_dir": data_dir,
        "canonical_url": f"https://www.utlyze.com/notes/{slug}",
        "in_feed": True,
        "release_tag": f"{date_str.replace('-', '.')}-{slug}",
        "release_url": f"https://github.com/h3ro-dev/utlyze-labs-notes/releases/tag/{date_str.replace('-', '.')}-{slug}",
        "checksum_manifests": [f"{data_dir}/SHA256SUMS"],
        "files": {},
        "checks": [
            {
                "id": f"{slug}-check",
                "cwd": data_dir,
                "runtime": "python",
                "args": ["check.py"],
            }
        ],
        "claims": [
            {
                "id": f"{slug}.headline",
                "summary": "Replace with exact metric, denominator, baseline, and unit",
                "check_id": f"{slug}-check",
                "note_contains": ["REPLACE_HEADLINE_NUMBER"],
                "output_contains": ["REPLACE_HEADLINE_NUMBER"],
            }
        ],
        "limits": "State experiment date, denominator, baseline, missing runs, and scope boundaries here.",
    }
    if write:
        target_dir = root / data_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        check_path = target_dir / "check.py"
        if not check_path.exists():
            check_path.write_text(
                '#!/usr/bin/env python3\n'
                f'"""Offline verification script for {title} ({date_str}). Python 3.9+, stdlib only."""\n'
                'from pathlib import Path\n\n'
                'HERE = Path(__file__).resolve().parent\n\n\n'
                'def main() -> None:\n'
                '    if not __debug__:\n'
                '        raise SystemExit("Run without -O so assertions execute.")\n'
                '    # TODO: load CSV/JSON rows from HERE and assert every published figure.\n'
                '    raise NotImplementedError("Fill in exact assertions before publishing.")\n\n\n'
                'if __name__ == "__main__":\n'
                '    main()\n',
                encoding="utf-8",
            )
        readme_path = target_dir / "README.md"
        if not readme_path.exists():
            readme_path.write_text(
                f"# {title}\n\n"
                f"- **Experiment date:** {date_str}\n"
                "- **Denominator & baseline:** TODO\n"
                "- **Scope & limits:** TODO\n\n"
                "## Verify\n\n"
                "```sh\n"
                f"python3 verify.py {slug}\n"
                "```\n",
                encoding="utf-8",
            )
    return entry


def print_human(receipt: dict[str, Any]) -> None:
    s = receipt["summary"]
    status = "PASS" if receipt["ok"] else "FAIL"
    print(
        f"Utlyze Labs Evidence Verification [{status}] ({receipt['mode']}, {receipt['duration_s']:.2f}s)\n"
        f"  Entries: {s['entries_passed']}/{s['entries_checked']} | "
        f"Files hashed: {s['unique_files_hashed']} ({s['checksum_manifests_checked']} manifests) | "
        f"Scripts: {s['unique_scripts_executed']} | "
        f"Claims: {s['claims_passed']}/{s['claims_total']} | "
        f"Leaks: {s['hygiene_findings']}"
    )
    print()
    for e in receipt["entries"]:
        mark = "OK  " if e["ok"] else "FAIL"
        c_pass = sum(1 for c in e["claims"] if c["status"] == "pass")
        c_tot = len(e["claims"])
        print(
            f"  [{mark}] {e['slug']:44s} "
            f"files={e['checksum_files_checked']:3d}  checks={len(e['checks']):1d}  claims={c_pass}/{c_tot}"
        )
        if receipt["scope"] != "all" and e.get("limits"):
            print(f"         limits: {e['limits']}")
        for err in e["errors"]:
            print(f"         ERROR: {err}")
        for warn in e["warnings"]:
            print(f"         WARN:  {warn}")

    if receipt["coverage_errors"]:
        print("\nCoverage errors:")
        for ce in receipt["coverage_errors"]:
            print(f"  - {ce}")
    if receipt.get("unmirrored_feed_items"):
        print("\nUnmirrored live RSS feed items:")
        for fi in receipt["unmirrored_feed_items"]:
            print(f"  - {fi['pub_date'] or 'undated'}  {fi['url']}  ({fi['title']})")
    if receipt["hygiene_findings"]:
        print("\nHygiene findings:")
        for hf in receipt["hygiene_findings"]:
            print(f"  - {hf['path']} ({hf['rule']}): {hf['match']!r}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*", help="Optional article or playbook slug(s) to verify.")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent, help="Repository root.")
    ap.add_argument("--online", action="store_true", help="Also verify live URLs, RSS feed, GitHub Releases, and upstream APIs.")
    ap.add_argument("--strict-feed", action="store_true", help="With --online, fail if any live RSS item on/after feed_coverage_since lacks an evidence.json mirror.")
    ap.add_argument("--require-node", action="store_true", help="Fail if Node.js is unavailable for .mjs checks.")
    ap.add_argument("--json", action="store_true", help="Output machine-readable JSON receipt.")
    ap.add_argument("--list", action="store_true", help="List all registered slugs and exit.")
    ap.add_argument("--scaffold", metavar="SLUG", help="Emit an evidence.json template entry for a new article.")
    ap.add_argument("--title", default="Untitled Utlyze Labs Note", help="Title for --scaffold.")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="YYYY-MM-DD date for --scaffold.")
    ap.add_argument("--data-dir", help="Data directory for --scaffold (default: data/<date>-<slug>).")
    ap.add_argument("--write", action="store_true", help="With --scaffold, create starter check.py and README.md.")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    if args.scaffold:
        data_dir = args.data_dir or f"data/{args.date}-{args.scaffold}"
        entry = scaffold_packet(
            root,
            args.scaffold,
            title=args.title,
            date_str=args.date,
            data_dir=data_dir,
            write=args.write,
        )
        print(json.dumps(entry, indent=2))
        return 0

    if args.list:
        manifest = json.loads((root / "evidence.json").read_text(encoding="utf-8"))
        for e in manifest["entries"]:
            print(f"{e['date']}  {e['kind']:8s}  {e['slug']:44s}  {e.get('canonical_url') or ''}")
        return 0

    receipt = verify_repo(
        root,
        slugs=args.slugs or None,
        online=args.online,
        require_node=args.require_node,
        strict_feed=args.strict_feed,
    )
    if args.json:
        print(json.dumps(receipt, indent=2, ensure_ascii=False))
    else:
        print_human(receipt)
    return 0 if receipt["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
