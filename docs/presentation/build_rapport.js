// Convertit docs/Rapport_LLM_Studio.md en docs/Rapport_LLM_Studio.docx (Word).
// Usage : node build_rapport.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, LevelFormat, PageBreak, TableOfContents, Footer, Header,
  PageNumber, ImageRun,
} = require("docx");

const SRC = path.join(__dirname, "..", "Rapport_LLM_Studio.md");
const OUT = path.join(__dirname, "..", "Rapport_LLM_Studio.docx");
const FONT = "Calibri";
const ACCENT = "312E81";
const TABLE_W = 9026; // A4, marges de 2,54 cm

// ------------------------------------------------------------- LaTeX -> Unicode
const SUB = { 0: "₀", 1: "₁", 2: "₂", 3: "₃", 4: "₄", 5: "₅", 6: "₆", 7: "₇", 8: "₈", 9: "₉", a: "ₐ", e: "ₑ", h: "ₕ", i: "ᵢ",
  j: "ⱼ", k: "ₖ", l: "ₗ", m: "ₘ", n: "ₙ", o: "ₒ", p: "ₚ", s: "ₛ", t: "ₜ", x: "ₓ", "+": "₊", "-": "₋", "(": "₍", ")": "₎", "<": "<", ",": "," };
const SUP = { 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹", d: "ᵈ", i: "ⁱ", n: "ⁿ", T: "ᵀ", "+": "⁺", "-": "⁻", "/": "ᐟ" };
const mapChars = (s, table) => [...s].every((c) => table[c]) ? [...s].map((c) => table[c]).join("") : null;

function latex(s) {
  let t = s;
  const rep = [[/\\mathbf\{([^}]*)\}/g, "$1"], [/\\mathbb\{R\}/g, "ℝ"], [/\\text\{([^}]*)\}/g, "$1"], [/\\left\(/g, "("],
    [/\\right\)/g, ")"], [/\\top/g, "ᵀ"], [/\\mid/g, " | "], [/\\dots/g, "…"], [/\\cdot/g, "·"], [/\\sin/g, "sin"],
    [/\\cos/g, "cos"], [/\\in\b/g, " ∈ "], [/\\sum/g, "Σ"], [/\\to\b/g, " → "], [/\\log/g, "log "], [/\\sigma/g, "σ"],
    [/\\,/g, " "], [/\\\|/g, "‖"]];
  for (const [a, b] of rep) t = t.replace(a, b);
  t = t.replace(/_\{<t\}/g, "₍<ₜ₎").replace(/\^ᵀ/g, "ᵀ");
  t = t.replace(/_\{([^{}]*)\}/g, (m, a) => mapChars(a, SUB) ?? `_(${a})`);
  t = t.replace(/\^\{([^{}]*)\}/g, (m, a) => mapChars(a, SUP) ?? `^(${a})`);
  t = t.replace(/_([A-Za-z0-9])/g, (m, a) => SUB[a] ?? m);
  t = t.replace(/\^([A-Za-z0-9])/g, (m, a) => SUP[a] ?? m);
  for (let i = 0; i < 3; i++) {
    t = t.replace(/\\sqrt\{([^{}]*)\}/g, "√$1");
    t = t.replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, (m, a, b) => `(${a}) / (${b})`);
  }
  return t.replace(/\\/g, "").replace(/\s+/g, " ").trim();
}

// ------------------------------------------------------------- inline markdown
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\$[^$]+\$)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const tok = m[0];
    if (tok.startsWith("**")) out.push(...runs(tok.slice(2, -2), { ...base, bold: true }));
    else if (tok.startsWith("`")) out.push(new TextRun({ text: tok.slice(1, -1), font: "Consolas", size: 20, ...base }));
    else if (tok.startsWith("$")) out.push(new TextRun({ text: latex(tok.slice(1, -1)), font: "Cambria Math", ...base }));
    else out.push(new TextRun({ text: tok.slice(1, -1), ...base, italics: true }));
    last = m.index + tok.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

// ------------------------------------------------------------- tables
const border = { style: BorderStyle.SINGLE, size: 4, color: "C7D2FE" };
const borders = { top: border, bottom: border, left: border, right: border };
function table(lines) {
  const rows = lines.filter((l) => !/^\|\s*:?-{2,}/.test(l))
    .map((l) => l.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim()));
  const n = rows[0].length;
  const weights = Array.from({ length: n }, (_, j) => Math.max(...rows.map((r) => Math.min((r[j] || "").length, 60)), 4));
  const total = weights.reduce((a, b) => a + b, 0);
  const widths = weights.map((w) => Math.max(900, Math.round((w / total) * TABLE_W)));
  const diff = TABLE_W - widths.reduce((a, b) => a + b, 0);
  widths[widths.indexOf(Math.max(...widths))] += diff;
  return new Table({
    width: { size: TABLE_W, type: WidthType.DXA }, columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0,
      children: widths.map((w, j) => new TableCell({
        width: { size: w, type: WidthType.DXA }, borders,
        shading: i === 0 ? { fill: ACCENT, type: ShadingType.CLEAR, color: "auto" } : (i % 2 === 0 ? { fill: "EEF2FF", type: ShadingType.CLEAR, color: "auto" } : undefined),
        margins: { top: 60, bottom: 60, left: 100, right: 100 },
        children: [new Paragraph({ spacing: { before: 0, after: 0 },
          children: runs(r[j] || "", i === 0 ? { bold: true, color: "FFFFFF", size: 19 } : { size: 19 }) })],
      })),
    })),
  });
}

// ------------------------------------------------------------- document
const md = fs.readFileSync(SRC, "utf8").replace(/\r/g, "");
const fm = md.match(/^---\n([\s\S]*?)\n---\n/);
const meta = {};
fm[1].split("\n").forEach((l) => { const [k, ...v] = l.split(":"); meta[k.trim()] = v.join(":").trim().replace(/^"|"$/g, ""); });
let body = md.slice(fm[0].length);
const firstRule = body.indexOf("\n---\n");
const coverLines = body.slice(0, firstRule).split("\n").filter((l) => l.trim());
body = body.slice(firstRule + 5);

const children = [];
// Page de garde
const center = (text, opts = {}, spacing = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, ...spacing }, children: runs(text, opts) });
children.push(center(coverLines[0], { bold: true, size: 26, color: ACCENT }));
coverLines.slice(1, 3).forEach((l) => children.push(center(l, { size: 22 })));
const logo = path.join(__dirname, "..", "assets", "logo_isaas.png");
if (fs.existsSync(logo)) children.push(new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png", data: fs.readFileSync(logo), transformation: { width: 140, height: 140 } })] }));
children.push(center("Rapport de projet", { size: 24, color: "64748B" }, { before: 1400 }));
children.push(center(meta.title, { bold: true, size: 40, color: ACCENT }, { before: 200, after: 200 }));
children.push(center(meta.subtitle, { italics: true, size: 26 }, { after: 1600 }));
coverLines.slice(3).forEach((l) => children.push(center(l, { size: 24 })));
children.push(new Paragraph({ children: [new PageBreak()] }));
children.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Table des matières", bold: true, size: 34, color: ACCENT })] }));
children.push(new TableOfContents("Table des matières", { hyperlink: true, headingStyleRange: "1-2" }));

const BREAK_BEFORE = /^(Remerciements|Résumé|Introduction générale|Chapitre|Bibliographie|Annexe)/;
let numberingInstance = 0;
const lines = body.split("\n");
for (let i = 0; i < lines.length; i++) {
  const line = lines[i];
  if (!line.trim() || line.trim() === "---" || line.trim().startsWith("<!--")) continue;
  let m;
  if ((m = line.match(/^(#{2,4})\s+(.*)$/))) {
    const level = m[1].length;
    const text = m[2];
    children.push(new Paragraph({
      heading: [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3][level - 2],
      pageBreakBefore: level === 2 && BREAK_BEFORE.test(text), children: runs(text),
    }));
  } else if (line.startsWith("|")) {
    const block = [];
    while (i < lines.length && lines[i].startsWith("|")) block.push(lines[i++]);
    i--;
    children.push(table(block));
    children.push(new Paragraph({ spacing: { after: 60 }, children: [] }));
  } else if (line.startsWith("$$")) {
    children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 120 },
      children: [new TextRun({ text: latex(line.replace(/\$\$/g, "")), font: "Cambria Math", size: 26 })] }));
  } else if (/^\s*- /.test(line)) {
    children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(line.replace(/^\s*- /, "")) }));
  } else if (/^\d+\. /.test(line)) {
    if (i === 0 || !/^\d+\. /.test(lines[i - 1])) numberingInstance++;
    children.push(new Paragraph({ numbering: { reference: "numbers", level: 0, instance: numberingInstance },
      children: runs(line.replace(/^\d+\. /, "")) }));
  } else if (line.startsWith(">")) {
    children.push(new Paragraph({ indent: { left: 567 }, border: { left: { style: BorderStyle.SINGLE, size: 12, color: "6366F1", space: 8 } },
      children: runs(line.replace(/^>\s?/, ""), { italics: true }) }));
  } else {
    // paragraphe : lignes consécutives jusqu'à une ligne vide ou un autre bloc
    const parts = [line.trim()];
    while (i + 1 < lines.length && lines[i + 1].trim() && !/^(#|\||\$\$|\s*- |\d+\. |>|---|<!--)/.test(lines[i + 1])) parts.push(lines[++i].trim());
    children.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, children: runs(parts.join(" ")) }));
  }
}

const doc = new Document({
  creator: "Binôme L3 IG BI – ISAAS",
  title: meta.title,
  styles: {
    default: { document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { after: 120, line: 276 } } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 34, bold: true, color: ACCENT }, paragraph: { spacing: { before: 360, after: 200 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 27, bold: true, color: "4F46E5" }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true, color: "1E1B4B" }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 567, hanging: 283 } } } }] },
    { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 567, hanging: 340 } } } }] },
  ] },
  features: { updateFields: true },
  sections: [{
    properties: { page: { margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } }, titlePage: true },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: "LLM Studio — Rapport de projet Machine Learning", size: 18, color: "64748B" })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: "64748B" })] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("OK", OUT); });
