"""Lightweight Markdown parsing helpers for SkellyCAD Product Guides (stdlib only)."""
from __future__ import annotations

import html
import re


def inline_md(text: str) -> str:
    """Convert inline **bold**, *italic*, `code`, [label](url), and bare URLs to safe HTML."""
    s = html.escape(text.strip())
    code_slots: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        code_slots.append(f'<span class="mono">{m.group(1)}</span>')
        return f"\x00CODE{len(code_slots) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _stash_code, s)
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener">\1</a>',
        s,
    )
    s = re.sub(
        r'(?<!href=")(https?://[^\s<]+)',
        r'<a href="\1" class="mono" target="_blank" rel="noopener">\1</a>',
        s,
    )
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)

    for idx, snippet in enumerate(code_slots):
        s = s.replace(f"\x00CODE{idx}\x00", snippet)
    return s


def parse_table(lines: list[str]) -> list[list[str]]:
    """Parse a Markdown pipe table, returning data rows (header and separator stripped)."""
    rows: list[list[str]] = []
    for line in lines:
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows[1:] if len(rows) > 1 else []


def parse_bullets(lines: list[str]) -> list[str]:
    """Extract top-level `- ` bullet strings from a section."""
    return [line.strip()[2:].strip() for line in lines if line.strip().startswith("- ")]


def parse_kv_bullets(lines: list[str]) -> dict[str, str]:
    """Extract `- **Key:** Value` bullets into a dictionary."""
    out: dict[str, str] = {}
    for item in parse_bullets(lines):
        m = re.match(r"^\*\*([^*]+):\*\*\s*(.+)$", item)
        if m:
            out[m.group(1).strip()] = m.group(2).strip().strip("`")
    return out


def parse_sections_and_meta(
    md_text: str,
    *,
    default_title: str = "FreeMoCap Product Guide",
    meta_keys: tuple[str, ...] = (
        "Eyebrow",
        "Doc Type",
        "Units",
        "Page 2 Title",
        "Page 3 Title",
        "Selection Status",
    ),
) -> tuple[str, dict[str, str], str, dict[str, list[str]]]:
    """Parse H1 title, leading blockquote metadata, lead paragraph, and H2 sections."""
    lines = md_text.splitlines()
    title = default_title
    meta: dict[str, str] = {}
    lead_lines: list[str] = []
    sections: dict[str, list[str]] = {}
    current_h2: str | None = None

    for line in lines:
        if line.startswith("# ") and current_h2 is None:
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            current_h2 = line[3:].strip()
            sections[current_h2] = []
            continue
        if current_h2 is None:
            s = line.strip()
            m_meta = re.match(r"^>\s*\*\*([^*]+):\*\*\s*(.+)$", s)
            if m_meta:
                k, v = m_meta.group(1).strip(), m_meta.group(2).strip()
                if k in meta_keys:
                    meta[k] = v
                continue
            if s.startswith(">") or not s:
                continue
            lead_lines.append(s)
        else:
            sections[current_h2].append(line)

    return title, meta, " ".join(lead_lines), sections


def parse_figures(fig_lines: list[str]) -> dict[str, dict[str, str]]:
    """Parse `### Fig. N — Heading` subsections and their `- **Key:** value` metadata."""
    figs: dict[str, dict[str, str]] = {}
    cur_fig: str | None = None
    fig_buf: dict[str, list[str]] = {}
    for line in fig_lines:
        if line.startswith("### "):
            heading = line[4:].strip()
            m = re.match(r"^(Fig\.\s*\d+)\s*[—–-]\s*(.+)$", heading)
            cur_fig = m.group(1).replace(" ", "") if m else heading
            fig_buf[cur_fig] = []
            figs[cur_fig] = {"heading": m.group(2).strip() if m else heading}
        elif cur_fig is not None:
            fig_buf[cur_fig].append(line)
    for k, buf in fig_buf.items():
        figs[k].update(parse_kv_bullets(buf))
    return figs


def extract_bom_note(bom_lines: list[str]) -> str:
    """Return the trailing `*Note:* ...` line inside an Included STL Files section."""
    note = ""
    for line in bom_lines:
        s = line.strip()
        if s.startswith("*Note:*"):
            note = s[len("*Note:*"):].strip()
    return note
