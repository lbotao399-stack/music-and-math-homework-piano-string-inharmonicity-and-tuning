#!/usr/bin/env bash
# Dependencies: Pandoc, XeLaTeX, Inkscape, Noto CJK fonts. See SUBMISSION.md.
set -euo pipefail
cd "$(dirname "$0")/.."
out="${1:-report}"
mkdir -p "$out"
out="$(realpath "$out")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/figures"
for f in tuning-compromise iowa-pilot unison-bridge; do
  inkscape "figures/$f.svg" --export-filename="$tmp/figures/$f.pdf" >/dev/null 2>&1
done
python - "$tmp/print.md" <<'PY'
import os
import re
import sys
from pathlib import Path
ref = os.environ.get('REPORT_REF', 'research/stiff-string-and-tuning')
if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9/._-]*', ref):
    raise SystemExit('Invalid REPORT_REF')
root = 'https://github.com/lbotao399-stack/music-and-math-homework-piano-string-inharmonicity-and-tuning/blob/' + ref + '/'
tree = root.replace('/blob/', '/tree/')
old_tree = 'https://github.com/lbotao399-stack/music-and-math-homework-piano-string-inharmonicity-and-tuning/tree/research/stiff-string-and-tuning/'
s = Path('REPORT.md').read_text(encoding='utf-8').replace(old_tree[:-1], tree[:-1])
s = re.sub(r'(?<!!)\]\(((?:docs|data|report)/[^() ]+)\)', lambda m: ']('+root+m[1]+')', s)
s = re.sub(r'(\]\(figures/[^).]+)\.svg\)', r'\1.pdf)', s)
s = re.sub(r'(!\[)图 [12]　', r'\1', s)
s = s.replace('<div class="pagebreak"></div>', '\\clearpage')
s = s.replace(r'\tag{1}', r'\qquad (1)').replace(r'\tag{2}', r'\qquad (2)')
Path(sys.argv[1]).write_text(s, encoding='utf-8')
PY
cp report/preamble.tex "$tmp"
cd "$tmp"
pandoc print.md --standalone -t latex -V documentclass=article -V papersize=a4 -V fontsize=10pt \
  -V geometry:margin=19mm -V 'mainfont=Noto Serif CJK SC' -V 'sansfont=Noto Sans CJK SC' \
  -V 'monofont=Noto Sans Mono CJK SC' -V linestretch=1.19 -V date= -V colorlinks=true \
  -H preamble.tex -o report.tex
xelatex -halt-on-error -interaction=nonstopmode report.tex > build.log 2>&1 || { tail -45 build.log >&2; exit 1; }
xelatex -halt-on-error -interaction=nonstopmode report.tex > build.log 2>&1 || { tail -45 build.log >&2; exit 1; }
grep -E '(Missing character|Overfull)' report.log >&2 || true
cp report.pdf "$out/音乐与数学-第1题-课程报告.pdf"
