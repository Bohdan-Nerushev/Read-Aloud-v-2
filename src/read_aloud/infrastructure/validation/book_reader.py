"""Multi-format book reader and markup cleaner for TXT, FB2, EPUB, and Markdown."""

from __future__ import annotations

import codecs
import html
import posixpath
import re
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from typing import Final

from read_aloud.domain.errors import ValidationError
from read_aloud.infrastructure.validation.txt_validator import (
    ValidatedText,
    decode_plain_text_bytes,
    read_file_bytes,
    validate_and_read_txt,
)

SUPPORTED_BOOK_EXTENSIONS: Final[frozenset[str]] = frozenset({".txt", ".fb2", ".epub", ".md"})

_MAX_EPUB_UNCOMPRESSED_BYTES: Final[int] = 200 * 1024 * 1024
_XML_DANGEROUS_DECL_RE: Final[re.Pattern[str]] = re.compile(
    r"<!(?:DOCTYPE|ENTITY)\b", re.IGNORECASE
)
_XML_ENCODING_RE: Final[re.Pattern[str]] = re.compile(
    rb'encoding=["\']([A-Za-z0-9._-]+)["\']', re.IGNORECASE
)
_FOOTNOTE_TEXT_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*(?:\[\d+\]|\(\d+\)|\d+|\*+)\s*$"
)
_ORNAMENTAL_DIVIDER_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*(?:(?:\*\s*){3,}|(?:-\s*){3,}|(?:_\s*){3,}|(?:=\s*){3,}|(?:~\s*){3,})\s*$"
)
_SPACE_BEFORE_PUNCT_RE: Final[re.Pattern[str]] = re.compile(r"[ \t]+([.,!?;:])")
_MULTI_SPACE_RE: Final[re.Pattern[str]] = re.compile(r"[ \t]{2,}")

# Markdown cleaning patterns
_MD_FRONTMATTER_RE: Final[re.Pattern[str]] = re.compile(
    r"\A---\s*\n.*?\n(?:---|\.\.\.)\s*(?:\n|\Z)", re.DOTALL
)
_MD_FENCED_CODE_RE: Final[re.Pattern[str]] = re.compile(
    r"(?m)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ \t]{0,3}\1[ \t]*$", re.DOTALL
)
_MD_HTML_COMMENT_RE: Final[re.Pattern[str]] = re.compile(r"<!--.*?-->", re.DOTALL)
_MD_LINK_DEF_RE: Final[re.Pattern[str]] = re.compile(
    r"(?m)^[ \t]{0,3}\[[^\]]+\]:[ \t]+\S+[^\n]*$"
)
_MD_IMAGE_RE: Final[re.Pattern[str]] = re.compile(r"!\[[^\]]*\]\([^)]*\)|!\[[^\]]*\]\[[^\]]*\]")
_MD_LINK_INLINE_RE: Final[re.Pattern[str]] = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_MD_LINK_REF_RE: Final[re.Pattern[str]] = re.compile(r"\[([^\]]+)\]\[[^\]]*\]")
_MD_AUTOLINK_RE: Final[re.Pattern[str]] = re.compile(r"<(?:https?://|mailto:)[^>]+>", re.IGNORECASE)
_MD_HTML_TAG_RE: Final[re.Pattern[str]] = re.compile(r"<[^>]+>")
_MD_TABLE_SEP_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*\|?(?:\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?\s*$"
)
_MD_ATX_HEADING_RE: Final[re.Pattern[str]] = re.compile(r"^\s{0,3}#{1,6}[ \t]+")
_MD_ATX_TRAILING_RE: Final[re.Pattern[str]] = re.compile(r"[ \t]+#+\s*$")
_MD_SETEXT_UNDERLINE_RE: Final[re.Pattern[str]] = re.compile(r"^\s{0,3}(?:={2,}|-{2,})\s*$")
_MD_BLOCKQUOTE_RE: Final[re.Pattern[str]] = re.compile(r"^\s{0,3}(?:>[ \t]*)+")
_MD_LIST_MARKER_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*(?:[-*+]|\d+[.)])[ \t]+(?:\[[ xX]\][ \t]+)?"
)
_MD_INLINE_CODE_RE: Final[re.Pattern[str]] = re.compile(r"`+([^`]+)`+")
_MD_STRIKE_RE: Final[re.Pattern[str]] = re.compile(r"~~(.+?)~~")
_MD_BOLD_ASTERISK_RE: Final[re.Pattern[str]] = re.compile(r"\*\*\*([^*]+)\*\*\*|\*\*([^*]+)\*\*")
_MD_ITALIC_ASTERISK_RE: Final[re.Pattern[str]] = re.compile(r"\*(?!\s)([^*\n]+?)(?<!\s)\*")
_MD_BOLD_UNDERSCORE_RE: Final[re.Pattern[str]] = re.compile(
    r"(?<!\w)___([^_]+)___(?!\w)|(?<!\w)__([^_]+)__(?!\w)"
)
_MD_ITALIC_UNDERSCORE_RE: Final[re.Pattern[str]] = re.compile(r"(?<!\w)_([^_\n]+)_(?!\w)")
_MD_ESCAPE_RE: Final[re.Pattern[str]] = re.compile(r"\\([\\`*_{}\[\]()#+\-.!~>|])")

_EPUB_SKIP_TAGS: Final[frozenset[str]] = frozenset(
    {"head", "script", "style", "nav", "noscript", "svg", "math"}
)
_EPUB_BLOCK_TAGS: Final[frozenset[str]] = frozenset(
    {
        "p",
        "div",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "blockquote",
        "li",
        "section",
        "article",
        "figcaption",
        "tr",
    }
)
_FB2_BLOCK_TAGS: Final[frozenset[str]] = frozenset(
    {"p", "title", "subtitle", "v", "empty-line", "text-author"}
)
_FB2_SKIP_BODY_NAMES: Final[frozenset[str]] = frozenset({"notes", "comments"})


def validate_and_read_book(path: Path) -> ValidatedText:
    """Validate, parse, and clean speakable text from .txt, .fb2, .epub, or .md files."""
    ext = path.suffix.lower()
    if ext not in SUPPORTED_BOOK_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_BOOK_EXTENSIONS))
        raise ValidationError(
            f"Unsupported file format '{ext or '(none)'}' for '{path.name}'. "
            f"Supported formats: {supported}."
        )

    if ext == ".txt":
        return validate_and_read_txt(path)
    if ext == ".md":
        return _read_markdown(path)
    if ext == ".fb2":
        return _read_fb2(path)
    return _read_epub(path)


def clean_markdown(raw_text: str) -> str:
    """Strip Markdown syntax while preserving normal prose punctuation and paragraphs."""
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = _MD_FRONTMATTER_RE.sub("", text)
    text = _MD_FENCED_CODE_RE.sub("", text)
    text = _MD_HTML_COMMENT_RE.sub("", text)
    text = _MD_LINK_DEF_RE.sub("", text)
    text = _MD_IMAGE_RE.sub("", text)
    text = _MD_LINK_INLINE_RE.sub(r"\1", text)
    text = _MD_LINK_REF_RE.sub(r"\1", text)
    text = _MD_AUTOLINK_RE.sub("", text)
    text = _MD_HTML_TAG_RE.sub(" ", text)
    text = html.unescape(text)

    cleaned_lines: list[str] = []
    for raw_line in text.split("\n"):
        if _MD_TABLE_SEP_RE.match(raw_line) or _MD_SETEXT_UNDERLINE_RE.match(raw_line):
            continue
        if _ORNAMENTAL_DIVIDER_RE.match(raw_line):
            cleaned_lines.append("")
            continue

        line = _MD_BLOCKQUOTE_RE.sub("", raw_line)
        line = _MD_ATX_HEADING_RE.sub("", line)
        line = _MD_ATX_TRAILING_RE.sub("", line)
        line = _MD_LIST_MARKER_RE.sub("", line)

        if "|" in line:
            line = line.strip().strip("|").replace("|", " ")

        line = _MD_INLINE_CODE_RE.sub(r"\1", line)
        line = _MD_STRIKE_RE.sub(r"\1", line)
        line = _MD_BOLD_ASTERISK_RE.sub(lambda m: m.group(1) or m.group(2) or "", line)
        line = _MD_ITALIC_ASTERISK_RE.sub(r"\1", line)
        line = _MD_BOLD_UNDERSCORE_RE.sub(lambda m: m.group(1) or m.group(2) or "", line)
        line = _MD_ITALIC_UNDERSCORE_RE.sub(r"\1", line)
        line = _MD_ESCAPE_RE.sub(r"\1", line)
        cleaned_lines.append(line)

    return _normalize_extracted_text("\n".join(cleaned_lines))


def _read_markdown(path: Path) -> ValidatedText:
    raw = read_file_bytes(path)
    decoded = decode_plain_text_bytes(raw, path)
    cleaned = clean_markdown(decoded.text)
    if not cleaned:
        raise ValidationError(f"File '{path.name}' contains no speakable text after Markdown cleanup.")
    return ValidatedText(path=path, encoding=decoded.encoding, text=cleaned)


def _read_fb2(path: Path) -> ValidatedText:
    raw = read_file_bytes(path)
    root, encoding = _parse_xml_bytes(raw, path.name, format_label="FB2")
    if _local_tag(root.tag) != "FictionBook":
        raise ValidationError(f"File '{path.name}' is not valid FB2 (missing FictionBook root).")

    blocks: list[str] = []
    for child in root:
        if _local_tag(child.tag) != "body":
            continue
        body_name = str(child.attrib.get("name", "")).strip().lower()
        if body_name in _FB2_SKIP_BODY_NAMES:
            continue
        _collect_fb2_blocks(child, blocks)

    cleaned = _normalize_extracted_text("\n\n".join(blocks))
    if not cleaned:
        raise ValidationError(f"File '{path.name}' is valid FB2 but contains no speakable text.")
    return ValidatedText(path=path, encoding=encoding, text=cleaned)


def _collect_fb2_blocks(node: ET.Element, blocks: list[str]) -> None:
    tag = _local_tag(node.tag)
    if tag in {"description", "binary"}:
        return
    if tag == "empty-line":
        blocks.append("")
        return
    if tag in {"p", "subtitle", "v", "text-author"}:
        text = _extract_fb2_inline_text(node).strip()
        if text and not _ORNAMENTAL_DIVIDER_RE.match(text):
            blocks.append(text)
        return
    if tag == "title":
        title_parts = [_extract_fb2_inline_text(child).strip() for child in node]
        title_text = " ".join(part for part in title_parts if part)
        if not title_text:
            title_text = _extract_fb2_inline_text(node).strip()
        if title_text and not _ORNAMENTAL_DIVIDER_RE.match(title_text):
            blocks.append(title_text)
        return

    for child in node:
        _collect_fb2_blocks(child, blocks)


def _extract_fb2_inline_text(node: ET.Element) -> str:
    parts: list[str] = []
    if node.text:
        parts.append(node.text)
    for child in node:
        tag = _local_tag(child.tag)
        if tag == "a" and _is_fb2_note_link(child):
            if child.tail:
                parts.append(child.tail)
            continue
        parts.append(_extract_fb2_inline_text(child))
        if child.tail:
            parts.append(child.tail)
    return "".join(parts)


def _is_fb2_note_link(elem: ET.Element) -> bool:
    if str(elem.attrib.get("type", "")).strip().lower() == "note":
        return True
    text = "".join(elem.itertext()).strip()
    return bool(_FOOTNOTE_TEXT_RE.match(text))


def _read_epub(path: Path) -> ValidatedText:
    if not path.exists():
        raise ValidationError(f"File not found: {path.name}")
    if not path.is_file():
        raise ValidationError(f"Selected path is not a file: {path.name}")

    try:
        with zipfile.ZipFile(path, "r") as zf:
            _validate_epub_zip_limits(zf, path.name)
            opf_path = _resolve_epub_opf_path(zf, path.name)
            chapter_paths = _resolve_epub_spine_paths(zf, opf_path, path.name)

            chapter_texts: list[str] = []
            for member_path in chapter_paths:
                try:
                    raw_chapter = zf.read(member_path)
                except KeyError as exc:
                    raise ValidationError(
                        f"File '{path.name}' is not valid EPUB (missing spine item '{member_path}')."
                    ) from exc
                decoded = _decode_xml_or_html_bytes(raw_chapter, path.name)
                extracted = _extract_html_text(decoded)
                if extracted:
                    chapter_texts.append(extracted)
    except ValidationError:
        raise
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValidationError(f"File '{path.name}' is not valid EPUB: {exc}") from exc

    cleaned = _normalize_extracted_text("\n\n".join(chapter_texts))
    if not cleaned:
        raise ValidationError(f"File '{path.name}' is valid EPUB but contains no speakable text.")
    return ValidatedText(path=path, encoding="utf-8", text=cleaned)


def _validate_epub_zip_limits(zf: zipfile.ZipFile, filename: str) -> None:
    total_size = 0
    for info in zf.infolist():
        if _is_unsafe_zip_member(info.filename):
            raise ValidationError(
                f"File '{filename}' is not valid EPUB (unsafe archive path '{info.filename}')."
            )
        total_size += max(0, info.file_size)
        if total_size > _MAX_EPUB_UNCOMPRESSED_BYTES:
            raise ValidationError(
                f"File '{filename}' exceeds safe EPUB uncompressed size limit."
            )


def _is_unsafe_zip_member(member: str) -> bool:
    if member.startswith("/") or "\\" in member:
        return True
    return ".." in PurePosixPath(member).parts


def _resolve_epub_opf_path(zf: zipfile.ZipFile, filename: str) -> str:
    try:
        container_bytes = zf.read("META-INF/container.xml")
    except KeyError as exc:
        raise ValidationError(
            f"File '{filename}' is not valid EPUB (missing META-INF/container.xml)."
        ) from exc

    root, _ = _parse_xml_bytes(container_bytes, filename, format_label="EPUB")
    for elem in root.iter():
        if _local_tag(elem.tag) == "rootfile":
            full_path = str(elem.attrib.get("full-path", "")).strip()
            if full_path and not _is_unsafe_zip_member(full_path):
                return posixpath.normpath(full_path)
    raise ValidationError(
        f"File '{filename}' is not valid EPUB (missing rootfile path in container.xml)."
    )


def _resolve_epub_spine_paths(zf: zipfile.ZipFile, opf_path: str, filename: str) -> list[str]:
    try:
        opf_bytes = zf.read(opf_path)
    except KeyError as exc:
        raise ValidationError(
            f"File '{filename}' is not valid EPUB (missing OPF '{opf_path}')."
        ) from exc

    opf_root, _ = _parse_xml_bytes(opf_bytes, filename, format_label="EPUB")
    opf_dir = posixpath.dirname(opf_path)

    manifest: dict[str, tuple[str, str, set[str]]] = {}
    spine_ids: list[str] = []

    for elem in opf_root.iter():
        tag = _local_tag(elem.tag)
        if tag == "item":
            item_id = str(elem.attrib.get("id", "")).strip()
            href = str(elem.attrib.get("href", "")).strip()
            media_type = str(elem.attrib.get("media-type", "")).strip().lower()
            props = set(str(elem.attrib.get("properties", "")).split())
            if item_id and href:
                manifest[item_id] = (href, media_type, props)
        elif tag == "itemref":
            idref = str(elem.attrib.get("idref", "")).strip()
            if idref:
                spine_ids.append(idref)

    resolved_paths: list[str] = []
    for item_id in spine_ids:
        entry = manifest.get(item_id)
        if entry is None:
            continue
        href, media_type, props = entry
        if "nav" in props:
            continue
        if media_type and media_type not in {"application/xhtml+xml", "text/html"}:
            continue
        clean_href = urllib.parse.unquote(href.split("#", 1)[0])
        joined = posixpath.normpath(posixpath.join(opf_dir, clean_href) if opf_dir else clean_href)
        if _is_unsafe_zip_member(joined):
            raise ValidationError(
                f"File '{filename}' is not valid EPUB (unsafe spine path '{href}')."
            )
        resolved_paths.append(joined)

    if not resolved_paths:
        raise ValidationError(f"File '{filename}' is not valid EPUB (empty reading spine).")
    return resolved_paths


class _EpubHtmlTextExtractor(HTMLParser):
    """Extract readable paragraphs from EPUB XHTML/HTML while skipping non-prose elements."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_stack: list[str] = []
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lower = tag.lower()
        attr_map = {k.lower(): (v or "").lower() for k, v in attrs}

        if self._skip_stack:
            self._skip_stack.append(lower)
            return

        if lower in _EPUB_SKIP_TAGS or _is_epub_skip_attr(lower, attr_map):
            self._skip_stack.append(lower)
            return

        if lower == "br":
            self._parts.append("\n")
        elif lower in _EPUB_BLOCK_TAGS:
            self._parts.append("\n\n")

    def handle_endtag(self, tag: str) -> None:
        lower = tag.lower()
        if self._skip_stack:
            if lower in self._skip_stack:
                while self._skip_stack:
                    popped = self._skip_stack.pop()
                    if popped == lower:
                        break
            return

        if lower in _EPUB_BLOCK_TAGS:
            self._parts.append("\n\n")

    def handle_data(self, data: str) -> None:
        if not self._skip_stack and data:
            self._parts.append(data)

    def get_text(self) -> str:
        return "".join(self._parts)


def _is_epub_skip_attr(tag: str, attrs: dict[str, str]) -> bool:
    epub_type = attrs.get("epub:type", "")
    role = attrs.get("role", "")
    if tag == "a" and ("noteref" in epub_type or "doc-noteref" in role):
        return True
    if tag == "aside" and ("footnote" in epub_type or "doc-footnote" in role):
        return True
    return False


def _extract_html_text(markup: str) -> str:
    parser = _EpubHtmlTextExtractor()
    parser.feed(markup)
    parser.close()
    return _normalize_extracted_text(parser.get_text())


def _parse_xml_bytes(raw: bytes, filename: str, *, format_label: str) -> tuple[ET.Element, str]:
    if _XML_DANGEROUS_DECL_RE.search(raw.decode("latin-1", errors="ignore")):
        raise ValidationError(
            f"File '{filename}' is not valid {format_label} (unsafe XML DOCTYPE/ENTITY declaration)."
        )

    enc_match = _XML_ENCODING_RE.search(raw[:512])
    encoding = enc_match.group(1).decode("ascii", errors="ignore").lower() if enc_match else "utf-8"

    try:
        return ET.fromstring(raw), encoding
    except ET.ParseError as exc:
        if raw.startswith(codecs.BOM_UTF8):
            try:
                return ET.fromstring(raw.decode("utf-8-sig")), "utf-8-sig"
            except (UnicodeDecodeError, ET.ParseError):
                pass
        raise ValidationError(f"File '{filename}' is not valid {format_label}: {exc}") from exc


def _decode_xml_or_html_bytes(raw: bytes, filename: str) -> str:
    if raw.startswith(codecs.BOM_UTF8):
        try:
            return raw.decode("utf-8-sig", errors="strict")
        except UnicodeDecodeError:
            pass
    try:
        return raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        pass
    try:
        return raw.decode("cp1251", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValidationError(f"File '{filename}' contains undecodable chapter bytes.") from exc


def _local_tag(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def _normalize_extracted_text(text: str) -> str:
    cleaned = (
        text.replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\u00ad", "")
        .replace("\ufeff", "")
        .replace("\u00a0", " ")
    )
    paragraphs: list[str] = []
    current_lines: list[str] = []

    for raw_line in cleaned.split("\n"):
        stripped = _MULTI_SPACE_RE.sub(" ", raw_line).strip()
        stripped = _SPACE_BEFORE_PUNCT_RE.sub(r"\1", stripped)
        if not stripped or _ORNAMENTAL_DIVIDER_RE.match(stripped):
            if current_lines:
                paragraphs.append(" ".join(current_lines))
                current_lines.clear()
            continue
        current_lines.append(stripped)

    if current_lines:
        paragraphs.append(" ".join(current_lines))

    return "\n\n".join(paragraphs)
