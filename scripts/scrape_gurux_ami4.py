#!/usr/bin/env python3
"""Mirror the Gurux.DLMS.AMI4 documentation book as Markdown.

The crawler uses Drupal's per-page book navigation as the source of truth for
the hierarchy. Same-site documentation pages linked from the content of any
book page are mirrored under ``references/``. Images and linked attachments
are downloaded so the resulting documentation can be read offline.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from lxml import etree
from lxml import html as lxml_html


ROOT_URL = "https://www.gurux.fi/Gurux.DLMS.AMI4"
USER_AGENT = "Gurux-AMI4-docs-mirror/1.0 (+local documentation archive)"
PAGE_TIMEOUT_SECONDS = 45
MAX_RETRIES = 4
DOWNLOAD_SUFFIXES = {
    ".7z",
    ".csv",
    ".doc",
    ".docx",
    ".gz",
    ".json",
    ".pdf",
    ".rar",
    ".tar",
    ".tsv",
    ".txt",
    ".xls",
    ".xlsx",
    ".xml",
    ".zip",
}
IMAGE_SUFFIXES = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}
EXCLUDED_REFERENCE_PREFIXES = (
    "/admin",
    "/comment",
    "/contact",
    "/core",
    "/faq",
    "/files",
    "/gxdn",
    "/index.php",
    "/media",
    "/node",
    "/privacy",
    "/profiles",
    "/project",
    "/search",
    "/sites",
    "/themes",
    "/user",
)


def class_xpath(class_name: str) -> str:
    return (
        "contains(concat(' ', normalize-space(@class), ' '), "
        f"' {class_name} ')"
    )


def canonicalize_url(url: str, base: str | None = None) -> str:
    absolute = urllib.parse.urljoin(base or ROOT_URL, html.unescape(url.strip()))
    parsed = urllib.parse.urlsplit(absolute)
    scheme = parsed.scheme.lower()
    host = parsed.netloc.lower()
    if host == "gurux.fi":
        host = "www.gurux.fi"
    path = re.sub(r"/{2,}", "/", parsed.path or "/")
    if path != "/":
        path = path.rstrip("/")
    return urllib.parse.urlunsplit((scheme, host, path, "", ""))


def url_key(url: str) -> str:
    return canonicalize_url(url).casefold()


def yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def slugify(value: str) -> str:
    value = html.unescape(value).strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "page"


def safe_filename_from_url(url: str, fallback: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    name = urllib.parse.unquote(PurePosixPath(parsed.path).name)
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-.")
    return name or fallback


@dataclass
class Page:
    url: str
    title: str
    kind: str
    parent_key: str | None = None
    children: list[str] = field(default_factory=list)
    body_html: str = ""
    body_links: list[tuple[str, str]] = field(default_factory=list)
    referred_by: list[str] = field(default_factory=list)
    output_path: Path | None = None


class Mirror:
    def __init__(
        self,
        output_dir: Path,
        delay: float,
        max_pages: int,
        pandoc: str,
    ) -> None:
        self.output_dir = output_dir.resolve()
        self.delay = delay
        self.max_pages = max_pages
        self.pandoc = pandoc
        self.pages: dict[str, Page] = {}
        self.fetch_errors: list[dict[str, str]] = []
        self.asset_urls: dict[str, Path] = {}
        self.attachment_urls: dict[str, Path] = {}
        self.url_aliases: dict[str, str] = {}
        self.last_request_at = 0.0
        self.root_key = url_key(ROOT_URL)
        self.scraped_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

        parsed_root = urllib.parse.urlsplit(ROOT_URL)
        self.allowed_host = parsed_root.netloc.lower()
        self.opener = urllib.request.build_opener()
        self.opener.addheaders = [("User-Agent", USER_AGENT), ("Accept", "text/html,*/*;q=0.8")]

        robots = urllib.robotparser.RobotFileParser()
        robots.set_url(f"{parsed_root.scheme}://{parsed_root.netloc}/robots.txt")
        try:
            robots.read()
        except Exception as exc:  # A checked-in mirror should still be refreshable if robots.txt is briefly down.
            print(f"warning: could not read robots.txt: {exc}", file=sys.stderr)
        self.robots = robots

    def throttle(self) -> None:
        elapsed = time.monotonic() - self.last_request_at
        if elapsed < self.delay:
            time.sleep(self.delay - elapsed)

    def fetch(self, url: str) -> tuple[bytes, str, str]:
        url = canonicalize_url(url)
        if not self.robots.can_fetch(USER_AGENT, url):
            raise RuntimeError(f"robots.txt disallows fetching {url}")

        last_error: Exception | None = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                self.throttle()
                request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
                with self.opener.open(request, timeout=PAGE_TIMEOUT_SECONDS) as response:
                    payload = response.read()
                    content_type = response.headers.get_content_type()
                    final_url = canonicalize_url(response.geturl())
                self.last_request_at = time.monotonic()
                return payload, content_type, final_url
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
                last_error = exc
                if attempt < MAX_RETRIES:
                    time.sleep(min(2**attempt, 8))
        raise RuntimeError(f"failed to fetch {url}: {last_error}")

    def parse_page(
        self,
        requested_url: str,
        kind: str,
        parent_key: str | None,
        navigation_title: str | None = None,
    ) -> tuple[Page, list[tuple[str, str]]]:
        payload, content_type, final_url = self.fetch(requested_url)
        if content_type not in {"text/html", "application/xhtml+xml"}:
            raise RuntimeError(f"expected HTML at {requested_url}, got {content_type}")

        document = lxml_html.fromstring(payload, base_url=final_url)
        canonical_nodes = document.xpath("//link[contains(concat(' ', @rel, ' '), ' canonical ')]/@href")
        page_url = canonicalize_url(canonical_nodes[0], final_url) if canonical_nodes else final_url

        title_nodes = document.xpath(
            "//main//h1[" + class_xpath("page-title") + "][1] | //main//article[1]//h1[1]"
        )
        if title_nodes:
            title = " ".join(title_nodes[0].itertext()).strip()
        else:
            document_titles = document.xpath("//title[1]/text()")
            if document_titles:
                title = document_titles[0].split(" | ", 1)[0].strip()
            else:
                title = PurePosixPath(urllib.parse.urlsplit(page_url).path).name or "Gurux.DLMS.AMI4"
        if navigation_title:
            title = navigation_title

        articles = document.xpath("//main//article[1]")
        if not articles:
            raise RuntimeError(f"no documentation article found at {page_url}")
        article = articles[0]
        bodies = article.xpath(".//div[" + class_xpath("field--name-body") + "][1]")
        if not bodies:
            raise RuntimeError(f"no documentation body found at {page_url}")
        body = bodies[0]
        body_html = "".join(
            etree.tostring(child, encoding="unicode", method="html") for child in body
        )
        if body.text and body.text.strip():
            body_html = html.escape(body.text) + body_html

        body_links: list[tuple[str, str]] = []
        for anchor in body.xpath(".//a[@href]"):
            href = anchor.get("href", "").strip()
            if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            link_url = canonicalize_url(href, page_url)
            link_text = " ".join(anchor.itertext()).strip() or link_url
            body_links.append((link_url, link_text))

        children: list[tuple[str, str]] = []
        book_navs = article.xpath(".//nav[starts-with(@aria-labelledby, 'book-label-')][1]")
        if book_navs:
            # A child list, when present, is the direct UL before the traversal heading.
            # Leaf pages contain only the later prev/up/next UL, whose "Up" link has no rel.
            child_anchors = book_navs[0].xpath(
                "./ul[following-sibling::h2[contains(normalize-space(.), 'Book traversal')]][1]"
                "/li/a[not(@rel)]"
            )
            for anchor in child_anchors:
                href = anchor.get("href", "")
                label = " ".join(anchor.itertext()).strip()
                children.append((canonicalize_url(href, page_url), label))

        return (
            Page(
                url=page_url,
                title=title,
                kind=kind,
                parent_key=parent_key,
                body_html=body_html,
                body_links=body_links,
            ),
            children,
        )

    def discover_book(self) -> None:
        pending: deque[tuple[str, str | None, str | None]] = deque([(ROOT_URL, None, None)])
        queued = {self.root_key}

        while pending:
            requested_url, parent_key, navigation_title = pending.popleft()
            requested_key = url_key(requested_url)
            if requested_key in self.pages:
                continue
            if len(self.pages) >= self.max_pages:
                raise RuntimeError(f"crawl exceeded --max-pages={self.max_pages}")

            print(f"book: {requested_url}")
            page, children = self.parse_page(
                requested_url,
                "book",
                parent_key,
                navigation_title=navigation_title,
            )
            key = url_key(page.url)
            if key in self.pages:
                continue
            self.pages[key] = page

            for child_url, child_title in children:
                child_key = url_key(child_url)
                if child_key == key:
                    continue
                if child_key not in page.children:
                    page.children.append(child_key)
                if child_key not in queued:
                    queued.add(child_key)
                    pending.append((child_url, key, child_title))

        if self.root_key not in self.pages:
            # Accommodate a canonical root URL whose only difference is normalization.
            roots = [key for key, page in self.pages.items() if page.parent_key is None]
            if len(roots) != 1:
                raise RuntimeError("could not identify the root book page")
            self.root_key = roots[0]

    def is_reference_page(self, url: str) -> bool:
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme not in {"http", "https"}:
            return False
        host = parsed.netloc.lower()
        if host == "gurux.fi":
            host = "www.gurux.fi"
        if host != self.allowed_host:
            return False
        path = parsed.path or "/"
        folded = path.casefold()
        if path == "/" or any(folded.startswith(prefix) for prefix in EXCLUDED_REFERENCE_PREFIXES):
            return False
        suffix = PurePosixPath(path).suffix.casefold()
        if suffix in IMAGE_SUFFIXES or suffix in DOWNLOAD_SUFFIXES:
            return False
        return True

    def discover_references(self) -> None:
        pending: deque[str] = deque()
        queued: set[str] = set()
        urls: dict[str, str] = {}
        parents: dict[str, str | None] = {}
        navigation_titles: dict[str, str | None] = {}
        sources: dict[str, set[str]] = {}

        def queue_body_reference(link_url: str, source_key: str) -> None:
            key = url_key(link_url)
            if key in self.pages or not self.is_reference_page(link_url):
                return
            sources.setdefault(key, set()).add(source_key)
            urls.setdefault(key, link_url)
            parents.setdefault(key, None)
            navigation_titles.setdefault(key, None)
            if key not in queued:
                queued.add(key)
                pending.append(key)

        def queue_structural_child(
            child_url: str,
            child_parent_key: str,
            child_title: str,
        ) -> str:
            key = url_key(child_url)
            urls.setdefault(key, child_url)
            parents[key] = child_parent_key
            navigation_titles[key] = child_title
            if key not in self.pages and key not in queued:
                queued.add(key)
                # Structural children take priority over unrelated cross-references.
                pending.appendleft(key)
            return key

        for source_key, page in list(self.pages.items()):
            for link_url, _ in page.body_links:
                queue_body_reference(link_url, source_key)

        while pending:
            key = pending.popleft()
            if key in self.pages:
                continue
            if len(self.pages) >= self.max_pages:
                raise RuntimeError(f"crawl exceeded --max-pages={self.max_pages}")
            url = urls[key]

            # Some source links omit an intermediate path segment. If the URL's final
            # component unambiguously names a page already in the book, treat it as an
            # alias and rewrite it to that page instead of preserving a known-broken link.
            url_name = slugify(PurePosixPath(urllib.parse.urlsplit(url).path).name)
            matching_book_keys = [
                page_key
                for page_key, page in self.pages.items()
                if page.kind == "book" and slugify(page.title) == url_name
            ]
            if len(matching_book_keys) == 1:
                self.url_aliases[key] = matching_book_keys[0]
                continue

            print(f"reference: {url}")
            try:
                page, children = self.parse_page(
                    url,
                    "reference",
                    parents.get(key),
                    navigation_title=navigation_titles.get(key),
                )
            except RuntimeError as exc:
                self.fetch_errors.append({"url": url, "error": str(exc)})
                print(f"warning: {exc}", file=sys.stderr)
                continue
            page.referred_by = sorted(sources.get(key, set()))
            self.pages[key] = page

            for child_url, child_title in children:
                child_key = queue_structural_child(child_url, key, child_title)
                if child_key != key and child_key not in page.children:
                    page.children.append(child_key)

            # A referenced page can itself explain concepts through other Gurux docs.
            # Recursing here implements the same reference rule at every discovered level.
            for link_url, _ in page.body_links:
                queue_body_reference(link_url, key)

    def assign_output_paths(self) -> None:
        root = self.pages[self.root_key]
        root.output_path = self.output_dir / "README.md"

        def assign_children(parent_key: str, parent_dir: Path) -> None:
            parent = self.pages[parent_key]
            used: set[str] = set()
            for child_key in parent.children:
                child = self.pages.get(child_key)
                if child is None:
                    raise RuntimeError(f"missing discovered child {child_key} of {parent.url}")
                slug = slugify(child.title)
                if slug in used:
                    slug = f"{slug}-{hashlib.sha1(child.url.encode()).hexdigest()[:7]}"
                used.add(slug)
                if child.children:
                    child.output_path = parent_dir / slug / "README.md"
                    assign_children(child_key, parent_dir / slug)
                else:
                    child.output_path = parent_dir / f"{slug}.md"

        assign_children(self.root_key, self.output_dir)

        references_dir = self.output_dir / "references"
        used_reference_slugs: set[str] = set()

        def assign_reference_children(parent_key: str, parent_dir: Path) -> None:
            parent = self.pages[parent_key]
            used: set[str] = set()
            for child_key in parent.children:
                child = self.pages[child_key]
                if child.kind != "reference":
                    continue
                slug = slugify(child.title)
                if slug in used:
                    slug = f"{slug}-{hashlib.sha1(child.url.encode()).hexdigest()[:7]}"
                used.add(slug)
                if child.children:
                    child.output_path = parent_dir / slug / "README.md"
                    assign_reference_children(child_key, parent_dir / slug)
                else:
                    child.output_path = parent_dir / f"{slug}.md"

        reference_roots = sorted(
            (
                (key, page)
                for key, page in self.pages.items()
                if page.kind == "reference" and page.parent_key is None
            ),
            key=lambda item: item[1].title.casefold(),
        )
        for key, page in reference_roots:
            slug = slugify(page.title)
            if slug in used_reference_slugs:
                slug = f"{slug}-{hashlib.sha1(page.url.encode()).hexdigest()[:7]}"
            used_reference_slugs.add(slug)
            if page.children:
                page.output_path = references_dir / slug / "README.md"
                assign_reference_children(key, references_dir / slug)
            else:
                page.output_path = references_dir / f"{slug}.md"

    def download_resource(self, url: str, category: str) -> Path | None:
        lookup = self.asset_urls if category == "assets" else self.attachment_urls
        key = url_key(url)
        if key in lookup:
            return lookup[key]
        try:
            payload, content_type, final_url = self.fetch(url)
        except RuntimeError as exc:
            self.fetch_errors.append({"url": url, "error": str(exc)})
            print(f"warning: {exc}", file=sys.stderr)
            return None

        digest = hashlib.sha256(final_url.encode()).hexdigest()[:10]
        guessed_extension = mimetypes.guess_extension(content_type) or ""
        fallback = f"resource{guessed_extension}"
        original_name = safe_filename_from_url(final_url, fallback)
        filename = f"{digest}-{original_name}"
        destination = self.output_dir / category / filename
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
        lookup[key] = destination
        return destination

    def rewrite_fragment(self, page: Page) -> str:
        assert page.output_path is not None
        wrapper = lxml_html.fragment_fromstring(page.body_html or "<p></p>", create_parent="div")

        for unwanted in wrapper.xpath(".//script | .//style | .//head | .//noscript | .//form"):
            unwanted.drop_tree()
        for description in wrapper.xpath(".//div[" + class_xpath("description") + "]"):
            description.tag = "p"
            description.attrib.clear()
        for decorative in wrapper.xpath(".//center"):
            decorative.drop_tag()
        for iframe in wrapper.xpath(".//iframe[@src]"):
            source = urllib.parse.urljoin(page.url, iframe.get("src", ""))
            title = iframe.get("title") or "Embedded content"
            replacement = lxml_html.Element("p")
            anchor = lxml_html.Element("a", href=source)
            anchor.text = title
            replacement.append(anchor)
            iframe.getparent().replace(iframe, replacement)
        for anchor in wrapper.xpath(".//a[@href]"):
            previous = anchor.getprevious()
            if previous is not None and previous.tag == "a" and not previous.tail:
                previous.tail = " "
            for attribute in list(anchor.attrib):
                if attribute not in {"href", "title"}:
                    del anchor.attrib[attribute]
        for preformatted in wrapper.xpath(".//pre"):
            preformatted.attrib.clear()
        for generic_div in wrapper.xpath(".//div"):
            generic_div.drop_tag()
        if wrapper.xpath(".//h1"):
            for level in range(5, 0, -1):
                for heading in wrapper.xpath(f".//h{level}"):
                    heading.tag = f"h{level + 1}"

        for image in wrapper.xpath(".//img[@src]"):
            source = canonicalize_url(image.get("src", ""), page.url)
            parsed = urllib.parse.urlsplit(source)
            if parsed.netloc.lower() in {"gurux.fi", "www.gurux.fi"}:
                local = self.download_resource(source, "assets")
                if local is not None:
                    image.set("src", os.path.relpath(local, page.output_path.parent).replace(os.sep, "/"))
            else:
                image.set("src", source)
            for attribute in list(image.attrib):
                if attribute not in {"src", "alt", "title"}:
                    del image.attrib[attribute]

        page_map = {key: candidate.output_path for key, candidate in self.pages.items()}
        for alias_key, target_key in self.url_aliases.items():
            page_map[alias_key] = self.pages[target_key].output_path
        for anchor in wrapper.xpath(".//a[@href]"):
            raw_href = anchor.get("href", "").strip()
            if not raw_href or raw_href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            absolute_with_fragment = urllib.parse.urljoin(page.url, raw_href)
            parsed = urllib.parse.urlsplit(absolute_with_fragment)
            absolute = canonicalize_url(absolute_with_fragment)
            key = url_key(absolute)
            if key in page_map and page_map[key] is not None:
                target = page_map[key]
                relative = os.path.relpath(target, page.output_path.parent).replace(os.sep, "/")
                if parsed.fragment:
                    relative += "#" + parsed.fragment
                anchor.set("href", relative)
                continue

            suffix = PurePosixPath(parsed.path).suffix.casefold()
            host = parsed.netloc.lower()
            if host in {"gurux.fi", "www.gurux.fi"} and suffix in DOWNLOAD_SUFFIXES:
                local = self.download_resource(absolute, "attachments")
                if local is not None:
                    anchor.set(
                        "href",
                        os.path.relpath(local, page.output_path.parent).replace(os.sep, "/"),
                    )
                    continue
            anchor.set("href", absolute_with_fragment)

        return "".join(
            etree.tostring(child, encoding="unicode", method="html") for child in wrapper
        )

    def html_to_markdown(self, fragment: str) -> str:
        process = subprocess.run(
            [
                self.pandoc,
                "--from=html",
                "--to=gfm",
                "--wrap=none",
                "--markdown-headings=atx",
            ],
            input=fragment,
            text=True,
            capture_output=True,
            check=False,
        )
        if process.returncode != 0:
            raise RuntimeError(f"pandoc conversion failed: {process.stderr.strip()}")
        markdown = process.stdout.strip()
        markdown = re.sub(r"\n{3,}", "\n\n", markdown)
        return markdown

    def relative_link(self, source: Path, target: Path) -> str:
        return os.path.relpath(target, source.parent).replace(os.sep, "/")

    def render_page(self, key: str, page: Page) -> str:
        assert page.output_path is not None
        metadata = [
            "---",
            f"title: {yaml_string(page.title)}",
            f"source_url: {yaml_string(page.url)}",
            f"scraped_at: {yaml_string(self.scraped_at)}",
            f"kind: {yaml_string(page.kind)}",
        ]
        if page.parent_key and page.parent_key in self.pages:
            parent = self.pages[page.parent_key]
            assert parent.output_path is not None
            metadata.append(
                f"parent: {yaml_string(self.relative_link(page.output_path, parent.output_path))}"
            )
        metadata.extend(["---", ""])

        body = self.html_to_markdown(self.rewrite_fragment(page))
        parts = metadata + [f"# {page.title}", "", f"[Original Gurux page]({page.url})"]
        if body:
            parts.extend(["", body])

        if page.children:
            parts.extend(["", "## Child pages", ""])
            for child_key in page.children:
                child = self.pages[child_key]
                assert child.output_path is not None
                parts.append(
                    f"- [{child.title}]({self.relative_link(page.output_path, child.output_path)})"
                )

        if page.kind == "reference" and page.referred_by:
            parts.extend(["", "## Referenced by", ""])
            for source_key in page.referred_by:
                source = self.pages[source_key]
                assert source.output_path is not None
                parts.append(
                    f"- [{source.title}]({self.relative_link(page.output_path, source.output_path)})"
                )

        return "\n".join(parts).rstrip() + "\n"

    def write_summary(self) -> None:
        summary_path = self.output_dir / "SUMMARY.md"
        lines = ["# Gurux.DLMS.AMI4 documentation tree", ""]

        def add_node(key: str, depth: int) -> None:
            page = self.pages[key]
            assert page.output_path is not None
            relative = page.output_path.relative_to(self.output_dir).as_posix()
            lines.append(f"{'  ' * depth}- [{page.title}]({relative})")
            for child_key in page.children:
                add_node(child_key, depth + 1)

        add_node(self.root_key, 0)
        reference_roots = sorted(
            (
                (key, page)
                for key, page in self.pages.items()
                if page.kind == "reference" and page.parent_key is None
            ),
            key=lambda item: item[1].title.casefold(),
        )
        if reference_roots:
            lines.extend(["", "## Referenced documentation", ""])
            for key, _ in reference_roots:
                add_node(key, 0)
        summary_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    def write_manifest(self) -> None:
        manifest = {
            "root_url": ROOT_URL,
            "scraped_at": self.scraped_at,
            "book_page_count": sum(page.kind == "book" for page in self.pages.values()),
            "reference_page_count": sum(page.kind == "reference" for page in self.pages.values()),
            "asset_count": len(self.asset_urls),
            "attachment_count": len(self.attachment_urls),
            "repaired_internal_link_count": len(self.url_aliases),
            "fetch_errors": self.fetch_errors,
            "pages": [],
        }
        for key, page in sorted(self.pages.items(), key=lambda item: str(item[1].output_path)):
            assert page.output_path is not None
            manifest["pages"].append(
                {
                    "title": page.title,
                    "url": page.url,
                    "kind": page.kind,
                    "path": page.output_path.relative_to(self.output_dir).as_posix(),
                    "parent_url": self.pages[page.parent_key].url if page.parent_key else None,
                    "child_urls": [self.pages[child].url for child in page.children],
                    "referred_by_urls": [self.pages[source].url for source in page.referred_by],
                }
            )
        (self.output_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def validate_local_links(self) -> list[str]:
        errors: list[str] = []
        link_pattern = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
        for markdown_path in self.output_dir.rglob("*.md"):
            content = markdown_path.read_text(encoding="utf-8")
            for target in link_pattern.findall(content):
                target = target.strip().split(maxsplit=1)[0].strip("<>")
                if not target or target.startswith(("#", "http://", "https://", "mailto:", "tel:")):
                    continue
                target_path = urllib.parse.unquote(target.split("#", 1)[0])
                if not target_path:
                    continue
                resolved = (markdown_path.parent / target_path).resolve()
                if not resolved.exists():
                    errors.append(
                        f"{markdown_path.relative_to(self.output_dir)} -> {target}"
                    )
        return errors

    def run(self) -> None:
        self.discover_book()
        self.discover_references()
        self.assign_output_paths()

        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        for key, page in sorted(self.pages.items(), key=lambda item: str(item[1].output_path)):
            assert page.output_path is not None
            page.output_path.parent.mkdir(parents=True, exist_ok=True)
            page.output_path.write_text(self.render_page(key, page), encoding="utf-8")

        self.write_summary()
        self.write_manifest()
        broken_links = self.validate_local_links()
        if broken_links:
            raise RuntimeError("broken local links:\n" + "\n".join(broken_links))

        print(
            json.dumps(
                {
                    "book_pages": sum(page.kind == "book" for page in self.pages.values()),
                    "reference_pages": sum(page.kind == "reference" for page in self.pages.values()),
                    "assets": len(self.asset_urls),
                    "attachments": len(self.attachment_urls),
                    "repaired_internal_links": len(self.url_aliases),
                    "fetch_errors": len(self.fetch_errors),
                    "output": str(self.output_dir),
                },
                indent=2,
            )
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/gurux-dlms-ami4"),
        help="output directory (default: docs/gurux-dlms-ami4)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.35,
        help="minimum delay between HTTP requests in seconds (default: 0.35)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=500,
        help="safety limit for HTML pages (default: 500)",
    )
    parser.add_argument(
        "--pandoc",
        default=shutil.which("pandoc") or "pandoc",
        help="path to pandoc",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        Mirror(args.output, args.delay, args.max_pages, args.pandoc).run()
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
