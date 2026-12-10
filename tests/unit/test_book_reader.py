"""TDD unit tests for multi-format book reader (.txt, .fb2, .epub, .md) and markup cleanup."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from read_aloud.application.use_cases.import_txt import ImportTxtUseCase
from read_aloud.domain.errors import ValidationError
from read_aloud.infrastructure.validation.book_reader import (
    SUPPORTED_BOOK_EXTENSIONS,
    validate_and_read_book,
)


def _write_minimal_epub(
    epub_path: Path,
    *,
    chapters: list[tuple[str, str, str]],
    spine_ids: list[str],
    include_nav: bool = True,
    opf_dir: str = "OEBPS",
) -> None:
    """Create a minimal valid EPUB archive in tmp_path."""
    prefix = f"{opf_dir}/" if opf_dir else ""
    manifest_items: list[str] = []
    if include_nav:
        manifest_items.append(
            '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
        )
    for item_id, href, _ in chapters:
        manifest_items.append(
            f'<item id="{item_id}" href="{href}" media-type="application/xhtml+xml"/>'
        )
    spine_refs = "\n    ".join(f'<itemref idref="{item_id}"/>' for item_id in spine_ids)

    container_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
        "<rootfiles>"
        f'<rootfile full-path="{prefix}content.opf" media-type="application/oebps-package+xml"/>'
        "</rootfiles>"
        "</container>"
    )
    opf_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0">'
        '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
        "<dc:title>Ignored Metadata Title</dc:title>"
        "</metadata>"
        "<manifest>\n    "
        + "\n    ".join(manifest_items)
        + "\n  </manifest>"
        "<spine>\n    "
        + spine_refs
        + "\n  </spine>"
        "</package>"
    )

    with zipfile.ZipFile(epub_path, "w") as zf:
        zf.writestr("mimetype", "application/epub+zip")
        zf.writestr("META-INF/container.xml", container_xml)
        zf.writestr(f"{prefix}content.opf", opf_xml)
        if include_nav:
            zf.writestr(
                f"{prefix}nav.xhtml",
                '<html><body><nav epub:type="toc"><ol><li>Table of Contents</li></ol></nav></body></html>',
            )
        for _, href, content in chapters:
            zf.writestr(f"{prefix}{href}", content)


def test_supported_extensions_strict_and_rejects_unsupported(tmp_path: Path) -> None:
    assert SUPPORTED_BOOK_EXTENSIONS == frozenset({".txt", ".fb2", ".epub", ".md"})

    for ext in (".pdf", ".docx", ".markdown", ".fb2.zip", ".html"):
        bad = tmp_path / f"book{ext}"
        bad.write_text("Some text", encoding="utf-8")
        with pytest.raises(ValidationError, match="Unsupported file format"):
            validate_and_read_book(bad)


def test_txt_passthrough_and_missing_file(tmp_path: Path) -> None:
    txt = tmp_path / "plain.txt"
    txt.write_text("Звичайний текст, із пунктуацією: так — працює!", encoding="utf-8")
    res = validate_and_read_book(txt)
    assert res.encoding == "utf-8"
    assert res.text == "Звичайний текст, із пунктуацією: так — працює!"

    with pytest.raises(ValidationError, match="not found"):
        validate_and_read_book(tmp_path / "absent.fb2")


def test_markdown_strips_syntax_and_keeps_punctuation(tmp_path: Path) -> None:
    md = tmp_path / "notes.md"
    md.write_text(
        "---\n"
        "title: Hidden Frontmatter\n"
        "author: Test\n"
        "---\n\n"
        "# Розділ 1: Початок!\n\n"
        "Це **жирний**, *курсив*, __підкреслений__ та _похилий_ текст, і ~~закреслений~~.\n"
        "Змінна snake_case_name та `inline_code` мають лишитися без бектіків.\n\n"
        "> Цитата: «Привіт, світе!» — сказав він...\n\n"
        "- Перший пункт;\n"
        "1. Другий пункт (важливий).\n"
        "- [x] Виконане завдання.\n\n"
        "Посилання на [офіційний сайт](https://example.com/path?a=1&b=2) і ![картинка](img.png).\n\n"
        "```python\n"
        "def ignored_code():\n"
        "    return 42\n"
        "```\n\n"
        "---\n\n"
        "<!-- hidden comment -->\n"
        "<span class='x'>HTML текст</span>, де все гаразд?\n\n"
        "| Стовпець А | Стовпець Б |\n"
        "| --- | --- |\n"
        "| Значення 1 | Значення 2 |\n\n"
        "[ref]: https://example.org 'Title'\n",
        encoding="utf-8",
    )

    res = validate_and_read_book(md)
    text = res.text

    assert "Hidden Frontmatter" not in text
    assert "ignored_code" not in text
    assert "картинка" not in text
    assert "https://example" not in text
    assert "hidden comment" not in text
    assert "#" not in text
    assert "**" not in text
    assert "~~" not in text
    assert "`" not in text
    assert "<span" not in text
    assert "|" not in text

    assert "Розділ 1: Початок!" in text
    assert "Це жирний, курсив, підкреслений та похилий текст, і закреслений." in text
    assert "snake_case_name та inline_code" in text
    assert "Цитата: «Привіт, світе!» — сказав він..." in text
    assert "Перший пункт;" in text
    assert "Другий пункт (важливий)." in text
    assert "Посилання на офіційний сайт і ." in text or "Посилання на офіційний сайт і." in text
    assert "HTML текст, де все гаразд?" in text
    assert "Значення 1" in text and "Значення 2" in text


def test_markdown_only_code_or_images_raises_validation_error(tmp_path: Path) -> None:
    md = tmp_path / "empty_prose.md"
    md.write_text(
        "```bash\necho hello\n```\n\n![img](a.png)\n\n---\n",
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match="no speakable text"):
        validate_and_read_book(md)


def test_fb2_extracts_body_ignores_metadata_binary_notes_and_markers(tmp_path: Path) -> None:
    fb2 = tmp_path / "novel.fb2"
    xml_content = (
        '<?xml version="1.0" encoding="windows-1251"?>\n'
        '<FictionBook xmlns="http://www.gribuser.ru/xml/fictionbook/2.0" '
        'xmlns:l="http://www.w3.org/1999/xlink">\n'
        "  <description>\n"
        "    <title-info><book-title>Секретна Назва у Метаданих</book-title></title-info>\n"
        "  </description>\n"
        "  <body>\n"
        "    <title><p>Глава перша</p></title>\n"
        "    <epigraph><p>Життя — це рух.</p></epigraph>\n"
        "    <section>\n"
        "      <p>Він зайшов до кімнати<a l:href=\"#n1\" type=\"note\">[1]</a> і спитав: «Хто тут?»</p>\n"
        "      <empty-line/>\n"
        "      <p>* * *</p>\n"
        "      <p>Тиша була <emphasis>глибокою</emphasis>, мов ніч...</p>\n"
        "    </section>\n"
        "  </body>\n"
        '  <body name="notes">\n'
        '    <section id="n1"><p>Примітка 1: не повинна озвучуватися.</p></section>\n'
        "  </body>\n"
        '  <binary id="cover.jpg" content-type="image/jpeg">AQIDBA==</binary>\n'
        "</FictionBook>\n"
    )
    fb2.write_bytes(xml_content.encode("cp1251"))

    res = validate_and_read_book(fb2)
    assert "Секретна Назва у Метаданих" not in res.text
    assert "Примітка 1" not in res.text
    assert "AQIDBA==" not in res.text
    assert "[1]" not in res.text
    assert "* * *" not in res.text
    assert "Глава перша" in res.text
    assert "Життя — це рух." in res.text
    assert "Він зайшов до кімнати і спитав: «Хто тут?»" in res.text
    assert "Тиша була глибокою, мов ніч..." in res.text


def test_fb2_rejects_xxe_and_malformed_xml(tmp_path: Path) -> None:
    xxe = tmp_path / "xxe.fb2"
    xxe.write_text(
        '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>'
        "<FictionBook><body><p>&xxe;</p></body></FictionBook>",
        encoding="utf-8",
    )
    with pytest.raises(ValidationError, match="not valid FB2"):
        validate_and_read_book(xxe)

    broken = tmp_path / "broken.fb2"
    broken.write_text("<FictionBook><body><p>Unclosed", encoding="utf-8")
    with pytest.raises(ValidationError, match="not valid FB2"):
        validate_and_read_book(broken)


def test_epub_extracts_spine_order_strips_html_nav_and_noterefs(tmp_path: Path) -> None:
    epub = tmp_path / "book.epub"
    ch2 = (
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">'
        "<head><title>Ignored Head</title><style>p { color: red; }</style></head>"
        "<body>"
        "<script>alert(1);</script>"
        "<h2>Розділ 2</h2>"
        "<p>Другий\u00ad розділ&nbsp;&mdash; фінал!</p>"
        '<aside epub:type="footnote"><p>Примітка внизу сторінки.</p></aside>'
        "</body></html>"
    )
    ch1 = (
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">'
        "<body>"
        "<nav><p>Навігація сайту</p></nav>"
        "<h1>Розділ 1</h1>"
        '<p>Перший абзац &laquo;Книги&raquo;<a epub:type="noteref">[1]</a>.</p>'
        "</body></html>"
    )
    # Intentionally write ch2 before ch1 in ZIP, while spine orders ch1 -> ch2.
    _write_minimal_epub(
        epub,
        chapters=[("ch2", "ch2.xhtml", ch2), ("ch1", "ch1.xhtml", ch1)],
        spine_ids=["ch1", "ch2"],
    )

    res = validate_and_read_book(epub)
    assert "Ignored Head" not in res.text
    assert "color: red" not in res.text
    assert "alert(1)" not in res.text
    assert "Table of Contents" not in res.text
    assert "Навігація сайту" not in res.text
    assert "Примітка внизу сторінки" not in res.text
    assert "[1]" not in res.text
    assert "\u00ad" not in res.text

    pos1 = res.text.index("Розділ 1")
    pos2 = res.text.index("Розділ 2")
    assert pos1 < pos2
    assert "Перший абзац «Книги»." in res.text
    assert "Другий розділ — фінал!" in res.text


def test_epub_rejects_corrupt_missing_container_and_zip_slip(tmp_path: Path) -> None:
    corrupt = tmp_path / "corrupt.epub"
    corrupt.write_bytes(b"not a zip archive")
    with pytest.raises(ValidationError, match="not valid EPUB"):
        validate_and_read_book(corrupt)

    no_container = tmp_path / "no_container.epub"
    with zipfile.ZipFile(no_container, "w") as zf:
        zf.writestr("mimetype", "application/epub+zip")
    with pytest.raises(ValidationError, match="container.xml"):
        validate_and_read_book(no_container)

    zip_slip = tmp_path / "slip.epub"
    _write_minimal_epub(
        zip_slip,
        chapters=[("ch1", "../outside.xhtml", "<html><body><p>Hack</p></body></html>")],
        spine_ids=["ch1"],
    )
    with pytest.raises(ValidationError, match="not valid EPUB"):
        validate_and_read_book(zip_slip)


def test_import_use_case_chunks_fb2_epub_and_md_cleanly(tmp_path: Path) -> None:
    import_uc = ImportTxtUseCase(validate_and_read_book)

    md_file = tmp_path / "story.md"
    md_file.write_text(
        "# Title\n\n" + ("Це перше речення з нормальною пунктуацією! " * 8),
        encoding="utf-8",
    )
    imported_md = import_uc.execute(md_file)
    assert imported_md.source_name == "story.md"
    assert len(imported_md.chunks) >= 1
    assert all("#" not in c.text for c in imported_md.chunks)

    fb2_file = tmp_path / "story.fb2"
    fb2_file.write_text(
        '<?xml version="1.0" encoding="utf-8"?>'
        "<FictionBook><body><p>"
        + ("Речення з формату книги FB2, перевірка чанкінгу. " * 6)
        + "</p></body></FictionBook>",
        encoding="utf-8",
    )
    imported_fb2 = import_uc.execute(fb2_file)
    assert imported_fb2.source_name == "story.fb2"
    assert len(imported_fb2.chunks) >= 1

    epub_file = tmp_path / "story.epub"
    _write_minimal_epub(
        epub_file,
        chapters=[
            (
                "ch1",
                "ch1.xhtml",
                "<html><body><p>"
                + ("Текст розділу EPUB із правильними паузами та пунктуацією. " * 6)
                + "</p></body></html>",
            )
        ],
        spine_ids=["ch1"],
    )
    imported_epub = import_uc.execute(epub_file)
    assert imported_epub.source_name == "story.epub"
    assert len(imported_epub.chunks) >= 1
