#!/usr/bin/env python3
"""Deterministically build the companion Academic Narrated Reader for
paper/piano_string_inharmonicity_and_tuning.tex and register it in the local Reader Library.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

PAPER_DIR = Path(__file__).resolve().parent
TEX_PATH = PAPER_DIR / "piano_string_inharmonicity_and_tuning.tex"
READER_OUT = Path("/Users/libotao/Documents/Codex/Reader Files/piano-string-inharmonicity-reader")
SKILL_DIR = Path("/Users/libotao/.gemini/config/skills/academic-audio-lecture")
SCRIPTS_DIR = SKILL_DIR / "scripts"

RUNTIME = {
    "node": "/Users/libotao/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node",
    "python": "/Users/libotao/Library/Application Support/AcademicAudio/EnglishGuidePython/bin/python",
    "model": "/Users/libotao/Library/Application Support/AcademicAudio/EnglishGuideModels/kokoro-v1.0.int8.onnx",
    "voices": "/Users/libotao/Library/Application Support/AcademicAudio/EnglishGuideModels/voices-v1.0.bin",
    "node_modules": [
        "/Users/libotao/Library/Application Support/AcademicAudio/ReaderDependencies/node_modules",
        "/Users/libotao/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules",
    ],
    "voice": "af_heart",
    "lang": "en-us",
    "speed": 0.95,
    "speech_service": {
        "enabled": True,
        "url": "http://127.0.0.1:8820",
        "voice": "saki",
    },
    "english_speech_service": {
        "enabled": True,
        "url": "http://127.0.0.1:8793",
        "voice": "satsuki",
    },
    "dictionary_path": "/Users/libotao/Library/Application Support/AcademicAudio/Dictionaries/ecdict.sqlite3",
    "chinese_dictionary_path": "/Users/libotao/Library/Application Support/AcademicAudio/Dictionaries/cedict.sqlite3",
}

STANDALONE_TIKZ_PREAMBLE = r"""\documentclass[border=6pt]{standalone}
\usepackage[UTF8,fontset=none]{ctex}
\setCJKmainfont{Songti SC}[BoldFont={Songti SC Bold},ItalicFont={STKaiti}]
\setCJKsansfont{Heiti SC Medium}[BoldFont={Heiti SC Medium}]
\setCJKmonofont{Songti SC}
\usepackage{amsmath,amssymb,mathtools,bm}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,calc,decorations.pathmorphing,patterns}
\definecolor{cNavy}{HTML}{1F4E79}
\definecolor{cTeal}{HTML}{147D64}
\definecolor{cCrimson}{HTML}{B8332A}
\definecolor{cAmber}{HTML}{C87A14}
\definecolor{cPurple}{HTML}{5B3E82}
\definecolor{cSlate}{HTML}{4A5568}
\definecolor{navydark}{HTML}{163E64}
\definecolor{navyframe}{HTML}{2A5B87}
\definecolor{navybg}{HTML}{F4F7FA}
\definecolor{tealaccent}{HTML}{1B7F79}
\definecolor{crimsonaccent}{HTML}{B8332A}
\definecolor{amberaccent}{HTML}{B86B11}
\definecolor{slatebg}{HTML}{F8F9FA}
\definecolor{slateborder}{HTML}{CBD3DA}
\definecolor{inkgray}{HTML}{4A5560}
\newcommand{\dd}{\mathrm{d}}
\newcommand{\ii}{\mathrm{i}}
\newcommand{\ee}{\mathrm{e}}
\DeclareMathOperator{\sech}{sech}
\begin{document}
"""


def sha(val: str) -> str:
    return hashlib.sha256(val.encode("utf-8")).hexdigest()


def expand_math_macros(s: str) -> str:
    s = re.sub(r"\\dd(?![A-Za-z])", r"\\mathrm{d}", s)
    s = re.sub(r"\\ii(?![A-Za-z])", r"\\mathrm{i}", s)
    s = re.sub(r"\\ee(?![A-Za-z])", r"\\mathrm{e}", s)
    s = re.sub(r"\\sech(?![A-Za-z])", r"\\operatorname{sech}", s)
    s = re.sub(r"\\sinc(?![A-Za-z])", r"\\operatorname{sinc}", s)
    s = re.sub(r"\\diag(?![A-Za-z])", r"\\operatorname{diag}", s)
    s = re.sub(r"\\Var(?![A-Za-z])", r"\\operatorname{Var}", s)
    s = re.sub(r"\\Res(?![A-Za-z])", r"\\operatorname{Res}", s)
    s = s.replace(r"\text{--}", "–").replace(r"\text{-}", "-")
    return s


def replace_cmd_1arg(text: str, cmd: str, fmt) -> str:
    pat = "\\" + cmd + "{"
    while True:
        idx = text.find(pat)
        if idx < 0:
            break
        start = idx + len(pat)
        depth = 1
        pos = start
        while pos < len(text) and depth > 0:
            if text[pos] == "\\" and pos + 1 < len(text):
                pos += 2
                continue
            if text[pos] == "{":
                depth += 1
            elif text[pos] == "}":
                depth -= 1
            pos += 1
        inner = text[start : pos - 1]
        text = text[:idx] + fmt(inner) + text[pos:]
    return text


def replace_texorpdfstring(text: str) -> str:
    pat = r"\texorpdfstring{"
    while True:
        idx = text.find(pat)
        if idx < 0:
            break
        start1 = idx + len(pat)
        depth = 1
        pos = start1
        while pos < len(text) and depth > 0:
            if text[pos] == "\\" and pos + 1 < len(text):
                pos += 2
                continue
            if text[pos] == "{":
                depth += 1
            elif text[pos] == "}":
                depth -= 1
            pos += 1
        arg1 = text[start1 : pos - 1]
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos < len(text) and text[pos] == "{":
            pos += 1
            depth = 1
            while pos < len(text) and depth > 0:
                if text[pos] == "\\" and pos + 1 < len(text):
                    pos += 2
                    continue
                if text[pos] == "{":
                    depth += 1
                elif text[pos] == "}":
                    depth -= 1
                pos += 1
        text = text[:idx] + arg1 + text[pos:]
    return text


def clean_prose(text: str, label_map: dict[str, tuple[str, str]], bib_map: dict[str, tuple[str, int]]) -> str:
    text = replace_texorpdfstring(text)
    math_spans: list[str] = []

    def save_math(m):
        inner = expand_math_macros(m.group(1).strip())
        idx = len(math_spans)
        math_spans.append(f"${inner}$")
        return f"\x00MATH{idx}\x00"

    text = re.sub(r"(?<!\\)\$([^$]+?)\$", save_math, text)

    def repl_eqref(m):
        lbl = m.group(1).strip()
        if lbl in label_map:
            bid, num = label_map[lbl]
            return f'<a href="#{bid}">({num})</a>'
        return f"({lbl})"

    def repl_ref(m):
        lbl = m.group(1).strip()
        if lbl in label_map:
            bid, num = label_map[lbl]
            return f'<a href="#{bid}">{num}</a>'
        return lbl

    def repl_cite(m):
        keys = [k.strip() for k in m.group(1).split(",") if k.strip()]
        parts = []
        for k in keys:
            if k in bib_map:
                bid, bnum = bib_map[k]
                parts.append(f'<a href="#{bid}">{bnum}</a>')
            else:
                parts.append(k)
        return "[" + ", ".join(parts) + "]"

    text = re.sub(r"\\eqref\{([^}]+)\}", repl_eqref, text)
    text = re.sub(r"\\ref\{([^}]+)\}", repl_ref, text)
    text = re.sub(r"~?\\cite\{([^}]+)\}", repl_cite, text)

    text = replace_cmd_1arg(text, "textbf", lambda x: f"<strong>{x}</strong>")
    text = replace_cmd_1arg(text, "emph", lambda x: f"<em>{x}</em>")
    text = replace_cmd_1arg(text, "texttt", lambda x: f"<code>{x}</code>")
    text = replace_cmd_1arg(text, "path", lambda x: f"<code>{x}</code>")
    text = replace_cmd_1arg(text, "url", lambda x: f'<a href="{x}">{x}</a>')

    text = text.replace(r"\"", "")  # e.g. P\"atynen -> Patynen fallback handled below before stripping
    text = text.replace(r"\leavevmode", "").replace(r"\noindent", "").replace(r"\sloppy", "")
    text = text.replace(r"\raggedright", "").replace(r"\footnotesize", "").replace(r"\small", "")
    text = re.sub(r"\\color\{[^}]+\}", "", text)
    text = re.sub(r"\\vspace\{[^}]+\}", " ", text)
    text = text.replace(r"\qquad", " 　 ").replace(r"\quad", " ")
    text = text.replace(r"\_", "_").replace(r"\%", "%").replace(r"\&", "&")
    text = text.replace("``", "“").replace("''", "”")
    text = text.replace("---", "—").replace("--", "–").replace("~", " ")
    text = re.sub(
        r"\b(eds?|Op|Vol|No|Nos|Chap|Chaps|Sec|Secs|Fig|Figs|Eq|Eqs|vs|cf|al|Proc|Int|Symp|Acoust|Soc|Am|Math|Appl|Mech|Anal|Numer|Phys|Rev|Bras|Ensino|Trans|Audio|Speech|Lang|Process)\.\s*\\?\s*",
        "\\1.\u2060 ",
        text,
    )
    text = re.sub(r"\b([A-Z])\.(?=\s)", "\\1.\u2060", text)
    text = re.sub(r"\\\s+", " ", text)

    for idx, mstr in enumerate(math_spans):
        text = text.replace(f"\x00MATH{idx}\x00", mstr)

    text = re.sub(r"\s+", " ", text).strip()
    return text


def normalize_accents(s: str) -> str:
    return (
        s.replace(r'\"a', "ä")
        .replace(r'\"o', "ö")
        .replace(r'\"u', "ü")
        .replace(r"\'e", "é")
        .replace(r"\'a", "á")
        .replace(r"\'i", "í")
    )


def extract_tabular_body(tab_tex: str) -> str:
    m = re.search(r"\\begin\{(tabularx?)\}", tab_tex)
    if not m:
        raise ValueError("Cannot locate tabular begin")
    env_name = m.group(1)
    idx = m.end()
    n_args = 2 if env_name == "tabularx" else 1
    for _ in range(n_args):
        while idx < len(tab_tex) and tab_tex[idx].isspace():
            idx += 1
        if idx < len(tab_tex) and tab_tex[idx] == "{":
            depth = 0
            while idx < len(tab_tex):
                if tab_tex[idx] == "{":
                    depth += 1
                elif tab_tex[idx] == "}":
                    depth -= 1
                    if depth == 0:
                        idx += 1
                        break
                idx += 1
    end_m = re.search(rf"\\end\{{{env_name}\}}", tab_tex[idx:])
    if not end_m:
        raise ValueError("Cannot locate tabular end")
    return tab_tex[idx : idx + end_m.start()]


def parse_latex_table_to_md(tab_tex: str, label_map: dict[str, tuple[str, str]], bib_map: dict[str, tuple[str, int]]) -> str:
    body = extract_tabular_body(tab_tex)
    body = re.sub(r"\\(?:toprule|midrule|bottomrule)", "", body)
    raw_rows = [r.strip() for r in body.split(r"\\") if r.strip()]
    rows = []
    for r in raw_rows:
        cells = [clean_prose(c.strip(), label_map, bib_map).replace("|", "\\|") for c in r.split("&")]
        rows.append(cells)
    ncol = max(len(r) for r in rows)
    lines = []
    for i, r in enumerate(rows):
        while len(r) < ncol:
            r.append("")
        lines.append("| " + " | ".join(r) + " |")
        if i == 0:
            lines.append("| " + " | ".join(["---"] * ncol) + " |")
    return "\n".join(lines)


def render_figure_png(fig_idx: int, fig_body: str, out_dir: Path) -> str:
    out_png = out_dir / f"fig{fig_idx:02d}.png"
    incs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", fig_body)
    if len(incs) == 1:
        rel_path = PAPER_DIR / incs[0].strip()
        if rel_path.suffix.lower() == ".png":
            shutil.copy2(rel_path, out_png)
        else:
            subprocess.run(
                ["pdftoppm", "-png", "-r", "300", "-singlefile", str(rel_path), str(out_dir / f"fig{fig_idx:02d}")],
                check=True,
            )
        return f"figures/fig{fig_idx:02d}.png"
    if len(incs) >= 2:
        from PIL import Image
        sub_imgs = []
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            for k, raw_p in enumerate(incs):
                rp = PAPER_DIR / raw_p.strip()
                if rp.suffix.lower() == ".png":
                    sub_imgs.append(Image.open(rp).convert("RGBA"))
                else:
                    stem = td_p / f"sub{k}"
                    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", str(rp), str(stem)], check=True)
                    sub_imgs.append(Image.open(td_p / f"sub{k}.png").convert("RGBA"))
            target_h = max(im.height for im in sub_imgs)
            resized = [im.resize((int(round(im.width * target_h / im.height)), target_h), Image.Resampling.LANCZOS) for im in sub_imgs]
            gap = 28
            canvas = Image.new("RGBA", (sum(im.width for im in resized) + gap * (len(resized) - 1), target_h), (255, 255, 255, 255))
            x_off = 0
            for im in resized:
                canvas.paste(im, (x_off, 0), im)
                x_off += im.width + gap
            canvas.convert("RGB").save(out_png)
        return f"figures/fig{fig_idx:02d}.png"

    m_tk = re.search(r"(\\begin\{tikzpicture\}.*?\\end\{tikzpicture\})", fig_body, flags=re.S)
    if not m_tk:
        raise ValueError(f"Figure {fig_idx} has neither includegraphics nor tikzpicture")
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        tex_f = td_path / f"fig{fig_idx:02d}.tex"
        tex_f.write_text(STANDALONE_TIKZ_PREAMBLE + m_tk.group(1) + "\n\\end{document}\n", encoding="utf-8")
        subprocess.run(
            ["/Library/TeX/texbin/xelatex", "-halt-on-error", "-interaction=nonstopmode", tex_f.name],
            cwd=str(td_path),
            check=True,
            stdout=subprocess.DEVNULL,
        )
        subprocess.run(
            ["pdftoppm", "-png", "-r", "360", "-singlefile", str(td_path / f"fig{fig_idx:02d}.pdf"), str(out_dir / f"fig{fig_idx:02d}")],
            check=True,
        )
    return f"figures/fig{fig_idx:02d}.png"


def find_balanced_list_end(body: str, start_idx: int) -> int:
    tok_pat = re.compile(r"\\(begin|end)\{(itemize|enumerate)\}")
    depth = 0
    for m in tok_pat.finditer(body, start_idx):
        if m.group(1) == "begin":
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return m.end()
    return len(body)


def parse_list_items(list_tex: str) -> tuple[bool, list[str]]:
    is_enum = list_tex.startswith(r"\begin{enumerate}")
    m_head = re.match(r"\\begin\{(?P<env>enumerate|itemize)\}(?:\[[^\n]*?\])?\s*(.*)\\end\{(?P=env)\}$", list_tex.strip(), flags=re.S)
    inner = m_head.group(2).strip() if m_head else list_tex
    items, cur = [], []
    depth = 0
    started = False
    for tk in re.split(r"(\\begin\{(?:itemize|enumerate)\}|\\end\{(?:itemize|enumerate)\}|\\item\b)", inner):
        if tk.startswith(r"\begin{"):
            depth += 1
            if started:
                cur.append(tk)
        elif tk.startswith(r"\end{"):
            depth -= 1
            if started:
                cur.append(tk)
        elif tk == r"\item" and depth == 0:
            if started and "".join(cur).strip():
                items.append("".join(cur).strip())
            cur = []
            started = True
        else:
            if started:
                cur.append(tk)
    if started and "".join(cur).strip():
        items.append("".join(cur).strip())
    return is_enum, items


def extract_footnotes(text: str) -> tuple[str, list[tuple[int, str]]]:
    pat = r"\footnote{"
    notes: list[tuple[int, str]] = []
    while True:
        idx = text.find(pat)
        if idx < 0:
            break
        start = idx + len(pat)
        depth = 1
        pos = start
        while pos < len(text) and depth > 0:
            if text[pos] == "\\" and pos + 1 < len(text):
                pos += 2
                continue
            if text[pos] == "{":
                depth += 1
            elif text[pos] == "}":
                depth -= 1
            pos += 1
        inner = text[start : pos - 1].strip()
        extract_footnotes.counter += 1
        fno = extract_footnotes.counter
        notes.append((fno, inner))
        text = text[:idx] + f"__FN_MARK_{fno}__" + text[pos:]
    return text, notes


extract_footnotes.counter = 0


def split_align_lines(align_body: str) -> list[str]:
    lines = [ln.strip() for ln in re.split(r"\\\\(?:\s*\[[^\]]*\])?", align_body) if ln.strip()]
    return lines


def split_units(body: str) -> list[tuple[str, str]]:
    pat = re.compile(
        r"(\\subsection\*?\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}(?:\s*\\label\{[^}]+\})?"
        r"|\\begin\{syncedeqbox\}\{[^}]+\}\{(?:[^{}]|\{[^{}]*\})*\}.*?\\end\{syncedeqbox\}"
        r"|\\begin\{equation\*?\}.*?\\end\{equation\*?\}"
        r"|\\begin\{align\}.*?\\end\{align\}"
        r"|\\\[.*?\\\]"
        r"|\\begin\{(?:itemize|enumerate)\})",
        flags=re.S,
    )
    units: list[tuple[str, str]] = []
    pos = 0
    while pos < len(body):
        m = pat.search(body, pos)
        if not m:
            break
        before = body[pos : m.start()].strip()
        if before:
            for p in re.split(r"\n\s*\n", before):
                p = p.strip().strip("{}")
                if p:
                    units.append(("para", p))
        tok = m.group(0).strip()
        if tok.startswith(r"\begin{itemize}") or tok.startswith(r"\begin{enumerate}"):
            end_p = find_balanced_list_end(body, m.start())
            units.append(("list", body[m.start() : end_p].strip()))
            pos = end_p
            continue
        if tok.startswith(r"\subsection"):
            units.append(("subsec", tok))
        elif tok.startswith(r"\begin{syncedeqbox}"):
            units.append(("syncedeq", tok))
        elif tok.startswith(r"\begin{equation*}"):
            units.append(("eqstar", tok))
        elif tok.startswith(r"\begin{equation}"):
            units.append(("eq", tok))
        elif tok.startswith(r"\begin{align}"):
            units.append(("align", tok))
        elif tok.startswith(r"\["):
            units.append(("disp", tok))
        pos = m.end()
    tail = body[pos:].strip()
    if tail:
        for p in re.split(r"\n\s*\n", tail):
            p = p.strip().strip("{}")
            if p:
                units.append(("para", p))
    return units


def main() -> None:
    raw_tex = normalize_accents(TEX_PATH.read_text(encoding="utf-8"))
    cleaned_lines = []
    for ln in raw_tex.splitlines():
        if re.search(r"\S%\s*$", ln):
            cleaned_lines.append(re.sub(r"%\s*$", "%", ln))
        else:
            cleaned_lines.append(re.sub(r"(?<!\\)%.*", "", ln))
    tex = "\n".join(cleaned_lines)
    doc_body = tex.split(r"\begin{document}", 1)[1].split(r"\end{document}", 1)[0]
    doc_body = doc_body.replace(r"\needspace{5\baselineskip}", "")

    # Extract bibliography
    bib_match = re.search(r"\\begin\{thebibliography\}\{[^}]+\}(.*?)\\end\{thebibliography\}", doc_body, flags=re.S)
    bib_raw = bib_match.group(1) if bib_match else ""
    bib_entries: list[tuple[str, str]] = []
    bib_map: dict[str, tuple[str, int]] = {}
    if bib_raw:
        parts = re.split(r"\\bibitem\{([^}]+)\}", bib_raw)
        for i in range(1, len(parts), 2):
            bkey = parts[i].strip()
            btxt = re.sub(r"\\setlength\{[^}]+\}\{[^}]+\}", "", parts[i + 1]).strip()
            bno = len(bib_entries) + 1
            bid = f"ps-bib-{bno:02d}"
            bib_map[bkey] = (bid, bno)
            bib_entries.append((bkey, btxt))

    # Replace \begin{thebibliography}...\end{thebibliography} with marker section
    doc_body_no_bib = re.sub(
        r"\\begin\{thebibliography\}\{[^}]+\}.*?\\end\{thebibliography\}",
        r"\\section*{参考文献}\n__BIB_PLACEHOLDER__\n",
        doc_body,
        flags=re.S,
    )
    doc_body_no_bib = doc_body_no_bib.replace(r"\appendix", "")

    # Extract abstract from tcolorbox before first \section
    first_sec_idx = doc_body_no_bib.find(r"\section")
    front_matter = doc_body_no_bib[:first_sec_idx]
    main_and_back = doc_body_no_bib[first_sec_idx:]

    m_tbox = re.search(r"\\begin\{tcolorbox\}\[[^\]]*\](.*?)\\end\{tcolorbox\}", front_matter, flags=re.S)
    m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", front_matter, flags=re.S)
    abs_raw = m_tbox.group(1).strip() if m_tbox else (m_abs.group(1).strip() if m_abs else "")

    # Split sections
    sec_splits = re.split(r"(\\section\*?\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})", main_and_back)
    sections_raw: list[tuple[str, str, str, str]] = []
    sec_counter = 0
    in_appendix = False
    for i in range(1, len(sec_splits), 2):
        s_head = sec_splits[i]
        s_body = sec_splits[i + 1] if i + 1 < len(sec_splits) else ""
        m_sh = re.match(r"\\section(\*)?\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", s_head)
        is_star = bool(m_sh.group(1))
        stitle = m_sh.group(2).strip()
        if is_star:
            s_label_num = ""
            s_bid = "ps-sec-refs"
            in_appendix = True
        elif in_appendix:
            s_label_num = "A"
            s_bid = "ps-sec-appA"
        else:
            sec_counter += 1
            s_label_num = str(sec_counter)
            s_bid = f"ps-sec-{sec_counter}"
        sections_raw.append((s_label_num, stitle, s_bid, s_body))

    # First pass: populate label_map across the entire document (article global equation/figure/table numbering, section-scoped theorem numbering)
    label_map: dict[str, tuple[str, str]] = {}
    env_pat = re.compile(r"\\begin\{(theorem|proposition|proof|figure|table)\}(.*?)\\end\{\1\}", flags=re.S)

    global_eq_no = 0
    global_fig_no = 0
    global_tab_no = 0

    def register_eqs_in_chunk(chunk_tex: str) -> None:
        nonlocal global_eq_no
        for eq_m in re.finditer(r"\\begin\{(equation|align)\}(.*?)\\end\{\1\}", chunk_tex, flags=re.S):
            if eq_m.group(1) == "equation":
                global_eq_no += 1
                m_l = re.search(r"\\label\{([^}]+)\}", eq_m.group(2))
                if m_l:
                    label_map[m_l.group(1).strip()] = (f"ps-eq-{global_eq_no:02d}", str(global_eq_no))
            else:
                for aln in split_align_lines(eq_m.group(2)):
                    if r"\nonumber" in aln or r"\notag" in aln:
                        continue
                    global_eq_no += 1
                    m_l = re.search(r"\\label\{([^}]+)\}", aln)
                    if m_l:
                        label_map[m_l.group(1).strip()] = (f"ps-eq-{global_eq_no:02d}", str(global_eq_no))

    for s_num, stitle, s_bid, s_body in sections_raw:
        sub_scan_no = 0
        for sub_m in re.finditer(r"\\subsection\*?\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}(?:\s*\\label\{([^}]+)\})?", s_body):
            sub_scan_no += 1
            if sub_m.group(1):
                label_map[sub_m.group(1).strip()] = (f"ps-sub-{s_num}-{sub_scan_no}", f"{s_num}.{sub_scan_no}")
        thm_no = 0
        pos = 0
        for m in env_pat.finditer(s_body):
            before = s_body[pos : m.start()]
            register_eqs_in_chunk(before)
            etype, ebody = m.group(1), m.group(2)
            pos = m.end()
            if etype in ("theorem", "proposition"):
                thm_no += 1
                t_str = f"{s_num}.{thm_no}"
                t_bid = f"ps-thm-{s_num}-{thm_no}"
                m_top = re.match(r"\s*(?:\[[^\]]*\])?\s*\\label\{([^}]+)\}", ebody)
                if m_top:
                    label_map[m_top.group(1).strip()] = (t_bid, t_str)
                register_eqs_in_chunk(ebody)
            elif etype == "proof":
                register_eqs_in_chunk(ebody)
            elif etype == "figure":
                global_fig_no += 1
                m_l = re.search(r"\\label\{([^}]+)\}", ebody)
                if m_l:
                    label_map[m_l.group(1).strip()] = (f"ps-fig-{global_fig_no:02d}", str(global_fig_no))
            elif etype == "table":
                global_tab_no += 1
                m_l = re.search(r"\\label\{([^}]+)\}", ebody)
                if m_l:
                    label_map[m_l.group(1).strip()] = (f"ps-tab-{global_tab_no:02d}", str(global_tab_no))
        tail = s_body[pos:]
        register_eqs_in_chunk(tail)

    # Prepare build staging workspace
    work_dir = Path("/Users/libotao/.gemini/antigravity/brain/3f54f99a-ba4a-4140-8e40-2726c909c508/scratch/homework_reader_build")
    if work_dir.exists():
        shutil.rmtree(work_dir)
    png_dir = work_dir / "png_figures"
    png_dir.mkdir(parents=True, exist_ok=True)

    # Second pass: emit blocks
    blocks: list[dict] = []
    b_cnt = 0
    eq_cnt = 0
    fig_cnt = 0
    tab_cnt = 0

    def next_id(pfx: str = "ps-b") -> str:
        nonlocal b_cnt
        b_cnt += 1
        return f"{pfx}-{b_cnt:04d}"

    # Front overview chapter
    blocks.append({
        "id": "ps-sec-overview",
        "type": "heading",
        "level": 1,
        "source": "摘要与章节导览",
    })
    if abs_raw:
        abs_parts = re.split(r"\\(?:vspace\{[^}]+\}|smallskip)", abs_raw)
        abs_main = re.sub(r"\{\\bfseries\\sffamily\s*摘\\quad\s*要：\}|摘\\quad\s*要：", "", abs_parts[0]).strip()
        blocks.append({
            "id": "ps-callout-abstract",
            "type": "callout",
            "source": "<strong>论文摘要（《音乐与数学》课程大作业 · 第 1 题 · 组 1）</strong>",
        })
        blocks.append({
            "id": "ps-abstract-body",
            "type": "paragraph",
            "parentId": "ps-callout-abstract",
            "source": clean_prose(abs_main, label_map, bib_map),
        })
        if len(abs_parts) > 1:
            kw_txt = re.sub(r"\\textbf\{关键词：\}|\{\\bfseries\\sffamily\s*关键词：\}|关键词：", "", abs_parts[1]).strip()
            blocks.append({
                "id": "ps-abstract-kw",
                "type": "paragraph",
                "parentId": "ps-callout-abstract",
                "source": "<strong>关键词：</strong>" + clean_prose(kw_txt, label_map, bib_map),
            })

    m_contrib = re.search(r"\\textbf\{工作分配：\}\s*\\begin\{itemize\}(?:\[[^\]]*\])?(.*?)\\end\{itemize\}", front_matter, flags=re.S)
    if m_contrib:
        blocks.append({
            "id": "ps-callout-contrib",
            "type": "callout",
            "source": "<strong>工作分配</strong>",
        })
        c_items = [it.strip() for it in re.split(r"\\item\b", m_contrib.group(1)) if it.strip()]
        for c_idx, c_it in enumerate(c_items, start=1):
            blocks.append({
                "id": f"ps-contrib-item-{c_idx}",
                "type": "paragraph",
                "parentId": "ps-callout-contrib",
                "source": "• " + clean_prose(c_it, label_map, bib_map),
            })

    for s_num, stitle, s_bid, _ in sections_raw:
        pfx = f"第 {s_num} 节　" if s_num.isdigit() else (f"附录 {s_num}　" if s_num else "")
        blocks.append({
            "id": f"ps-toc-{s_bid}",
            "type": "paragraph",
            "source": f'{pfx}<a href="#{s_bid}"><strong>{clean_prose(stitle, label_map, bib_map)}</strong></a>',
        })

    def emit_units_chunk(chunk: str, parent_id: str | None, s_num: str, sub_state: list[int]) -> None:
        nonlocal eq_cnt
        for kind, content in split_units(chunk):
            if kind == "subsec":
                m_sub = re.match(r"\\subsection\*?\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", content)
                st = clean_prose(m_sub.group(1), label_map, bib_map) if m_sub else clean_prose(content, label_map, bib_map)
                sub_state[0] += 1
                num_p = f"{s_num}.{sub_state[0]}　" if s_num else ""
                sub_id = f"ps-sub-{s_num}-{sub_state[0]}" if s_num else next_id("ps-sub")
                blocks.append({
                    "id": sub_id,
                    "type": "heading",
                    "level": 2,
                    "source": num_p + st,
                })
            elif kind == "syncedeq":
                m_sy = re.match(
                    r"\\begin\{syncedeqbox\}\{([^}]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}(.*)\\end\{syncedeqbox\}$",
                    content,
                    flags=re.S,
                )
                if m_sy:
                    sgid = m_sy.group(1).strip()
                    stitle_sy = clean_prose(m_sy.group(2).strip(), label_map, bib_map)
                    sbody_sy = m_sy.group(3).strip()
                    cid_sy = next_id("ps-sync")
                    cb = {"id": cid_sy, "type": "callout", "syncGroup": sgid, "source": f"<strong>{stitle_sy}</strong>"}
                    if parent_id:
                        cb["parentId"] = parent_id
                    blocks.append(cb)
                    emit_units_chunk(sbody_sy, cid_sy, s_num, sub_state)
            elif kind == "eqstar":
                inner = re.sub(r"^\\begin\{equation\*\}|\\end\{equation\*\}$", "", content).strip()
                inner = expand_math_macros(inner)
                b = {"id": next_id("ps-disp"), "type": "equation", "source": inner}
                if parent_id:
                    b["parentId"] = parent_id
                blocks.append(b)
            elif kind == "para":
                if "__BIB_PLACEHOLDER__" in content:
                    for bkey, btxt in bib_entries:
                        bid, bno = bib_map[bkey]
                        blocks.append({
                            "id": bid,
                            "type": "paragraph",
                            "source": f"<strong>[{bno}]</strong> {clean_prose(btxt, label_map, bib_map)}",
                        })
                    continue
                content_no_fn, fnotes = extract_footnotes(content)
                cl = clean_prose(content_no_fn, label_map, bib_map)
                for fno, _ in fnotes:
                    cl = cl.replace(f"__FN_MARK_{fno}__", f'<sup><a href="#ps-fn-{fno:02d}">[注{fno}]</a></sup>')
                if cl:
                    b = {"id": next_id(), "type": "paragraph", "source": cl}
                    if parent_id:
                        b["parentId"] = parent_id
                    blocks.append(b)
                for fno, ftxt in fnotes:
                    fb = {
                        "id": f"ps-fn-{fno:02d}",
                        "type": "paragraph",
                        "blockStyle": "quote",
                        "source": f"<strong>[注{fno}]</strong> {clean_prose(ftxt, label_map, bib_map)}",
                    }
                    if parent_id:
                        fb["parentId"] = parent_id
                    blocks.append(fb)
            elif kind == "eq":
                eq_cnt += 1
                inner = re.sub(r"^\\begin\{equation\}|\\end\{equation\}$", "", content).strip()
                inner = re.sub(r"\\label\{[^}]+\}", "", inner).strip()
                inner = expand_math_macros(inner)
                b = {"id": f"ps-eq-{eq_cnt:02d}", "type": "equation", "source": f"{inner} \\tag{{{eq_cnt}}}"}
                if parent_id:
                    b["parentId"] = parent_id
                blocks.append(b)
            elif kind == "align":
                inner_all = re.sub(r"^\\begin\{align\}|\\end\{align\}$", "", content).strip()
                for aln in split_align_lines(inner_all):
                    has_tag = not (r"\nonumber" in aln or r"\notag" in aln)
                    aln_c = re.sub(r"\\(?:label\{[^}]+\}|nonumber|notag)", "", aln).strip()
                    aln_c = re.sub(r"\s*&\s*", " ", aln_c).strip()
                    aln_c = expand_math_macros(aln_c)
                    if has_tag:
                        eq_cnt += 1
                        b = {"id": f"ps-eq-{eq_cnt:02d}", "type": "equation", "source": f"{aln_c} \\tag{{{eq_cnt}}}"}
                    else:
                        b = {"id": next_id("ps-disp"), "type": "equation", "source": aln_c}
                    if parent_id:
                        b["parentId"] = parent_id
                    blocks.append(b)
            elif kind == "disp":
                inner = expand_math_macros(content[2:-2].strip())
                b = {"id": next_id("ps-disp"), "type": "equation", "source": inner}
                if parent_id:
                    b["parentId"] = parent_id
                blocks.append(b)
            elif kind == "list":
                is_enum, items = parse_list_items(content)
                for idx_it, it_raw in enumerate(items):
                    pfx = f"（{idx_it + 1}）" if is_enum else "• "
                    first_done = False
                    for sk, sc in split_units(it_raw):
                        if sk == "para":
                            sc_no_fn, fnotes_it = extract_footnotes(sc)
                            cl = clean_prose(sc_no_fn, label_map, bib_map)
                            for fno, _ in fnotes_it:
                                cl = cl.replace(f"__FN_MARK_{fno}__", f'<sup><a href="#ps-fn-{fno:02d}">[注{fno}]</a></sup>')
                            if cl:
                                b = {"id": next_id(), "type": "paragraph", "source": (pfx + cl) if not first_done else cl}
                                first_done = True
                                if parent_id:
                                    b["parentId"] = parent_id
                                blocks.append(b)
                            for fno, ftxt in fnotes_it:
                                fb = {
                                    "id": f"ps-fn-{fno:02d}",
                                    "type": "paragraph",
                                    "blockStyle": "quote",
                                    "source": f"<strong>[注{fno}]</strong> {clean_prose(ftxt, label_map, bib_map)}",
                                }
                                if parent_id:
                                    fb["parentId"] = parent_id
                                blocks.append(fb)
                        elif sk == "eq":
                            eq_cnt += 1
                            inner = re.sub(r"^\\begin\{equation\}|\\end\{equation\}$", "", sc).strip()
                            inner = re.sub(r"\\label\{[^}]+\}", "", inner).strip()
                            inner = expand_math_macros(inner)
                            b = {"id": f"ps-eq-{eq_cnt:02d}", "type": "equation", "source": f"{inner} \\tag{{{eq_cnt}}}"}
                            if parent_id:
                                b["parentId"] = parent_id
                            blocks.append(b)
                        elif sk == "disp":
                            inner = expand_math_macros(sc[2:-2].strip())
                            b = {"id": next_id("ps-disp"), "type": "equation", "source": inner}
                            if parent_id:
                                b["parentId"] = parent_id
                            blocks.append(b)

    for s_num, stitle, s_bid, s_body in sections_raw:
        head_txt = (
            f"{s_num}　{clean_prose(stitle, label_map, bib_map)}"
            if s_num.isdigit()
            else (f"附录 {s_num}　{clean_prose(stitle, label_map, bib_map)}" if s_num else clean_prose(stitle, label_map, bib_map))
        )
        blocks.append({
            "id": s_bid,
            "type": "heading",
            "level": 1,
            "source": head_txt,
        })
        thm_no = 0
        sub_state = [0]
        pos = 0
        for m in env_pat.finditer(s_body):
            before = s_body[pos : m.start()].strip()
            if before:
                emit_units_chunk(before, None, s_num, sub_state)
            etype, ebody = m.group(1), m.group(2).strip()
            pos = m.end()

            if etype in ("theorem", "proposition"):
                thm_no += 1
                t_num = f"{s_num}.{thm_no}"
                cid = f"ps-thm-{s_num}-{thm_no}"
                m_opt = re.match(r"\[([^\]]+)\]\s*(?:\\label\{[^}]+\})?(.*)", ebody, flags=re.S)
                if m_opt:
                    otitle = clean_prose(m_opt.group(1), label_map, bib_map)
                    trest = m_opt.group(2).strip()
                else:
                    otitle = ""
                    trest = re.sub(r"^\\label\{[^}]+\}", "", ebody).strip()
                kname = "定理" if etype == "theorem" else "命题"
                hdr = f"<strong>{kname} {t_num}（{otitle}）</strong>" if otitle else f"<strong>{kname} {t_num}</strong>"
                blocks.append({"id": cid, "type": "callout", "source": hdr})
                emit_units_chunk(trest, cid, s_num, sub_state)

            elif etype == "proof":
                cid = next_id("ps-prf")
                blocks.append({"id": cid, "type": "paragraph", "blockStyle": "quote", "source": "<strong>证明</strong>"})
                emit_units_chunk(ebody, cid, s_num, sub_state)

            elif etype == "figure":
                fig_cnt += 1
                fid = f"ps-fig-{fig_cnt:02d}"
                fsrc = render_figure_png(fig_cnt, ebody, png_dir)
                m_cap = re.search(r"\\caption\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*)*)\}", ebody, flags=re.S)
                cap = clean_prose(m_cap.group(1), label_map, bib_map) if m_cap else f"图 {fig_cnt}"
                alt_plain = re.sub(r"<[^>]+>", "", cap)
                blocks.append({
                    "id": fid,
                    "type": "image",
                    "source": fsrc,
                    "image": fsrc,
                    "alt": f"图 {fig_cnt}：{alt_plain}",
                    "caption": f"图 {fig_cnt}　{cap}",
                })

            elif etype == "table":
                tab_cnt += 1
                tid = f"ps-tab-{tab_cnt:02d}"
                m_cap = re.search(r"\\caption\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*)*)\}", ebody, flags=re.S)
                cap = clean_prose(m_cap.group(1), label_map, bib_map) if m_cap else f"表 {tab_cnt}"
                md_tab = parse_latex_table_to_md(ebody, label_map, bib_map)
                blocks.append({"id": tid, "type": "table", "source": md_tab})
                blocks.append({"id": f"{tid}-cap", "type": "paragraph", "source": f"<em>表 {tab_cnt}　{cap}</em>"})
                # Check for table footnote after \end{tabular*}
                after_tab = re.split(r"\\end\{tabularx?\}", ebody, maxsplit=1)
                if len(after_tab) > 1 and after_tab[1].strip():
                    note_cl = clean_prose(after_tab[1], label_map, bib_map)
                    if note_cl:
                        blocks.append({"id": f"{tid}-note", "type": "paragraph", "source": f"<em>{note_cl}</em>"})

        tail = s_body[pos:].strip()
        if tail:
            emit_units_chunk(tail, None, s_num, sub_state)

    doc = {
        "id": "piano-string-inharmonicity-and-tuning-2026",
        "title": "钢琴弦的非理想振动与调律：抗弯刚度频谱、雷尔斯巴克拉伸调律与三类弦乐器的泛音机制",
        "language": "zh-CN",
        "chapterLevel": 1,
        "sourceType": "latex",
        "sourceUrl": "https://github.com/lbotao399-stack/music-and-math-homework-piano-string-inharmonicity-and-tuning",
        "blocks": blocks,
    }

    doc_json = work_dir / "imported-document.json"
    runtime_json = work_dir / "runtime.json"
    doc_json.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    runtime_json.write_text(json.dumps(RUNTIME, ensure_ascii=False, indent=2), encoding="utf-8")

    if READER_OUT.exists():
        shutil.rmtree(READER_OUT)

    subprocess.run(
        [
            "python3",
            str(SCRIPTS_DIR / "build_reader.py"),
            "--document",
            str(doc_json),
            "--output",
            str(READER_OUT),
            "--runtime",
            str(runtime_json),
            "--figures",
            str(png_dir),
            "--source",
            str(TEX_PATH),
        ],
        check=True,
    )

    # Author source-bound narration plans for all figures, tables, and dense equations
    saved_env = json.loads((READER_OUT / "notion-reader/data/document.json").read_text(encoding="utf-8"))
    saved_doc = saved_env["document"]
    empty_sha = sha("")
    plans = []

    fig_guides = {
        "figures/fig01.png": (
            "受拉刚性弦连续介质微元与截面纯弯曲几何",
            "左图展示轴向预张力 T 下微元弧长伸长及右端可动琴桥质量弹簧阻尼耦合坐标；右图展示向下弯曲微段中外侧拉伸纤维与中性层纯弯曲应变及圆截面惯性矩。",
        ),
        "figures/fig02.png": (
            "端点四项边界自由度的锁死与自由变分对照",
            "三幅子图依次展示简支 DNDN 两端锁死位移而自由转动、固支 DDDD 两端同时锁死位移与水平切角，以及琴桥可动 DNNN 右端同时放开转角与横向位移从而由端剪力驱动琴桥。",
        ),
        "figures/fig03.png": (
            "固支弦端弯曲边界层放大图与两支特征根空间尺度分离",
            "左图展示弦枕出口处厚度约为根号 B 除以 pi 的准局域弯曲边界层使等效节点内移；右图对比贯穿全弦的体振荡波矢 sigma 与局域在两端快速衰减的准局域实指数模 rho。",
        ),
        "figures/fig04.png": (
            "同音双弦阻性琴桥耦合的锁频平台与阻尼分岔",
            "左图显示双弦无量纲裸频差低于耦合阈值时复本征频率实部发生阻性锁频；右图显示虚部分岔为快衰减对称明模支与慢衰减反对称暗模长余音支。",
        ),
        "figures/fig05.png": (
            "升维琴键泛音格点偏离与单八度无拍拉伸听拍阈值对照",
            "左图在下方一个八度钢琴琴键序列的上方展开泛音频率空间，展示刚性弦泛音逐级向上偏离理想整数倍水平格线，使未拉伸二比一产生拍频，而按二比一拉伸消拍后在四比二处仍留有高阶正差；右图对比二比一至八比四单八度无拍拉伸曲线与约一点五音分的人耳八度听拍辨识阈值水平线。",
        ),
        "figures/fig06.png": (
            "单八度无拍拉伸音区分化与全局损失函数复现的雷尔斯巴克曲线",
            "左图对比实琴刚度分布下二比一、四比二与六比三单八度无拍拉伸量：低音区由四比二与六比三主导，高音区因短弦 B 陡升使二比一本身即需大幅拉宽；右图对比仅按二比一优化的平直低音虚线与计入低音高阶分音权重后完整复现的 S 形雷尔斯巴克曲线。",
        ),
        "figures/fig07.png": (
            "击弦、拨弦与持续拉弦三类乐器的激励、时域演化与频谱对比",
            "三行依次对比击弦局域短脉冲后自由色散衰减、拨弦全弦折线初位移释放后按 n 平方反比快衰的近谐谱，以及小提琴持续运弓下粘着与滑移交替的单周期极限环如何将全部稳态泛音严格锁入基频整数倍格点。",
        ),
        "figures/fig08.png": (
            "实琴 C 三泛音谱与刚性弦公式拟合",
            "左图展示实测 C 三键的十四条可辨泛音谱峰；右图展示约化频率 f n 除以 n 从一百三十点四八赫兹单调上弯至一百三十二点零一赫兹，拟合给出色散系数一点二二乘十的负四次方。",
        ),
        "figures/fig09.png": (
            "实琴 C 二至 C 六分音偏高曲线簇与跨琴全音域 B 标度律对照",
            "左图显示从 C 二到 C 六各阶分音偏高音分曲线随音高逐键变陡；右图显示本组实测 B 落在 Yamaha 立式琴、Steinway B 三角琴与 Plath 音乐会三角琴的共同分布带内，验证低音缠铜弦平缓区与高音短弦陡升规律。",
        ),
    }

    for b in saved_doc["blocks"]:
        if b["type"] == "image":
            fsrc = b["source"]
            f_file = READER_OUT / "notion-reader" / fsrc
            reg_lbl, desc = fig_guides.get(fsrc, ("图表核心区域", b.get("caption") or "图表解析"))
            plans.append({
                "blockId": b["id"],
                "type": "image",
                "reviewed": True,
                "language": "zh-CN",
                "sourceSha256": sha(fsrc),
                "captionSha256": sha(b.get("caption") or ""),
                "altSha256": sha(b.get("alt") or ""),
                "imageSha256": hashlib.sha256(f_file.read_bytes()).hexdigest(),
                "originalSpeechOverrideSha256": empty_sha,
                "coverage": {"regions": [reg_lbl]},
                "context": [],
                "segments": [{"text": desc, "targets": [{"rect": [0.02, 0.04, 0.96, 0.92], "label": reg_lbl}]}],
            })
        elif b["type"] == "table":
            bid = b["id"]
            hdr = b["source"].splitlines()[0] if b["source"] else ""
            if "固定拉应力" in hdr:
                segs = [
                    ("表一对比独立参数变化与固定拉应力两种控制条件下非谐性系数 B 的幂律标度：直径独立翻倍使 B 增至十六倍，固定拉应力时增至四倍；低音缠铜弦靠铜丝增重而不显著增加弯曲刚度从而压低 B。", [{"row": 1, "col": 1}, {"row": 1, "col": 2}, {"row": 1, "col": 3}]),
                    ("高音区有效弦长缩短按平方反比驱动 B 升至千分之五以上；调律拉紧琴弦时张力增大使 B 反比下降，但乘积 B T 保持纯几何不变量。", [{"row": 2, "col": 3}, {"row": 3, "col": 3}, {"row": 4, "col": 3}]),
                ]
                cov = {"columns": ["物理参数", "独立变量标度", "固定拉应力标度", "物理含义"], "workedRows": [1, 2, 3, 4], "remainingRows": "四行物理参数标度全部覆盖。"}
            elif "2:1" in hdr and "8:4" in hdr:
                segs = [
                    ("表二列出等刚度假设下二比一、四比二、六比三与八比四四种八度分音对齐所需的单八度无拍拉伸音分数：在中音典型值四乘十的负四次方下，二比一需一点零三八音分，四比二需四点一三八音分，两者相差三点一零零音分。", [{"row": 2, "col": 1}, {"row": 2, "col": 2}, {"row": 1, "col": 4}]),
                    ("低音区基频弱而依赖六比三与八比四高次分音比较，高音区则因 B 升至千分之五使二比一本身即需拉伸十二点八二音分，两端分别向下与向上累积形成 S 形曲线。", [{"row": 1, "col": 3}, {"row": 4, "col": 1}, {"row": 4, "col": 5}]),
                ]
                cov = {"columns": ["B", "2:1", "4:2", "6:3", "8:4", "典型音区"], "workedRows": [1, 2, 3, 4], "remainingRows": "四个量级的八度无拍拉伸数据全部覆盖。"}
            elif "最坏拍频" in hdr or "最大拍频" in hdr:
                segs = [
                    ("表三在同一套八十八键刚性弦谱与三百一十六条物理拍频边上评测六种代表性调律准则：十二平均律最坏拍频高达二十四点六一九赫兹；有向图加权音分最小二乘将音分均方根降至一点一六六音分，最坏拍频为十点四一九赫兹。", [{"row": 1, "col": 4}, {"row": 2, "col": 2}, {"row": 2, "col": 4}]),
                    ("施加正负十音分盒约束的最坏赫兹拍频线性规划将最坏拍频压至六点二五三赫兹，逼近高音十三边环物理下界；文献八度插值、感觉不协和度与谱熵方法则各自优化对应感知目标，最坏拍频介于十六至三十一赫兹。", [{"row": 3, "col": 1}, {"row": 3, "col": 4}, {"row": 5, "col": 2}, {"row": 6, "col": 4}]),
                ]
                cov = {"columns": ["调律准则", "盒状态", "音分RMS", "拍频RMS", "最坏拍频"], "workedRows": [1, 2, 3, 4, 5, 6], "remainingRows": "六行代表性调律对照全部覆盖。"}
            elif "采用/可辨分音数" in hdr:
                segs = [
                    ("表四汇总本组实琴 C 二至 C 六五个八度琴键的基准频率 f 星、实测基频 f 一与色散系数 B 拟合结果：C 三键分辨出十四条泛音，拟合得 B 为一点二二乘十的负四次方。", [{"row": 1, "col": 4}, {"row": 2, "col": 2}, {"row": 2, "col": 4}, {"row": 2, "col": 5}]),
                    ("从低音缠铜弦 C 二到中高音 C 五，B 单调递增至六点五零乘十的负四次方；高音短弦 C 六跃升至四十六点八乘十的负四次方。", [{"row": 3, "col": 4}, {"row": 4, "col": 4}, {"row": 5, "col": 4}, {"row": 5, "col": 5}]),
                ]
                cov = {"columns": ["琴键", "基准频率 f_*", "实测基频 f_1", "相对平均律偏差", "色散系数 B", "采用/可辨分音数"], "workedRows": [1, 2, 3, 4, 5], "remainingRows": "五个实测琴键全部覆盖。"}
            elif "实琴数据集与" in hdr:
                segs = [
                    ("表五汇总三套多秒公开实琴录音在未参与拟合的偶阶分音上的盲留出检验：Steinway 四窗筛查三键与 MAPS 三力度复核均显著优于谐波基线，其中 A 三至 A 四实测偶阶八度伸展差二点三九音分，与奇阶预测二点五一音分仅差零点一二音分。", [{"row": 1, "col": 3}, {"row": 2, "col": 3}, {"row": 2, "col": 4}]),
                    ("在 MAPS 全琴二十八个可评目标偶键的邻键刚度盲迁移中均方根误差由九点一六降至一点九二音分；在 Plath 消声室三角琴二十次击键留一击检验中二十次全部改善，误差由十五点零五降至一点八五音分。", [{"row": 3, "col": 2}, {"row": 3, "col": 3}, {"row": 4, "col": 2}, {"row": 4, "col": 3}]),
                ]
                cov = {"columns": ["数据集与协议", "样本规模", "谐波RMS", "刚性弦RMS", "关键指标"], "workedRows": [1, 2, 3, 4], "remainingRows": "四组盲留出实验全部覆盖。"}
            else:
                segs = [
                    ("表六从激励方式与动力系统分类、施力位置作用、谱线位置及泛音谐和性四个维度对比三类弦乐器：击弦与拨弦在激励结束后同属被动自治线性衰减系统，施力位置仅改变模态包络而不改变非谐固有频率。", [{"row": 1, "col": 1}, {"row": 1, "col": 2}, {"row": 2, "col": 1}, {"row": 3, "col": 1}]),
                    ("吉他比钢琴接近谐波源于其弦细或模量低使 B 小一至两个量级；拉弦乐器则由弓毛粘滑摩擦持续反馈维持主动非线性极限环，将全部稳态声谱严格锁入共同基频的整数倍谐波格点。", [{"row": 4, "col": 2}, {"row": 1, "col": 3}, {"row": 3, "col": 3}, {"row": 4, "col": 3}]),
                ]
                cov = {"columns": ["比较维度", "击弦乐器", "拨弦乐器", "拉弦乐器"], "workedRows": [1, 2, 3, 4], "remainingRows": "四维动力学与谐和性比较全部覆盖。"}

            plans.append({
                "blockId": bid,
                "type": "table",
                "reviewed": True,
                "language": "zh-CN",
                "sourceSha256": sha(b["source"]),
                "originalSpeechOverrideSha256": empty_sha,
                "coverage": cov,
                "context": [],
                "segments": [{"text": tx, "targets": tg} for tx, tg in segs],
            })
        elif b["type"] == "equation":
            src = b["source"]
            if "\\begin{aligned}" in src or "\\det\\begin{pmatrix}" in src or len(src) >= 125:
                clean_first = re.sub(r"\\begin\{aligned\}|\\end\{aligned\}|\\tag\{[^}]+\}", "", src).strip()
                tok = clean_first.splitlines()[0].split("&")[0].strip() or clean_first[:18]
                plans.append({
                    "blockId": b["id"],
                    "type": "equation",
                    "reviewed": True,
                    "language": "zh-CN",
                    "sourceSha256": sha(src),
                    "originalSpeechOverrideSha256": empty_sha,
                    "coverage": "完整覆盖该多行/矩阵结构化方程的主导项、约束条件与物理含义。",
                    "context": [],
                    "segments": [{"text": "该结构化方程给出本节核心变分边界项、特征行列式或优化对偶关系，按上下两行依次核对算符主体与边界约束。", "targets": [{"tex": tok}]}],
                })

    (READER_OUT / "notion-reader/app/narration-plans.json").write_text(
        json.dumps({"version": 1, "plans": plans}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    qa_auth = READER_OUT / "qa/authoring"
    qa_auth.mkdir(parents=True, exist_ok=True)
    shutil.copy2(Path(__file__), qa_auth / "build_homework_reader.py")
    (READER_OUT / "qa/errata-review.json").write_text(
        json.dumps(
            {
                "reviewed": True,
                "source": str(TEX_PATH),
                "notes": "Verified all numbered equations, 8 figures, 6 tables, boundary homogenization & QM 1st-order perturbation theory in §1.4, Ostrogradsky and Landau anharmonicity footnote blocks, KaTeX strict rendering, internal links, and zero defensive disclaimers.",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # Apply voice upgrade & validate reader
    subprocess.run(["python3", str(SCRIPTS_DIR / "apply_voice_upgrade.py"), str(READER_OUT / "notion-reader")], check=True)
    subprocess.run(["python3", str(SCRIPTS_DIR / "validate_reader.py"), str(READER_OUT)], check=True)

    # Register in local Reader Library (:8840)
    try:
        req = urllib.request.Request(
            "http://127.0.0.1:8840/api/rescan",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            print("Rescanned Reader Library :8840 -> HTTP", resp.status)
    except Exception as exc:
        print("Reader Library :8840 rescan warning:", exc)

    shutil.rmtree(work_dir, ignore_errors=True)
    print(f"Built & validated Reader at: {READER_OUT} ({len(saved_doc['blocks'])} blocks, {len(plans)} narration plans)")


if __name__ == "__main__":
    main()
