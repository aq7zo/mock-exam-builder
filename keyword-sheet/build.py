#!/usr/bin/env python3
"""Keyword sheet builder for mock-exam-builder. Standard library only.

  build.py CONTENT.txt --out SHEET.docx [--title T] [--page folio|legal|letter|a4] [--font F]
      Build a two-column Word sheet from a content file, then self-check it.
  build.py --extract SHEET.docx
      Print a built sheet's content file (reads the document text, so edits made in Word are kept).
  build.py --coverage CONTENT.txt EXAM.json [--threshold 0.5]
      List exam items whose correct answer's words are mostly missing from the content file.

Content format (see example-content.txt):
  # Lecture 3: Title          unit heading
  ## Key Terms                subheading
  - **Term**: definition      bullet, **bold** inline
    - sub-point               two-space indent
A subheading named exactly "Timeline" feeds the date-sorted Master Timeline at the end.
"""
import argparse
import json
import re
import sys
import zipfile
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

PAGES = {  # width, height in twentieths of a point (1440 = 1 inch)
    'folio': (12240, 18720),   # 8.5 x 13 in, "long bond"
    'legal': (12240, 20160),   # 8.5 x 14 in
    'letter': (12240, 15840),
    'a4': (11906, 16838),
}
MASTER = 'Master Timeline'
FOOTER_URL = 'https://github.com/aq7zo/mock-exam-builder'  # same link as the exam's footer
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']


# ---------- content file ----------

def parse(text):
    """Content file -> list of (kind, level, text). kind: unit | sub | bullet."""
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if line.startswith('# '):
            out.append(('unit', 0, line[2:].replace('**', '').strip()))
        elif line.startswith('## '):
            out.append(('sub', 0, line[3:].replace('**', '').strip()))
        else:
            level = 1 if re.match(r'^\s{2,}[-*] ', line) else 0
            out.append(('bullet', level, re.sub(r'^\s*[-*] ', '', line).rstrip()))
    return out


def render(blocks):
    lines = []
    for kind, level, text in blocks:
        if kind == 'unit':
            lines += ['', '# ' + text]
        elif kind == 'sub':
            lines += ['', '## ' + text]
        else:
            lines.append(('  - ' if level else '- ') + text)
    return '\n'.join(lines).strip() + '\n'


def date_key(label):
    """Sort key for a timeline label like 'Aug 23, 1896', 'Dec 1897', '1946'. Unreadable -> end."""
    y = re.search(r'\d{4}', label)
    if not y:
        return float('inf')
    m = re.search(r'\b(' + '|'.join(MONTHS) + r')', label.lower())
    d = re.search(r'\b(\d{1,2}),', label)
    return int(y.group()) * 10000 + ((MONTHS.index(m.group(1)) + 1) * 100 if m else 0) + (int(d.group(1)) if d else 0)


def master_timeline(blocks):
    entries, seen, unit_no, unit_tag, section = [], set(), 0, '', ''
    for kind, level, text in blocks:
        if kind == 'unit':
            unit_no += 1
            num = re.search(r'\d+', text)
            unit_tag = text[0].upper() + (str(int(num.group())) if num else str(unit_no))
        elif kind == 'sub':
            section = text
        elif section == 'Timeline' and level == 0 and text not in seen:
            seen.add(text)
            label = re.match(r'^\*\*(.+?)\*\*', text)
            entries.append((date_key(label.group(1)) if label else float('inf'), f'{text} ({unit_tag})'))
    entries.sort(key=lambda e: e[0])  # stable: same-date entries keep course order
    return [e[1] for e in entries]


# ---------- docx writing ----------

# Unicode sub/superscript glyphs are tiny at body size, so they get their own larger runs (half-points).
SUBS = '₀-ₜᵢ-ᵪ'
SUPS = '¹²³⁰-ⁿ'
SCRIPT = re.compile(f'([{SUBS}]+|[{SUPS}]+)')
SCRIPT_SIZE = {'sub': 28, 'sup': 24}  # about 14 pt and 12 pt next to the 11 pt body
# ponytail: body line pitch measured for Courier New at 11 pt (1.13 x size). Other --font values may differ by a point.
BODY_PITCH = 249  # twentieths of a point


def runs(text, bold_markup):
    if not bold_markup:
        text = text.replace('**', '')
    out = []
    for i, part in enumerate(text.split('**') if bold_markup else [text]):
        for piece in SCRIPT.split(part):
            if not piece:
                continue
            props = '<w:b/>' if i % 2 else ''
            if SCRIPT.fullmatch(piece):
                size = SCRIPT_SIZE['sub' if re.match(f'[{SUBS}]', piece) else 'sup']
                props += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
            rpr = f'<w:rPr>{props}</w:rPr>' if props else ''
            out.append(f'<w:r>{rpr}<w:t xml:space="preserve">{escape(piece)}</w:t></w:r>')
    return ''.join(out)


def para(style, text, level=None):
    num = f'<w:numPr><w:ilvl w:val="{level}"/><w:numId w:val="1"/></w:numPr>' if level is not None else ''
    # Lines with enlarged scripts keep the normal body pitch instead of growing taller.
    exact = (f'<w:spacing w:line="{BODY_PITCH}" w:lineRule="exact"/>'
             if style == 'Body' and SCRIPT.search(text) else '')
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{num}{exact}</w:pPr>{runs(text, style == "Body")}</w:p>'


def style(sid, name, size, before, after, extra_p='', extra_r=''):
    # Headings get bold from the style. Never write <w:b w:val="0"/> on their runs: it overrides this.
    bold = '<w:b/>' if size > 22 else ''
    keep = '<w:keepNext/>' if size > 22 else ''
    return (f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{name}"/>'
            f'<w:pPr>{keep}{extra_p}<w:spacing w:before="{before}" w:after="{after}" w:line="240" w:lineRule="auto"/></w:pPr>'
            f'<w:rPr>{bold}{extra_r}<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr></w:style>')


def build(blocks, out, title, page, font):
    body = [para('Title', title)]
    for kind, level, text in blocks:
        body.append(para({'unit': 'Lecture', 'sub': 'Sub', 'bullet': 'Body'}[kind], text,
                         level if kind == 'bullet' else None))
    timeline = master_timeline(blocks)
    if timeline:
        body.append(para('Lecture', MASTER))
        body += [para('Body', t, 0) for t in timeline]

    w, h = PAGES[page]
    sect = (f'<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/>'
            f'<w:pgSz w:w="{w}" w:h="{h}"/>'
            '<w:pgMar w:top="720" w:right="720" w:bottom="720" w:left="720" w:header="360" w:footer="360" w:gutter="0"/>'
            '<w:cols w:num="2" w:space="360" w:sep="1"/></w:sectPr>')
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="{W}" xmlns:r="{R}">'
                f'<w:body>{"".join(body)}{sect}</w:body></w:document>')
    fonts = f'<w:rFonts w:ascii="{escape(font)}" w:hAnsi="{escape(font)}" w:cs="{escape(font)}" w:eastAsia="{escape(font)}"/>'
    styles = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="{W}">'
              f'<w:docDefaults><w:rPrDefault><w:rPr>{fonts}<w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:rPrDefault>'
              '<w:pPrDefault><w:pPr><w:spacing w:before="0" w:after="40" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
              '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
              + style('Title', 'Sheet Title', 28, 0, 120, '<w:jc w:val="center"/>')
              + style('Lecture', 'Unit Heading', 26, 200, 60,
                      '<w:keepLines/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="000000"/></w:pBdr>')
              + style('Sub', 'Subheading', 24, 100, 40)
              + style('Body', 'Entry', 22, 0, 40)
              + style('Footer', 'Footer', 16, 0, 0, '<w:jc w:val="center"/>')
              + '</w:styles>')
    numbering = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering xmlns:w="{W}">'
                 '<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>'
                 '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/>'
                 '<w:pPr><w:ind w:left="260" w:hanging="200"/></w:pPr></w:lvl>'
                 '<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="-"/><w:lvlJc w:val="left"/>'
                 '<w:pPr><w:ind w:left="520" w:hanging="200"/></w:pPr></w:lvl></w:abstractNum>'
                 '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>')
    footer = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="{W}" xmlns:r="{R}">'
              '<w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr><w:r><w:t xml:space="preserve">Built by </w:t></w:r>'
              '<w:hyperlink r:id="rIdLink"><w:r><w:rPr><w:color w:val="0563C1"/><w:u w:val="single"/></w:rPr>'
              '<w:t>Mock Exam Builder</w:t></w:r></w:hyperlink></w:p></w:ftr>')
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
          '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
          '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
          '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
          '</Types>')
    rel = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'<Relationship Id="rId1" Type="{rel}officeDocument" Target="word/document.xml"/></Relationships>')
    doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                f'<Relationship Id="rIdStyles" Type="{rel}styles" Target="styles.xml"/>'
                f'<Relationship Id="rIdNumbering" Type="{rel}numbering" Target="numbering.xml"/>'
                f'<Relationship Id="rIdFooter" Type="{rel}footer" Target="footer1.xml"/></Relationships>')
    footer_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   f'<Relationship Id="rIdLink" Type="{rel}hyperlink" Target="{FOOTER_URL}" TargetMode="External"/></Relationships>')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in [('[Content_Types].xml', ct), ('_rels/.rels', rels),
                           ('word/_rels/document.xml.rels', doc_rels), ('word/document.xml', document),
                           ('word/styles.xml', styles), ('word/numbering.xml', numbering),
                           ('word/footer1.xml', footer), ('word/_rels/footer1.xml.rels', footer_rels)]:
            z.writestr(name, data)
    return len(body), len(timeline)


# ---------- docx reading ----------

def q(tag):
    return '{%s}%s' % (W, tag)


KINDS = {  # style name, lowercased without spaces -> kind. Word renames style ids on save, so match names.
    'title': 'title', 'sheettitle': 'title',
    'lectureheading': 'unit', 'unitheading': 'unit', 'lecture': 'unit', 'heading1': 'unit',
    'subheading': 'sub', 'sub': 'sub', 'heading2': 'sub',
}


def extract(path):
    """Built (or Word-edited) sheet -> content blocks. Skips the title and the Master Timeline."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read('word/document.xml'))
        names = {}
        if 'word/styles.xml' in z.namelist():
            for s in ET.fromstring(z.read('word/styles.xml')).iter(q('style')):
                n = s.find(q('name'))
                names[s.get(q('styleId'))] = n.get(q('val')) if n is not None else s.get(q('styleId'))
    blocks = []
    for p in root.iter(q('p')):
        ppr = p.find(q('pPr'))
        sid = ppr.find(q('pStyle')).get(q('val')) if ppr is not None and ppr.find(q('pStyle')) is not None else ''
        sid = KINDS.get(names.get(sid, sid).lower().replace(' ', ''), 'bullet')
        ilvl = ppr.find(f"{q('numPr')}/{q('ilvl')}") if ppr is not None else None
        segs = []  # (bold, text), adjacent same-bold runs merged
        for r in p.iter(q('r')):
            txt = ''.join((t.text or '') if t.tag == q('t') else ' ' for t in r if t.tag in (q('t'), q('tab'), q('br')))
            if not txt:
                continue
            b = r.find(f"{q('rPr')}/{q('b')}")
            bold = b is not None and b.get(q('val'), 'true') not in ('0', 'false')
            if not txt.strip():
                bold = False
            if segs and segs[-1][0] == bold:
                segs[-1] = (bold, segs[-1][1] + txt)
            else:
                segs.append((bold, txt))
        plain = ''.join(s for _, s in segs).strip()
        if not plain or sid == 'title':
            continue
        if sid == 'unit':
            if plain.startswith(MASTER):
                break
            blocks.append(('unit', 0, plain))
        elif sid == 'sub':
            blocks.append(('sub', 0, plain))
        else:
            text = ''
            for bold, s in segs:  # keep spaces outside the ** markers
                if bold:
                    lead, core, trail = re.match(r'^(\s*)(.*?)(\s*)$', s, re.S).groups()
                    text += f'{lead}**{core}**{trail}'
                else:
                    text += s
            level = int(ilvl.get(q('val'))) if ilvl is not None else 0
            blocks.append(('bullet', min(level, 1), text.strip()))
    return blocks


# ---------- coverage ----------

STOP = set('the and for are was were with that this from into its their his her has have had not but which who whom '
           'what when where why how all any each also than then them they there these those such can may only one two '
           'more most other some been being does did done use used using per via about over under after before'.split())


def words(s):
    # ponytail: crude plural/verb-s folding ("ignores" = "ignore"); real stemming isn't worth a dependency
    return {w[:-1] if len(w) > 4 and w.endswith('s') and not w.endswith('ss') else w
            for w in re.findall(r'[a-z0-9]+', s.lower()) if len(w) > 2 and w not in STOP}


def coverage(content, exam, threshold):
    have = words(content)
    weak = []
    for it in exam['items']:
        if it['type'] == 'tf':
            text = it['stem']
        else:
            ans = it['answer'] if isinstance(it['answer'], list) else [it['answer']]
            text = ' '.join(it['options'][a] for a in ans)
        need = words(text)
        score = len(need & have) / len(need) if need else 1.0
        if score < threshold:
            weak.append((score, it, sorted(need - have)))
    weak.sort(key=lambda w: w[0])
    for score, it, missing in weak:
        src = it.get('source', {})
        print(f"{score:.0%}  {it['id']}  [{src.get('file', '')} {src.get('loc', '')}]  missing: {', '.join(missing)}")
        print(f"      {it['stem'][:160]}")
    print(f"{len(weak)} of {len(exam['items'])} items under {threshold:.0%}. Read each one: add the fact, or note it as paraphrased.")


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('content', nargs='?')
    ap.add_argument('--out')
    ap.add_argument('--title', default='Key Words')
    ap.add_argument('--page', choices=PAGES, default='folio')
    ap.add_argument('--font', default='Courier New')
    ap.add_argument('--extract', metavar='SHEET.docx')
    ap.add_argument('--coverage', nargs=2, metavar=('CONTENT.txt', 'EXAM.json'))
    ap.add_argument('--threshold', type=float, default=0.5)
    a = ap.parse_args()

    if a.extract:
        sys.stdout.write(render(extract(a.extract)))
        return
    if a.coverage:
        content = open(a.coverage[0], encoding='utf-8').read()
        coverage(content, json.load(open(a.coverage[1], encoding='utf-8')), a.threshold)
        return
    if not (a.content and a.out):
        ap.error('give a content file and --out, or --extract, or --coverage')

    blocks = parse(open(a.content, encoding='utf-8').read())
    if not blocks or blocks[0][0] != 'unit':
        sys.exit('ERROR: the content file must start with a "# " unit heading')
    n_para, n_timeline = build(blocks, a.out, a.title, a.page, a.font)

    # Self-check: valid package, two-column section, and the content survives a round trip.
    with zipfile.ZipFile(a.out) as z:
        assert z.testzip() is None, 'corrupt zip'
        assert 'w:num="2"' in z.read('word/document.xml').decode(), 'two-column section missing'
    back = extract(a.out)
    if back != blocks:
        diffs = [(x, y) for x, y in zip(blocks, back) if x != y] or [(f'{len(blocks)} blocks', f'{len(back)} blocks')]
        for x, y in diffs[:5]:
            print(f'ROUND TRIP  in:  {x}\n            out: {y}')
        sys.exit('ERROR: --extract does not give back the content file (unbalanced ** markers?)')
    units = sum(1 for b in blocks if b[0] == 'unit')
    print(f'wrote {a.out}: {n_para} paragraphs, {units} units, {n_timeline} master timeline entries')


if __name__ == '__main__':
    main()
