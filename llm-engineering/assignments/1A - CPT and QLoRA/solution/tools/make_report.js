// Builds the assignment report (Word) from content.json + figures.
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, ImageRun, LevelFormat, BorderStyle, PageBreak, Footer, PageNumber,
} = require('docx');

const C = JSON.parse(fs.readFileSync(path.join(__dirname, 'content.json'), 'utf8'));
const FIG = C.figures_dir;
const FONT = 'Calibri';
const PAGE_W = 11906, MARGIN = 1134;            // A4, 2 cm margins
const TEXT_W = PAGE_W - 2 * MARGIN;

// "**bold**" and "`code`" inside a line become separate runs
function runs(text) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index) }));
    const t = m[0];
    if (t.startsWith('**')) out.push(new TextRun({ text: t.slice(2, -2), bold: true }));
    else out.push(new TextRun({ text: t.slice(1, -1), font: 'Consolas', size: 20 }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last) }));
  return out;
}
const P = (text, opts = {}) => new Paragraph({ children: runs(text), spacing: { after: 120, line: 276 }, ...opts });
const bullet = (text) => new Paragraph({ children: runs(text), numbering: { reference: 'bullets', level: 0 }, spacing: { after: 60, line: 264 } });
const H1 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_1 });
const H2 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_2 });

function table(rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
  const borders = { top: border, bottom: border, left: border, right: border };
  return new Table({
    width: { size: total, type: WidthType.DXA },
    columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0,
      children: r.map((cell, j) => new TableCell({
        width: { size: widths[j], type: WidthType.DXA },
        borders,
        shading: i === 0 ? { type: ShadingType.CLEAR, color: 'auto', fill: 'E7ECF3' } : undefined,
        margins: { top: 60, bottom: 60, left: 100, right: 100 },
        children: [new Paragraph({ children: i === 0 ? [new TextRun({ text: cell, bold: true })] : runs(String(cell)),
                                   spacing: { after: 0 } })],
      })),
    })),
  });
}

function figure(file, caption, wPx, hPx) {
  const maxW = 600;
  const scale = Math.min(1, maxW / wPx);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, children: [
      new ImageRun({ type: 'png', data: fs.readFileSync(path.join(FIG, file)),
                     transformation: { width: Math.round(wPx * scale), height: Math.round(hPx * scale) } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
                    children: [new TextRun({ text: caption, italics: true, size: 20 })] }),
  ];
}

// content.json "blocks": [{type: h1|h2|p|bullets|table|figure|pagebreak, ...}]
const body = [];
for (const b of C.blocks) {
  if (b.type === 'h1') body.push(H1(b.text));
  else if (b.type === 'h2') body.push(H2(b.text));
  else if (b.type === 'p') body.push(P(b.text));
  else if (b.type === 'bullets') b.items.forEach((t) => body.push(bullet(t)));
  else if (b.type === 'table') { body.push(table(b.rows, b.widths.map((w) => Math.round(w * TEXT_W)))); body.push(new Paragraph({ text: '', spacing: { after: 120 } })); }
  else if (b.type === 'figure') body.push(...figure(b.file, b.caption, b.w, b.h));
  else if (b.type === 'pagebreak') body.push(new Paragraph({ children: [new PageBreak()] }));
}

const title = [
  new Paragraph({ alignment: AlignmentType.LEFT, spacing: { after: 80 }, children: [new TextRun({ text: C.title, bold: true, size: 40 })] }),
  new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: C.subtitle, size: 24, color: '444444' })] }),
];

const doc = new Document({
  creator: C.author, lastModifiedBy: 'Ravi Raj Ladha', title: C.title,
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 30, bold: true, color: '1F3864' }, paragraph: { spacing: { before: 300, after: 120 }, keepNext: true } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 25, bold: true, color: '2F5496' }, paragraph: { spacing: { before: 220, after: 80 }, keepNext: true } },
    ],
  },
  numbering: { config: [{ reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 500, hanging: 260 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: ['Page ', PageNumber.CURRENT], size: 18, color: '666666' })] })] }) },
    children: [...title, ...body],
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(C.out, buf); console.log('wrote', C.out); });
