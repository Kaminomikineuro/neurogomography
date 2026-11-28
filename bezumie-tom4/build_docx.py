"""Сборка тома 3 «Безумие на двоих» в .docx по оформлению тома 1.

Разметка глав (text/NN.md):
  # Глава N          — номер главы (Заголовок 2, с новой страницы)
  ## Название        — название главы (Заголовок 2, 14 pt)
  #### Система:      — малый заголовок вставки (Заголовок 4, 10 pt)
  > строка           — курсив по правому краю (сообщения Системы, подписи);
                       подряд идущие строки ">" — один абзац с переносами
  *абзац целиком*    — курсивный абзац (мысленная речь, письма, обращения)
  *слово* внутри     — курсивный фрагмент
  **слово**          — жирный фрагмент (заголовок газетной вставки)
  ## Сводка новостей — заголовок вставки (Заголовок 2 размера стиля);
                       следом «## **Заголовок статьи**» — жирный, 14 pt
  ***                — разрыв сцены
Использование: python3 build_docx.py template.docx out.docx text/41.md [text/42.md ...]
"""
import copy
import re
import sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Pt, Twips

BODY_PT = 10
FIRST_LINE = Twips(700)
SPACE_BEFORE = Twips(240)


def clear_body(doc):
    body = doc.element.body
    for el in list(body):
        if el.tag != qn('w:sectPr'):
            body.remove(el)


def fmt(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = FIRST_LINE
    pf.space_before = SPACE_BEFORE


def add_runs(p, text, italic=False, size=BODY_PT):
    # поддержка **жирного** и *курсива* внутри абзаца; size=None — размер стиля
    parts = re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text)
    for part in parts:
        if not part:
            continue
        it, bold = italic, False
        if part.startswith('**') and part.endswith('**') and len(part) > 4:
            part, bold = part[2:-2], True
        elif part.startswith('*') and part.endswith('*') and len(part) > 2:
            part, it = part[1:-1], True
        r = p.add_run(part)
        r.italic = it or None
        r.bold = bold or None
        if size:
            r.font.size = Pt(size)


def build(template, out, chapters):
    doc = docx.Document(template)
    clear_body(doc)
    first = True
    for path in chapters:
        lines = open(path, encoding='utf-8').read().split('\n')
        prev = ''
        i = 0
        while i < len(lines):
            line = lines[i].rstrip()
            if not line:
                i += 1
                continue
            last, prev = prev, line
            if line.startswith('# '):
                if not first:
                    # разрыв страницы перед новой главой, как в томе 1
                    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
                first = False
                p = doc.add_paragraph(style='Heading 2')
                fmt(p)
                p.add_run(line[2:].strip())
            elif line.startswith('## '):
                # название главы (сразу после «# Глава N») и жирный заголовок
                # газетной вставки — 14 pt; «Сводка новостей» — размер стиля, как в томе 1
                text = line[3:].strip()
                p = doc.add_paragraph(style='Heading 2')
                fmt(p)
                big = last.startswith('# ') or text.startswith('**')
                add_runs(p, text, size=14 if big else None)
            elif line.startswith('#### '):
                p = doc.add_paragraph(style='Heading 4')
                fmt(p)
                p.add_run(line[5:].strip()).font.size = Pt(BODY_PT)
            elif line.startswith('>'):
                block = []
                while i < len(lines) and lines[i].startswith('>'):
                    block.append(lines[i][1:].strip())
                    i += 1
                p = doc.add_paragraph()
                fmt(p, WD_ALIGN_PARAGRAPH.RIGHT)
                for k, b in enumerate(block):
                    if k:
                        r = p.add_run()
                        r.italic = True
                        r.add_break()
                    add_runs(p, b, italic=True)
                doc.add_paragraph()  # пустая строка после вставки, как в томе 1
                fmt(doc.paragraphs[-1])
                continue
            elif line.strip() == '***':
                p = doc.add_paragraph()
                fmt(p, WD_ALIGN_PARAGRAPH.CENTER)
                p.paragraph_format.first_line_indent = None
                p.add_run('***').font.size = Pt(BODY_PT)
            elif line.startswith('*') and line.endswith('*') and line.count('*') == 2:
                p = doc.add_paragraph()
                fmt(p)
                add_runs(p, line[1:-1], italic=True)
            else:
                p = doc.add_paragraph()
                fmt(p)
                add_runs(p, line)
            i += 1
    doc.save(out)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3:])
