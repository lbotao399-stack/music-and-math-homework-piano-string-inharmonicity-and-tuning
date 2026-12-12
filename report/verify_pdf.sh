#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out="${1:-report}"
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
if ! bash report/build_pdf.sh "$out" 2>"$scratch/build-diagnostics"; then
  cat "$scratch/build-diagnostics" >&2
  exit 1
fi
cat "$scratch/build-diagnostics" >&2
if grep -q 'Missing character' "$scratch/build-diagnostics"; then
  echo "PDF build emitted missing-glyph diagnostics" >&2
  exit 1
fi
pdf="$out/音乐与数学-第1题-课程报告.pdf"
pdfinfo "$pdf"
pdftotext "$pdf" "$scratch/extracted.txt"
python - "$scratch/extracted.txt" <<'PY'
import re
import sys
from pathlib import Path
raw = Path(sys.argv[1]).read_text(encoding='utf-8')
pages = [p for p in raw.split('\f') if p.strip()]
assert 5 <= len(pages) <= 16, len(pages)
assert all(len(re.sub(r'\s', '', page))>90 for page in pages), 'Page with little or no extractable content'
text = re.sub(r'\s+', '', raw)
for token in ('刚性弦为什么把高阶分音抬高', '为什么调律师要拉伸八度',
              '击弦、拨弦、拉弦', '参考文献与数据', '6.226082'):
    assert token in text, f'Missing report section: {token}'
assert '\ufffd' not in raw, 'Unicode replacement character in extracted PDF'
print(f'Verified searchable Chinese text across {len(pages)} pages.')
PY
