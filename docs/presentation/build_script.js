// Convertit docs/Script_Soutenance.md en docs/Script_Soutenance.docx (Word, A4).
// Usage : node build_script.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, LevelFormat, Footer, PageNumber, BorderStyle,
} = require("docx");

const SRC = path.join(__dirname, "..", "Script_Soutenance.md");
const OUT = path.join(__dirname, "..", "Script_Soutenance.docx");
const FONT = "Calibri";
const ACCENT = "312E81";

// **gras**, *italique* et `code` -> TextRun
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), font: "Consolas", ...base }));
    else out.push(new TextRun({ text: t.slice(1, -1), italics: true, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

// Recolle les lignes coupées (retour à la ligne « doux » du Markdown) à la ligne précédente.
const isBlock = (l) => /^(#|>|\s*- |\d+\. )/.test(l) || !l.trim();
const lines = [];
for (const l of fs.readFileSync(SRC, "utf8").split(/\r?\n/)) {
  const prev = lines[lines.length - 1];
  if (prev !== undefined && !isBlock(l) && prev.trim() && !prev.startsWith("#") && !prev.startsWith(">"))
    lines[lines.length - 1] = prev + " " + l.trim();
  else lines.push(l);
}
const children = [];
let quote = [];
let numberInstance = 0;
let prevNumbered = false;

function flushQuote() {
  if (!quote.length) return;
  // Un bloc « > » = texte à dire : chaque ligne vide du bloc sépare deux paragraphes.
  const paras = quote.join("\n").split(/\n\s*\n/).map((p) => p.replace(/\n/g, " ").trim()).filter(Boolean);
  for (const p of paras) {
    children.push(new Paragraph({
      children: runs(p, { size: 23 }), spacing: { after: 120, line: 300 }, indent: { left: 360 },
      border: { left: { style: BorderStyle.SINGLE, size: 18, color: "6366F1", space: 10 } },
    }));
  }
  quote = [];
}

for (const raw of lines) {
  const line = raw.replace(/\s+$/, "");
  if (line.startsWith(">")) { quote.push(line.replace(/^>\s?/, "")); continue; }
  flushQuote();
  if (!line.trim()) { prevNumbered = false; continue; }
  if (line.startsWith("# ")) {
    children.push(new Paragraph({ heading: HeadingLevel.TITLE, alignment: AlignmentType.LEFT, children: runs(line.slice(2)) }));
  } else if (line.startsWith("## ")) {
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs(line.slice(3)) }));
  } else if (/^\d+\. /.test(line)) {
    if (!prevNumbered) numberInstance++;
    prevNumbered = true;
    children.push(new Paragraph({ numbering: { reference: "numbers", level: 0, instance: numberInstance },
      spacing: { after: 80 }, children: runs(line.replace(/^\d+\. /, "")) }));
  } else if (/^\s{2,}- /.test(line)) {
    children.push(new Paragraph({ numbering: { reference: "bullets", level: 1 }, spacing: { after: 60 },
      children: runs(line.replace(/^\s+- /, "")) }));
  } else if (/^\s{2,}\S/.test(line) && children.length) {
    // suite d'un élément de liste sur la ligne suivante
    const last = children.pop();
    children.push(last);
    children.push(new Paragraph({ indent: { left: 720 }, spacing: { after: 60 }, children: runs(line.trim()) }));
  } else if (line.startsWith("- ")) {
    prevNumbered = false;
    children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 },
      children: runs(line.slice(2)) }));
  } else {
    prevNumbered = false;
    children.push(new Paragraph({ spacing: { after: 120 }, children: runs(line) }));
  }
}
flushQuote();

const doc = new Document({
  creator: "LLM Studio",
  title: "Script de la soutenance — LLM Studio",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 40, bold: true, color: ACCENT }, paragraph: { spacing: { before: 0, after: 200 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true, color: ACCENT },
        paragraph: { spacing: { before: 300, after: 120 }, keepNext: true, outlineLevel: 0 } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 360, hanging: 260 } } } },
      { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 1080, hanging: 260 } } } }] },
    { reference: "numbers", levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 360, hanging: 300 } } } },
      { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 1080, hanging: 260 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1247, right: 1247 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: ["Script de soutenance — ", PageNumber.CURRENT], size: 18, color: "64748B" })] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("OK " + OUT); });
