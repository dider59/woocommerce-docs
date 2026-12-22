#!/usr/bin/env python3
"""
woo_docs.py - Build a local, LLM-friendly mirror of the WooCommerce
developer docs from github.com/woocommerce/woocommerce/tree/trunk/docs

Approach:
    - Folder tree is mirrored 1:1. It is already well organized.
    - Reading sequence comes from metadata, not alphabetical sort:
      _category_.json position per folder, sidebar_position per file.
    - Discovery via GitHub API tree of the docs/ subtree only.
      Content via raw files, cached by blob SHA, so reruns download
      only changed files.
    - MDX is cleaned to plain Markdown: imports/JSX stripped,
      admonitions converted, internal links rewritten to local paths.

Usage:
    python3 woo_docs.py                  # full build into ./woocommerce-docs
    python3 woo_docs.py discover         # category order + counts only
    python3 woo_docs.py --ref trunk      # branch or release tag
    python3 woo_docs.py --category extensions --category apis
    python3 woo_docs.py --offline        # rebuild from cache only
    python3 woo_docs.py --self-test      # parser/cleaner tests, no network

Optional: set GITHUB_TOKEN to raise the GitHub API rate limit.
Standard library only. Python 3.10+.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import posixpath
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

REPO = "woocommerce/woocommerce"
API = f"https://api.github.com/repos/{REPO}"
RAW = f"https://raw.githubusercontent.com/{REPO}"
SITE = "https://developer.woocommerce.com"
USER_AGENT = "woo-docs/1.0 (local LLM documentation mirror)"
EXCLUDED_DIR = "_docu-tools"
KEPT_TOOL_FILES = {"_docu-tools/llms-txt/llms.txt", "_docu-tools/sidebars.ts"}


# [STRIPPED 74 bytes]
# HTTP
# [STRIPPED 74 bytes]

class FetchError(Exception):
    pass


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


class Client:
    def __init__(self, cache_dir: Path, delay: float, force: bool, offline: bool):
        self.cache_dir = cache_dir
        self.delay = delay
        self.force = force
        self.offline = offline

    def _request(self, url: str, accept: str) -> bytes:
        headers = {"User-Agent": USER_AGENT, "Accept": accept}
        token = os.environ.get("GITHUB_TOKEN")
        if token and "api.github.com" in url:
            headers["Authorization"] = f"Bearer {token}"
        last: Exception | None = None
        for attempt in range(4):
            if self.delay:
                time.sleep(self.delay)
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=30) as response:
                    return response.read()
            except urllib.error.HTTPError as exc:
                last = FetchError(f"HTTP {exc.code} for {url}")
                if exc.code == 403 and "rate limit" in str(exc.reason).lower():
                    raise FetchError(
                        "GitHub API rate limit hit. Set GITHUB_TOKEN or wait.") from exc
                if exc.code not in (429, 500, 502, 503, 504):
                    raise last from exc
                time.sleep(2 ** attempt)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last = FetchError(f"{exc} for {url}")
                time.sleep(2 ** attempt)
        raise last or FetchError(url)

    def api_json(self, url: str) -> dict:
        if self.offline:
            raise FetchError(f"offline: {url}")
        return json.loads(self._request(url, "application/vnd.github+json"))

    def raw_file(self, commit: str, repo_path: str, blob_sha: str) -> str:
        """Fetch a repo file, cached by blob SHA. repo_path is docs/..."""
        cache_file = self.cache_dir / "raw" / repo_path
        meta_file = cache_file.with_name(cache_file.name + ".meta.json")
        if cache_file.exists() and not self.force:
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
            except (ValueError, OSError):
                meta = {}
            if self.offline or meta.get("blob_sha") == blob_sha:
                return cache_file.read_text(encoding="utf-8")
        if self.offline:
            raise FetchError(f"offline and not cached: {repo_path}")
        quoted = "/".join(urllib.parse.quote(s) for s in repo_path.split("/"))
        text = self._request(f"{RAW}/{commit}/{quoted}", "text/plain").decode(
            "utf-8", errors="replace")
        atomic_write(cache_file, text)
        atomic_write(meta_file, json.dumps({"blob_sha": blob_sha, "commit": commit}))
        return text


# [STRIPPED 74 bytes]
# Discovery: docs subtree via GitHub API
# [STRIPPED 74 bytes]

@dataclass
class TreeEntry:
    path: str          # relative to docs/, e.g. extensions/foo.md
    sha: str
    size: int


def discover_tree(client: Client, ref: str) -> tuple[str, list[TreeEntry]]:
    """Return (commit_sha, entries under docs/). Cached for --offline."""
    cache_file = client.cache_dir / "tree.json"
    if client.offline:
        if not cache_file.exists():
            raise FetchError("offline and no cached tree.json")
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        return data["commit"], [TreeEntry(**e) for e in data["entries"]]

    commit = client.api_json(f"{API}/commits/{urllib.parse.quote(ref, safe='')}")["sha"]
    root_tree = client.api_json(f"{API}/git/trees/{commit}")
    docs_sha = next((e["sha"] for e in root_tree.get("tree", [])
                     if e["path"] == "docs" and e["type"] == "tree"), None)
    if not docs_sha:
        raise FetchError("docs/ folder not found in repo tree")
    docs_tree = client.api_json(f"{API}/git/trees/{docs_sha}?recursive=1")
    if docs_tree.get("truncated"):
        raise FetchError("docs tree response truncated by GitHub API; "
                         "use a GITHUB_TOKEN or report this")
    entries = [TreeEntry(e["path"], e["sha"], e.get("size", 0))
               for e in docs_tree.get("tree", []) if e["type"] == "blob"]
    atomic_write(cache_file, json.dumps(
        {"ref": ref, "commit": commit,
         "entries": [vars(e) for e in entries]}, indent=2))
    return commit, entries


# [STRIPPED 74 bytes]
# Frontmatter (YAML subset) and page model
# [STRIPPED 74 bytes]

def parse_frontmatter(raw: str) -> tuple[dict, str]:
    if not raw.startswith("---"):
        return {}, raw
    end = raw.find("\n---", 3)
    if end == -1:
        return {}, raw
    meta: dict = {}
    last_key = None
    for line in raw[3:end].splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if line[0] in " \t" and last_key:  # folded continuation
            meta[last_key] = f"{meta[last_key]} {line.strip()}".strip()
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip()
        last_key = key
        if value in (">", "|", ">-", "|-"):
            meta[key] = ""
        elif value.lower() in ("true", "false"):
            meta[key] = value.lower() == "true"
        elif re.fullmatch(r"-?\d+", value):
            meta[key] = int(value)
        elif re.fullmatch(r"-?\d+\.\d+", value):
            meta[key] = float(value)
        else:
            meta[key] = value.strip("\"'")
    body = raw[end + 4:].lstrip("\n")
    return meta, body


def humanize(name: str) -> str:
    name = re.sub(r"^\d+[-_]", "", name)
    return name.replace("-", " ").replace("_", " ").strip().title() or name


@dataclass
class Page:
    source_path: str                 # relative to docs/
    category: str                    # top-level folder
    blob_sha: str = ""
    title: str = ""
    description: str = ""
    sidebar_position: float | None = None
    sidebar_label: str = ""
    slug: str = ""
    draft: bool = False
    unlisted: bool = False
    is_index: bool = False
    depth: int = 0
    order: int = 0
    local_path: str = ""             # relative to output root
    site_url: str = ""
    raw: str = ""
    body: str = ""
    tokens: int = 0
    warnings: list[str] = field(default_factory=list)

    @property
    def folder(self) -> str:
        return posixpath.dirname(self.source_path)


def site_url_for(page: Page) -> str:
    if page.slug.startswith("/"):
        return f"{SITE}/docs{page.slug.rstrip('/')}/"
    folder = page.folder
    if page.is_index:
        path = folder
    elif page.slug:
        path = posixpath.join(folder, page.slug) if folder else page.slug
    else:
        path = re.sub(r"\.mdx?$", "", page.source_path)
    return f"{SITE}/docs/{path.strip('/')}/" if path.strip("/") else f"{SITE}/docs/"


# [STRIPPED 74 bytes]
# Ordering: category positions + sidebar_position, DFS pre-order
# [STRIPPED 74 bytes]

def order_pages(pages: list[Page],
                categories: dict[str, dict]) -> tuple[list[Page], dict]:
    """categories: folder path -> {position, label}. Returns ordered pages
    and ordering diagnostics."""
    folders: set[str] = set()
    for page in pages:
        parts = page.folder.split("/") if page.folder else []
        for i in range(1, len(parts) + 1):
            folders.add("/".join(parts[:i]))

    index_by_folder = {p.folder: p for p in pages if p.is_index}
    files_by_folder: dict[str, list[Page]] = {}
    for page in pages:
        if not page.is_index:
            files_by_folder.setdefault(page.folder, []).append(page)
    subfolders: dict[str, list[str]] = {}
    for folder in folders:
        parent = posixpath.dirname(folder)
        subfolders.setdefault(parent, []).append(folder)

    diagnostics = {"missing_position": [], "duplicate_positions": [],
                   "folders_without_category": sorted(
                       f for f in folders if f not in categories)}

    def sort_key(item) -> tuple:
        # item is ("folder", path) or ("file", Page)
        if item[0] == "folder":
            position = categories.get(item[1], {}).get("position")
            name = posixpath.basename(item[1]).lower()
        else:
            position = item[1].sidebar_position
            name = posixpath.basename(item[1].source_path).lower()
        return (position is None, position if position is not None else 0, name)

    ordered: list[Page] = []

    def visit(folder: str) -> None:
        index_page = index_by_folder.get(folder)
        if index_page is not None:
            segments = len(folder.split("/")) if folder else 0
            index_page.depth = max(0, segments - 1)
            ordered.append(index_page)
        children = ([("folder", f) for f in subfolders.get(folder, [])]
                    + [("file", p) for p in files_by_folder.get(folder, [])])
        seen_positions: dict[float, str] = {}
        for kind, item in children:
            position = (categories.get(item, {}).get("position") if kind == "folder"
                        else item.sidebar_position)
            label = item if kind == "folder" else item.source_path
            if position is None and kind == "file":
                diagnostics["missing_position"].append(label)
            elif position is not None:
                if position in seen_positions:
                    diagnostics["duplicate_positions"].append(
                        f"{folder or '.'}: position {position} used by "
                        f"{seen_positions[position]} and {label}")
                seen_positions[position] = label
        for kind, item in sorted(children, key=sort_key):
            if kind == "folder":
                visit(item)
            else:
                item.depth = len(folder.split("/")) if folder else 0
                ordered.append(item)

    visit("")
    for index, page in enumerate(ordered):
        page.order = index
    diagnostics["missing_position"].sort()
    return ordered, diagnostics


# [STRIPPED 74 bytes]
# MDX cleaning
# [STRIPPED 74 bytes]

LINK_RE = re.compile(r"(!?\[[^\]]*\])\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
ADMONITION_RE = re.compile(r"^:::(note|tip|info|warning|caution|danger)\s*(.*)$")
IMG_TAG_RE = re.compile(r"<img\s+[^>]*?src=[\"']([^\"']+)[\"'][^>]*?>", re.I)
ALT_RE = re.compile(r"alt=[\"']([^\"']*)[\"']", re.I)


def clean_mdx(body: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            line = re.sub(r"^(\s*)```(?:language|lang)-([A-Za-z0-9_+-]+)\s*$",
                          r"\1```\2", line)
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue
        if re.match(r"^(import|export)\s", stripped):
            continue
        admonition = ADMONITION_RE.match(stripped)
        if admonition:
            kind = admonition.group(1).title()
            title = admonition.group(2).strip()
            out.append(f"> **{kind}:** {title}".rstrip())
            continue
        if stripped == ":::":
            continue
        tab = re.search(r"<TabItem[^>]*label=[\"']([^\"']+)[\"']", line)
        if tab:
            out.append(f"**{tab.group(1)}**")
            continue
        if re.fullmatch(r"</?(Tabs|TabItem|DocCardList|details|summary)[^>]*>",
                        stripped):
            continue
        line = IMG_TAG_RE.sub(
            lambda m: f"![{(ALT_RE.search(m.group(0)) or [None, ''])[1]}]({m.group(1)})",
            line)
        # Strip JSX component tags, keep inner text.
        line = re.sub(r"</?[A-Z][A-Za-z0-9.]*(\s[^>]*)?/?>", "", line)
        line = re.sub(r"<!--.*?-->", "", line)
        line = line.replace("<br />", " ").replace("<br/>", " ")
        out.append(line)
    text = "\n".join(out)
    text = html.unescape(text).replace("\xa0", " ")
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def rewrite_links(body: str, page: Page, source_map: dict[str, str],
                  site_map: dict[str, str], broken: list[str],
                  commit: str) -> str:
    current_dir = posixpath.dirname(page.local_path) or "."

    def local(target_local: str, anchor: str) -> str:
        return f"({posixpath.relpath(target_local, current_dir)}{anchor})"

    def repl(match: re.Match) -> str:
        label, target = match.group(1), match.group(2)
        is_image = label.startswith("!")
        if target.startswith(("#", "mailto:", "tel:")):
            return match.group(0)
        path_part, _, fragment = target.partition("#")
        anchor = f"#{fragment}" if fragment else ""
        path_part = urllib.parse.unquote(path_part)

        # Site-absolute images and links.
        if path_part.startswith("/img/"):
            return f"{label}({SITE}/docs{path_part})"
        site_path = None
        if path_part.startswith("/docs/"):
            site_path = path_part[len("/docs/"):]
        elif path_part.startswith(f"{SITE}/docs/"):
            site_path = path_part[len(SITE) + len("/docs/"):]
        if site_path is not None:
            key = re.sub(r"\.mdx?$", "", site_path.strip("/"))
            if key in site_map:
                return label + local(site_map[key], anchor)
            return f"{label}({SITE}/docs/{site_path.lstrip('/')}{anchor})"
        if re.match(r"https?://", path_part):
            return match.group(0)

        # Relative to the source file.
        resolved = posixpath.normpath(
            posixpath.join(page.folder, path_part)) if page.folder else \
            posixpath.normpath(path_part)
        candidates = [resolved,
                      re.sub(r"\.mdx$", ".md", resolved),
                      resolved + ".md",
                      resolved + "/README.md",
                      resolved + "/index.md"]
        for candidate in candidates:
            if candidate in source_map:
                return label + local(source_map[candidate], anchor)
        if is_image:
            # Image not mirrored: point at the repo file at this commit.
            repo_path = "docs/" + resolved.lstrip("./")
            if "_docu-tools/static/" in repo_path:
                img = repo_path.split("_docu-tools/static/", 1)[1]
                return f"{label}({SITE}/docs/{img})"
            return f"{label}({RAW}/{commit}/{repo_path})"
        if path_part:
            broken.append(f"{page.source_path} -> {target}")
        return match.group(0)

    # Do not rewrite inside fenced code blocks.
    parts = re.split(r"(?ms)(^```.*?^```\s*$)", body)
    return "".join(part if part.startswith("```") else LINK_RE.sub(repl, part)
                   for part in parts)


def extract_description(body: str) -> str:
    text = re.sub(r"(?m)^# .*$", "", body, count=1)
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block or block.startswith(("#", "!", "|", "-", "*", ">", "```")):
            continue
        block = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", block)
        block = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", block)
        block = re.sub(r"[*_`]+", "", block)
        block = re.sub(r"\s+", " ", block).strip()
        if len(block) > 30:
            return block[:197].rstrip() + ("..." if len(block) > 200 else "")
    return ""


def frontmatter(page: Page, commit: str) -> str:
    fields = [
        ("title", page.title),
        ("category", page.category),
        ("url", page.site_url),
        ("source", f"docs/{page.source_path}"),
        ("source_github", f"https://github.com/{REPO}/blob/{commit}/docs/{page.source_path}"),
        ("order", page.order),
        ("depth", page.depth),
        ("sidebar_position", page.sidebar_position),
        ("description", page.description),
    ]
    lines = ["---"]
    for key, value in fields:
        if value in ("", None):
            continue
        lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}"
                     if isinstance(value, str) else f"{key}: {value}")
    lines.append("---\n")
    return "\n".join(lines)


# [STRIPPED 74 bytes]
# Build outputs
# [STRIPPED 74 bytes]

def capped(items: list[str], limit: int = 50) -> list[str]:
    shown = [f"- {item}" for item in items[:limit]]
    if len(items) > limit:
        shown.append(f"- ... and {len(items) - limit} more")
    return shown or ["- none"]


def write_outputs(output: Path, pages: list[Page], categories: dict[str, dict],
                  commit: str, ref: str, stats: dict,
                  curated_llms: str) -> None:
    # CONTENTS.md: full sequential index.
    lines = ["# WooCommerce Developer Docs - Contents", "",
             f"Source: https://github.com/{REPO}/tree/{ref}/docs "
             f"(commit {commit[:12]})", ""]
    for page in pages:
        indent = "  " * page.depth
        lines.append(f"{indent}- [{page.title}]({page.local_path})")
    atomic_write(output / "CONTENTS.md", "\n".join(lines) + "\n")

    # llms.txt: category map, top pages per category.
    lines = ["# WooCommerce Developer Documentation (local mirror)", "",
             "> Local Markdown mirror of the WooCommerce developer docs. "
             "Start here, open CONTENTS.md for the full sequential list, "
             "then load only the pages you need. Every page carries its "
             "source URL in frontmatter.", "",
             f"- [Full contents](CONTENTS.md): {len(pages)} pages in reading order",
             "- [Curated index](llms-curated.txt): upstream llms.txt, links localized",
             ""]
    top_categories = sorted({p.category for p in pages if p.category},
                            key=lambda c: (categories.get(c, {}).get("position") is None,
                                           categories.get(c, {}).get("position") or 0, c))
    for category in top_categories:
        label = categories.get(category, {}).get("label") or humanize(category)
        group = [p for p in pages if p.category == category]
        lines += [f"## {label}", ""]
        shown = [p for p in group if p.depth <= 1][:20]
        for page in shown:
            desc = f": {page.description}" if page.description else ""
            lines.append(f"- [{page.title}]({page.local_path}){desc}")
        if len(group) > len(shown):
            lines.append(f"- ... {len(group) - len(shown)} more in CONTENTS.md")
        lines.append("")
    atomic_write(output / "llms.txt", "\n".join(lines))
    if curated_llms:
        atomic_write(output / "llms-curated.txt", curated_llms)

    atomic_write(output / "AGENTS.md", f"""# Using this documentation

Local Markdown mirror of the WooCommerce developer docs
(source commit {commit[:12]}, ref {ref}).

Rules for agents:
- Read `llms.txt` first, then `CONTENTS.md` for the full sequence.
- Search before loading: `rg -i "term" .` inside this folder.
- Folder names are topics: `extensions/`, `theming/`, `apis/`,
  `block-development/`, `features/`, `best-practices/`, `code-snippets/`.
- Load the smallest relevant page, never a whole category.
- Cite the `url` from the page frontmatter as the source.
- Code Reference (classes, hooks) is not in this mirror.
""")

    manifest = {
        "source": f"https://github.com/{REPO}/tree/{ref}/docs",
        "ref": ref, "commit": commit,
        "pages": len(pages),
        "tokens_approx": sum(p.tokens for p in pages),
        "categories": {c: sum(1 for p in pages if p.category == c)
                       for c in top_categories},
        "page_list": [
            {"order": p.order, "depth": p.depth, "category": p.category,
             "title": p.title, "path": p.local_path, "url": p.site_url,
             "source": f"docs/{p.source_path}",
             "sidebar_position": p.sidebar_position,
             "tokens_approx": p.tokens}
            for p in pages],
    }
    atomic_write(output / "manifest.json",
                 json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")

    report = ["# Build report", "",
              f"Snapshot date: {date.today().isoformat()}",
              f"Ref: {ref}, commit: {commit}",
              f"Pages: {len(pages)}, tokens approx: {manifest['tokens_approx']}",
              f"Draft/unlisted excluded: {len(stats['excluded'])}",
              f"Non-Markdown files ignored: {stats['ignored_files']}", "",
              "| Category | Pages |", "| --- | ---: |"]
    report += [f"| {c} | {n} |" for c, n in manifest["categories"].items()]
    report += ["", "## Failed downloads", *capped(stats["failed"]),
               "", "## Draft/unlisted excluded", *capped(stats["excluded"]),
               "", "## Folders without _category_.json",
               *capped(stats["folders_without_category"]),
               "", "## Duplicate sidebar positions",
               *capped(stats["duplicate_positions"]),
               "", "## Pages without sidebar_position (alphabetical fallback)",
               *capped(stats["missing_position"]),
               "", "## Broken relative links", *capped(sorted(set(stats["broken"]))),
               "", "## Page warnings", *capped(stats["warnings"])]
    atomic_write(output / "report.md", "\n".join(report) + "\n")


def localize_curated_llms(text: str, site_map: dict[str, str]) -> str:
    def repl(match: re.Match) -> str:
        label, target = match.group(1), match.group(2)
        prefix = f"{SITE}/docs/"
        if target.startswith(prefix):
            key = re.sub(r"\.mdx?$", "", target[len(prefix):].strip("/"))
            # README/index pages map by their folder key too.
            key = re.sub(r"/(README|index)$", "", key)
            if key in site_map:
                return f"{label}({site_map[key]})"
            if key + "/README" in site_map:
                return f"{label}({site_map[key + '/README']})"
        return match.group(0)
    return LINK_RE.sub(repl, text)


# [STRIPPED 74 bytes]
# Main pipeline
# [STRIPPED 74 bytes]

def run(args: argparse.Namespace) -> int:
    output = Path(args.output)
    client = Client(Path(args.cache), args.delay, args.force, args.offline)

    print(f"Discovering docs tree at ref {args.ref}...")
    commit, entries = discover_tree(client, args.ref)
    print(f"  commit {commit[:12]}, {len(entries)} files under docs/")

    selected = set(args.category or [])
    excluded_categories = set(args.exclude_category or [])

    def wanted(path: str) -> bool:
        if path in KEPT_TOOL_FILES:
            return True
        if path.startswith(EXCLUDED_DIR + "/"):
            return False
        top = path.split("/", 1)[0] if "/" in path else ""
        if selected and top not in selected:
            return False
        return top not in excluded_categories

    md_entries = [e for e in entries if wanted(e.path)
                  and re.search(r"\.mdx?$", e.path)]
    category_entries = [e for e in entries if wanted(e.path)
                        and posixpath.basename(e.path) == "_category_.json"]
    ignored = sum(1 for e in entries if wanted(e.path)
                  and not re.search(r"\.mdx?$", e.path)
                  and posixpath.basename(e.path) != "_category_.json"
                  and e.path not in KEPT_TOOL_FILES)
    print(f"  markdown pages: {len(md_entries)}, "
          f"category files: {len(category_entries)}, ignored: {ignored}")

    # Category metadata first: it defines folder order and labels.
    categories: dict[str, dict] = {}
    for entry in category_entries:
        try:
            text = client.raw_file(commit, f"docs/{entry.path}", entry.sha)
            data = json.loads(text)
            folder = posixpath.dirname(entry.path)
            categories[folder] = {"position": data.get("position"),
                                  "label": data.get("label", "")}
        except Exception as exc:
            print(f"  warning: bad _category_.json {entry.path}: {exc}")

    if args.command == "discover":
        counts: dict[str, int] = {}
        for entry in md_entries:
            top = entry.path.split("/", 1)[0]
            counts[top] = counts.get(top, 0) + 1
        ordered_cats = sorted(counts, key=lambda c: (
            categories.get(c, {}).get("position") is None,
            categories.get(c, {}).get("position") or 0, c))
        print("\nCategory order (position, pages):")
        for category in ordered_cats:
            meta = categories.get(category, {})
            print(f"  {meta.get('position', '-'):>4}  {category:<28} "
                  f"{counts[category]:>4}  {meta.get('label', '')}")
        print("\nDiscovery only. Run without 'discover' to build.")
        return 0

    print("Fetching Markdown (cached by blob SHA)...")
    pages: list[Page] = []
    failed: list[str] = []
    done = 0

    def load(entry: TreeEntry) -> Page:
        page = Page(source_path=entry.path,
                    category=entry.path.split("/", 1)[0] if "/" in entry.path else "",
                    blob_sha=entry.sha)
        page.raw = client.raw_file(commit, f"docs/{entry.path}", entry.sha)
        return page

    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = {pool.submit(load, e): e for e in md_entries}
        for future in as_completed(futures):
            entry = futures[future]
            done += 1
            if done % 100 == 0 or done == len(md_entries):
                print(f"  {done}/{len(md_entries)}")
            try:
                pages.append(future.result())
            except Exception as exc:
                failed.append(f"{entry.path}: {exc}")

    excluded: list[str] = []
    kept: list[Page] = []
    for page in pages:
        meta, body = parse_frontmatter(page.raw)
        page.sidebar_position = meta.get("sidebar_position")
        if not isinstance(page.sidebar_position, (int, float)):
            page.sidebar_position = None
        page.sidebar_label = str(meta.get("sidebar_label", ""))
        page.slug = str(meta.get("slug", ""))
        page.draft = bool(meta.get("draft"))
        page.unlisted = bool(meta.get("unlisted"))
        page.description = str(meta.get("description", ""))
        base = posixpath.basename(page.source_path)
        page.is_index = base in ("README.md", "index.md", "README.mdx", "index.mdx")
        heading = re.search(r"(?m)^# (.+)$", body)
        page.title = (str(meta.get("title", ""))
                      or (heading.group(1).strip() if heading else "")
                      or page.sidebar_label
                      or (categories.get(page.folder, {}).get("label", "")
                          if page.is_index else "")
                      or humanize(re.sub(r"\.mdx?$", "", base)))
        page.body = body
        page.local_path = re.sub(r"\.mdx$", ".md", page.source_path)
        page.site_url = site_url_for(page)
        if (page.draft or page.unlisted) and not args.include_drafts:
            excluded.append(f"{page.source_path} "
                            f"({'draft' if page.draft else 'unlisted'})")
            continue
        kept.append(page)
    pages = kept

    pages, diagnostics = order_pages(pages, categories)

    source_map = {p.source_path: p.local_path for p in pages}
    site_map: dict[str, str] = {}
    for page in pages:
        key = re.sub(r"\.mdx?$", "", page.source_path)
        site_map[key] = page.local_path
        if page.is_index:
            site_map[page.folder] = page.local_path
        site_key = page.site_url[len(SITE) + len("/docs/"):].strip("/")
        if site_key:
            site_map[site_key] = page.local_path

    broken: list[str] = []
    warnings: list[str] = []
    for page in pages:
        body = clean_mdx(page.body)
        body = rewrite_links(body, page, source_map, site_map, broken, commit)
        if not body.startswith("# "):
            body = f"# {page.title}\n\n" + body
        page.body = body
        if not page.description:
            page.description = extract_description(body)
        page.tokens = max(1, round(len(body) / 4))
        if len(body) < 200:
            page.warnings.append("suspiciously short body")
        if re.search(r"(?m)^:::", body):
            page.warnings.append("leftover admonition marker")
        if re.search(r"<[A-Z][A-Za-z]+(\s|>|/)", body):
            page.warnings.append("leftover JSX component")
        warnings += [f"{page.local_path}: {w}" for w in page.warnings]
        atomic_write(output / page.local_path, frontmatter(page, commit) + body)

    curated = ""
    llms_entry = next((e for e in entries
                       if e.path == "_docu-tools/llms-txt/llms.txt"), None)
    if llms_entry:
        try:
            curated = localize_curated_llms(
                client.raw_file(commit, f"docs/{llms_entry.path}", llms_entry.sha),
                site_map)
        except Exception as exc:
            print(f"  warning: curated llms.txt skipped: {exc}")

    stats = {"failed": failed, "excluded": excluded, "ignored_files": ignored,
             "broken": broken, "warnings": warnings, **diagnostics}
    write_outputs(output, pages, categories, commit, args.ref, stats, curated)

    tokens = sum(p.tokens for p in pages)
    print(f"\nDone: {len(pages)} pages, ~{tokens} tokens -> {output}/")
    print(f"Start with {output}/llms.txt, check {output}/report.md")
    return 1 if failed else 0


# [STRIPPED 74 bytes]
# Self-test (no network)
# [STRIPPED 74 bytes]

def self_test() -> int:
    meta, body = parse_frontmatter(
        "---\ntitle: Scaffolding\nsidebar_position: 4\ndraft: false\n---\n\n# Scaffolding\n")
    assert meta == {"title": "Scaffolding", "sidebar_position": 4, "draft": False}
    assert body.startswith("# Scaffolding")

    def page(path, position=None, index=False):
        p = Page(source_path=path, category=path.split("/")[0],
                 sidebar_position=position, is_index=index,
                 title=path, local_path=path)
        return p

    pages = [
        page("apis/rest-api/products.md", 2),
        page("getting-started/scaffolding.md", 4),
        page("getting-started/README.md", None, True),
        page("getting-started/development-environment.md", 2),
        page("apis/README.md", None, True),
    ]
    categories = {"getting-started": {"position": 1, "label": "Getting started"},
                  "apis": {"position": 5, "label": "APIs"}}
    ordered, diag = order_pages(pages, categories)
    assert [p.source_path for p in ordered] == [
        "getting-started/README.md",
        "getting-started/development-environment.md",
        "getting-started/scaffolding.md",
        "apis/README.md",
        "apis/rest-api/products.md"], [p.source_path for p in ordered]
    assert ordered[0].depth == 0 and ordered[1].depth == 1

    cleaned = clean_mdx(
        "import Tabs from '@theme/Tabs';\n\n# Title\n\n"
        ":::note Heads up\nRead this first.\n:::\n\n"
        "<Tabs>\n<TabItem value=\"php\" label=\"PHP\">\n\n```php\necho 1;\n```\n\n"
        "</TabItem>\n</Tabs>\n\n![Alt](/img/doc_images/x.png)\n")
    assert "import" not in cleaned
    assert "> **Note:** Heads up" in cleaned
    assert "**PHP**" in cleaned and "<Tabs>" not in cleaned
    assert "```php" in cleaned

    p = page("extensions/foo.md", 1)
    p.site_url = site_url_for(p)
    assert p.site_url == f"{SITE}/docs/extensions/foo/"
    broken: list[str] = []
    out = rewrite_links(
        "See [bar](../theming/bar.md#x) and [api](/docs/apis/rest-api/) "
        "and ![i](/img/doc_images/y.png).",
        p, {"theming/bar.md": "theming/bar.md"},
        {"apis/rest-api": "apis/rest-api/index.md"}, broken, "abc123")
    assert "(../theming/bar.md#x)" in out, out
    assert "(../apis/rest-api/index.md)" in out, out
    assert f"({SITE}/docs/img/doc_images/y.png)" in out
    assert not broken
    print("self-test: all assertions passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build local LLM-friendly WooCommerce developer docs.")
    parser.add_argument("command", nargs="?", default="all",
                        choices=["all", "discover"])
    parser.add_argument("--output", default="woocommerce-docs")
    parser.add_argument("--cache", default=".woo-docs-cache")
    parser.add_argument("--ref", default="trunk",
                        help="branch or release tag (default: trunk)")
    parser.add_argument("--category", action="append",
                        help="limit to top-level category, repeatable")
    parser.add_argument("--exclude-category", action="append")
    parser.add_argument("--include-drafts", action="store_true")
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--delay", type=float, default=0.1)
    parser.add_argument("--force", action="store_true", help="ignore cache")
    parser.add_argument("--offline", action="store_true", help="cache only")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    try:
        return run(args)
    except FetchError as exc:
        print(f"ERROR: {exc}")
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted. Cache is kept, rerun to resume.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
