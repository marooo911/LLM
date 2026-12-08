// Génère docs/presentation/LLM_Studio_Soutenance.pptx
// Usage : node build_deck.js   (lit les résultats réels dans ../resultats_experience_*.json)
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const Lu = require("react-icons/lu");
const { applyTheme } = require(process.env.APPLY_THEME);

const THEME = {
  name: "LLM Studio",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1E1B4B", lt1: "FFFFFF", dk2: "312E81", lt2: "EEF2FF",
    accent1: "6366F1", accent2: "14B8A6", accent3: "F59E0B", accent4: "EC4899",
    accent5: "64748B", accent6: "22C55E", hlink: "4F46E5", folHlink: "7C3AED",
  },
};
const HEX = THEME.colors;

// ------------------------------------------------------------------ données réelles
const docsDir = path.join(__dirname, "..");
const resultFiles = fs.readdirSync(docsDir).filter((f) => /^resultats_experience_.*\.json$/.test(f)).sort();
const RESULTS = resultFiles.length ? JSON.parse(fs.readFileSync(path.join(docsDir, resultFiles.at(-1)), "utf8")) : null;

// ------------------------------------------------------------------ icônes
async function icon(name, color = "FFFFFF", size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Lu[name], { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

async function build() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = "LLM Studio – Soutenance";
  pres.author = "Binôme L3 IG BI – ISAAS";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  // ---------------------------------------------------------------- layouts
  const titlePh = (color) => ({
    placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 34, align: "left",
      bold: true, color, valign: "middle", align: "left", margin: 0 }, text: "" },
  });
  pres.defineSlideMaster({
    title: "TITLE_DARK",
    background: { color: C.text1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.55, w: 8.6, h: 1.3, fontSize: 60,
        bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 2.95, w: 8.6, h: 1.2, fontSize: 22,
        color: C.background2, valign: "top", margin: 0 }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: C.background1 },
    objects: [
      titlePh(C.text1),
      { text: { text: "LLM Studio · ISAAS, Université de Sfax · 2026/2027",
        options: { x: 0.6, y: 7.0, w: 7, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
  });
  pres.defineSlideMaster({
    title: "DARK",
    background: { color: C.text1 },
    objects: [titlePh(C.background1)],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.background2, align: "right" },
  });

  const T = (o) => ({ isTextBox: true, margin: 0, ...o }); // options texte communes

  // pastille ronde + icône
  async function badge(slide, name, x, y, d, fill, iconColor = "FFFFFF") {
    slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: "badge-" + name });
    slide.addImage({ data: await icon(name, iconColor), x: x + d * 0.22, y: y + d * 0.22, w: d * 0.56, h: d * 0.56, altText: name });
  }
  function card(slide, x, y, w, h, fill = C.background2, name = "card") {
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill },
      line: { type: "none" }, objectName: name });
  }
  function arrow(slide, x1, y1, x2, y2, color = C.accent5) {
    slide.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001,
      h: Math.abs(y2 - y1) || 0.001, flipH: x2 < x1, flipV: y2 < y1,
      line: { color, width: 1.75, endArrowType: "triangle" } });
  }

  // ================================================================ 1. Page de garde
  pres.addSection({ title: "Introduction" });
  let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Introduction" });
  s.addText("LLM Studio", { placeholder: "title" });
  s.addText("Conception et réalisation d'une plateforme d'expérimentation des Large Language Models", { placeholder: "body" });
  ["Transformer", "Prompt Engineering", "RAG"].forEach((t, i) => {
    const x = 0.8 + i * 2.55;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 4.35, w: 2.35, h: 0.5, rectRadius: 0.25,
      fill: { color: [C.accent1, C.accent2, C.accent3][i] }, line: { type: "none" } });
    s.addText(t, T({ x, y: 4.35, w: 2.35, h: 0.5, fontSize: 15, bold: true, color: C.background1, align: "center", valign: "middle" }));
  });
  s.addText([
    { text: "Réalisé par : [Nom Prénom 1] · [Nom Prénom 2]", options: { breakLine: true } },
    { text: "Encadré par : [Nom de l'encadrant(e)]", options: { breakLine: true } },
    { text: "L3 Informatique de Gestion (BI) · Module Machine Learning · ISAAS, Université de Sfax · 2026/2027" },
  ], T({ x: 0.8, y: 5.55, w: 11.5, h: 1.2, fontSize: 14, color: C.background2, paraSpaceAfter: 4, valign: "top" }));
  await badge(s, "LuBrain", 10.0, 1.6, 2.4, C.accent1);
  s.addNotes("[A] Bonjour. Nous présentons LLM Studio : une étude des Large Language Models et une application qui permet de les expérimenter : chat, prompt engineering, RAG sur documents, comparaison et évaluation.");

  // ================================================================ 2. Introduction
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
  s.addText("Les LLMs : une révolution récente du langage", { placeholder: "title" });
  const tl = [["2017", "Transformer", "« Attention Is All You Need »"], ["2018", "BERT & GPT", "Pré-entraîner puis adapter"],
    ["2020", "GPT-3 & RAG", "Few-shot ; génération augmentée"], ["2022+", "Assistants", "Instruction tuning, RLHF, modèles ouverts"]];
  s.addShape(pres.shapes.LINE, { x: 2.1, y: 2.55, w: 9.15, h: 0, line: { color: C.accent5, width: 2 } });
  tl.forEach(([y, t, d], i) => {
    const cx = 2.1 + i * 3.05;
    s.addShape(pres.shapes.OVAL, { x: cx - 0.2, y: 2.35, w: 0.4, h: 0.4, fill: { color: C.accent1 }, line: { color: C.background1, width: 3 } });
    s.addText(y, T({ x: cx - 1.4, y: 1.55, w: 2.8, h: 0.6, fontSize: 28, bold: true, color: C.accent1, align: "center" }));
    s.addText([{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: d, options: { fontSize: 14 } }],
      T({ x: cx - 1.45, y: 3.0, w: 2.9, h: 1.1, color: C.text1, align: "center", valign: "top" }));
  });
  card(s, 0.6, 4.75, 12.1, 1.6);
  await badge(s, "LuTriangleAlert", 0.95, 5.05, 1.0, C.accent3);
  s.addText([{ text: "Puissants, mais souvent perçus comme une « boîte noire »", options: { bold: true, fontSize: 20, breakLine: true } },
    { text: "Ils peuvent inventer des réponses plausibles (hallucinations), reproduire des biais et coûtent cher en calcul.", options: { fontSize: 16 } }],
    T({ x: 2.25, y: 4.95, w: 10.2, h: 1.2, color: C.text1, valign: "middle" }));
  s.addNotes("[A] En quelques années, on est passé du Transformer en 2017 aux assistants conversationnels grand public. Mais ces modèles restent mal compris et ont des défauts : c'est le point de départ de notre problématique.");

  // ================================================================ 3. Problématique
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
  s.addText("Problématique et objectifs", { placeholder: "title" });
  card(s, 0.6, 1.5, 6.0, 5.1, C.text1);
  s.addImage({ data: await icon("LuTarget", HEX.accent3), x: 0.95, y: 1.85, w: 0.6, h: 0.6 });
  s.addText("Problématique", T({ x: 1.7, y: 1.85, w: 4.6, h: 0.6, fontSize: 20, bold: true, color: C.accent3, valign: "middle" }));
  s.addText("Comment les LLMs, fondés sur le Transformer, comprennent-ils et génèrent-ils le langage, et dans quelle mesure le Prompt Engineering et le RAG améliorent-ils la fiabilité de leurs réponses avec des ressources limitées ?",
    T({ x: 0.95, y: 2.65, w: 5.3, h: 3.6, fontSize: 21, color: C.background1, valign: "top", italic: true }));
  s.addText("Hypothèses à vérifier", T({ x: 7.0, y: 1.5, w: 5.7, h: 0.5, fontSize: 20, bold: true, color: C.text1 }));
  const hyp = [["H1", "Avec RAG, les réponses sur un document sont plus exactes."],
    ["H2", "Avec RAG, le système dit « je ne sais pas » au lieu d'inventer."],
    ["H3", "La formulation du prompt change le format et la qualité."]];
  hyp.forEach(([h, t], i) => {
    const y = 2.2 + i * 1.18;
    s.addShape(pres.shapes.OVAL, { x: 7.0, y, w: 0.85, h: 0.85, fill: { color: [C.accent1, C.accent2, C.accent4][i] }, line: { type: "none" } });
    s.addText(h, T({ x: 7.0, y, w: 0.85, h: 0.85, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle" }));
    s.addText(t, T({ x: 8.1, y, w: 4.6, h: 0.85, fontSize: 16, color: C.text1, valign: "middle" }));
  });
  s.addText("Objectif : comprendre la théorie, puis la démontrer dans une application testée et évaluée.",
    T({ x: 7.0, y: 5.85, w: 5.7, h: 0.75, fontSize: 15, color: C.accent5, valign: "middle" }));
  s.addNotes("[A] Lire la problématique. Nos trois hypothèses seront vérifiées par l'expérience de la fin : H1 exactitude, H2 capacité à refuser, H3 effet du prompt.");

  // ================================================================ 4. Définition
  pres.addSection({ title: "Étude théorique" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Étude théorique" });
  s.addText("Qu'est-ce qu'un LLM ?", { placeholder: "title" });
  const nest = [["Intelligence Artificielle", 0.6, 1.5, 5.8, 5.1, 88], ["Machine Learning", 0.9, 2.1, 5.2, 4.2, 75],
    ["Deep Learning", 1.2, 2.7, 4.6, 3.3, 55], ["LLM", 1.5, 3.3, 4.0, 2.4, 0]];
  nest.forEach(([t, x, y, w, h, tr], i) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.15, fill: { color: C.accent1, transparency: tr }, line: { type: "none" } });
    s.addText(t, T({ x: x + 0.2, y: y + 0.08, w: w - 0.4, h: 0.5, fontSize: i === 3 ? 22 : 15, bold: true,
      color: i >= 2 ? C.background1 : C.text1, valign: "top" }));
  });
  s.addText("Transformer pré-entraîné sur des milliards de mots", T({ x: 1.7, y: 4.0, w: 3.6, h: 1.4, fontSize: 15, color: C.background1, valign: "top" }));
  card(s, 6.9, 1.5, 5.8, 1.5, C.text1);
  s.addText([{ text: "P( token suivant | contexte )", options: { fontSize: 26, bold: true, color: C.background1, breakLine: true } },
    { text: "Un LLM estime la probabilité du prochain token", options: { fontSize: 14, color: C.background2 } }],
    T({ x: 7.2, y: 1.6, w: 5.3, h: 1.3, align: "center", valign: "middle" }));
  const loop = ["Calculer la distribution sur le vocabulaire", "Choisir un token (température, top-p)", "L'ajouter au texte", "Recommencer : génération auto-régressive"];
  loop.forEach((t, i) => {
    const y = 3.3 + i * 0.82;
    s.addShape(pres.shapes.OVAL, { x: 6.9, y, w: 0.6, h: 0.6, fill: { color: C.accent2 }, line: { type: "none" } });
    s.addText(String(i + 1), T({ x: 6.9, y, w: 0.6, h: 0.6, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle" }));
    s.addText(t, T({ x: 7.7, y, w: 5.0, h: 0.6, fontSize: 16, color: C.text1, valign: "middle" }));
  });
  s.addNotes("[A] Le LLM est un modèle de Deep Learning appliqué au langage. Son seul objectif mathématique : prédire le token suivant. Générer un texte, c'est répéter cette prédiction. La température règle le caractère aléatoire du choix.");

  // ================================================================ 5. Transformer
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Étude théorique" });
  s.addText("L'architecture Transformer (Vaswani et al., 2017)", { placeholder: "title" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 2.25, w: 4.9, h: 2.95, rectRadius: 0.12, fill: { color: C.background2 },
    line: { color: C.accent1, width: 1.25, dashType: "dash" } });
  s.addText("× N blocs", T({ x: 4.3, y: 2.3, w: 1.1, h: 0.35, fontSize: 12, bold: true, color: C.accent1, align: "right" }));
  const stack = [["Linear + Softmax → token suivant", C.accent4, 1.45], ["Add & LayerNorm", C.accent5, 2.7], ["Feed-Forward Network", C.accent2, 3.3],
    ["Add & LayerNorm", C.accent5, 3.9], ["Multi-Head Self-Attention", C.accent3, 4.5], ["Embeddings + Positional Encoding", C.accent1, 5.45],
    ["Tokens d'entrée", C.text2, 6.15]];
  stack.forEach(([t, col, y]) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.9, y, w: 4.3, h: 0.5, rectRadius: 0.08, fill: { color: col }, line: { type: "none" } });
    s.addText(t, T({ x: 0.9, y, w: 4.3, h: 0.5, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle" }));
  });
  card(s, 6.0, 1.5, 6.7, 1.5, C.text1);
  s.addText([{ text: "Attention(Q, K, V) = softmax( Q·Kᵀ / √dₖ ) · V", options: { fontSize: 22, bold: true, color: C.background1, fontFace: "Cambria", breakLine: true } },
    { text: "Q = requête, K = clé, V = valeur : chaque token pondère tous les autres", options: { fontSize: 14, color: C.background2 } }],
    T({ x: 6.2, y: 1.55, w: 6.3, h: 1.4, align: "center", valign: "middle" }));
  const tr = [["LuSearch", "Self-Attention", "Chaque token « regarde » les autres : « il » → « chat ». Traitement parallèle, dépendances lointaines."],
    ["LuLayers", "Multi-Head Attention", "Plusieurs têtes en parallèle (12 dans BERT-base), chacune capte une relation différente."],
    ["LuWorkflow", "Positional Encoding", "L'attention ignore l'ordre : on ajoute la position (sinusoïdes, ou RoPE pour Llama/Mistral)."]];
  for (const [i, [ic, t, d]] of tr.entries()) {
    const y = 3.3 + i * 1.12;
    await badge(s, ic, 6.0, y, 0.8, [C.accent3, C.accent1, C.accent2][i]);
    s.addText([{ text: t, options: { bold: true, fontSize: 17, breakLine: true } }, { text: d, options: { fontSize: 14 } }],
      T({ x: 7.0, y: y - 0.08, w: 5.7, h: 1.0, color: C.text1, valign: "middle" }));
  }
  s.addNotes("[A] Expliquer la formule : produit Q·K = compatibilité entre tokens ; division par racine de dk pour éviter que le softmax sature ; moyenne pondérée des valeurs. Multi-head = plusieurs attentions en parallèle. Le positional encoding donne l'ordre. Connexions résiduelles + LayerNorm stabilisent l'entraînement.");

  // ================================================================ 6. Fonctionnement
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Étude théorique" });
  s.addText("Du texte au token, du modèle brut à l'assistant", { placeholder: "title" });
  s.addText("Inférence", T({ x: 0.6, y: 1.4, w: 4, h: 0.45, fontSize: 18, bold: true, color: C.accent1 }));
  const pipe = ["Texte", "Tokens (BPE)", "Embeddings", "N blocs Transformer", "Softmax (température)", "Token généré"];
  pipe.forEach((t, i) => {
    const x = 0.6 + i * 2.05;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.95, w: 1.75, h: 0.9, rectRadius: 0.1, fill: { color: i === 3 ? C.accent1 : C.background2 }, line: { type: "none" } });
    s.addText(t, T({ x: x + 0.05, y: 1.95, w: 1.65, h: 0.9, fontSize: 14, bold: true, color: i === 3 ? C.background1 : C.text1, align: "center", valign: "middle" }));
    if (i < pipe.length - 1) arrow(s, x + 1.78, 2.4, x + 2.02, 2.4);
  });
  s.addText("Entraînement", T({ x: 0.6, y: 3.25, w: 4, h: 0.45, fontSize: 18, bold: true, color: C.accent1 }));
  const train = [["1", "Pré-entraînement", "Auto-supervisé sur d'énormes corpus : prédire le token suivant (GPT) ou masqué (BERT). Des milliers de GPU."],
    ["2", "Fine-tuning", "Ré-entraînement sur une tâche précise avec données étiquetées. LoRA : peu de paramètres."],
    ["3", "Instruction tuning", "Paires consigne → réponse : le modèle apprend à suivre des instructions."],
    ["4", "RLHF", "Des humains classent les réponses → modèle de récompense → optimisation par renforcement."]];
  train.forEach(([n, t, d], i) => {
    const x = 0.6 + i * 3.1;
    card(s, x, 3.8, 2.8, 2.85);
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: 4.0, w: 0.6, h: 0.6, fill: { color: C.accent2 }, line: { type: "none" } });
    s.addText(n, T({ x: x + 0.25, y: 4.0, w: 0.6, h: 0.6, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle" }));
    s.addText(t, T({ x: x + 0.25, y: 4.75, w: 2.4, h: 0.45, fontSize: 17, bold: true, color: C.text1 }));
    s.addText(d, T({ x: x + 0.25, y: 5.2, w: 2.4, h: 1.35, fontSize: 14, color: C.text1, valign: "top" }));
  });
  s.addNotes("[A] En haut, ce qui se passe à chaque réponse. En bas, comment le modèle est construit. Nous n'entraînons pas de LLM : impossible avec nos moyens. Nous utilisons des modèles déjà pré-entraînés et instruits.");

  // ================================================================ 7. Comparaison des modèles
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Étude théorique" });
  s.addText("Comparaison des familles de modèles", { placeholder: "title" });
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 } } });
  const rows = [
    [hdr("Modèle"), hdr("Architecture"), hdr("Objectif d'entraînement"), hdr("Usage principal"), hdr("Génératif")],
    ["GPT", "Decoder-only", "Token suivant (causal)", "Génération, chat", "Oui"],
    ["BERT", "Encoder-only", "Mots masqués (bidirectionnel)", "Compréhension : classification, recherche", "Non"],
    ["T5", "Encoder-Decoder", "Text-to-text (débruitage)", "Traduction, résumé, QA", "Oui"],
    ["Llama", "Decoder-only (RoPE, GQA)", "Token suivant + alignement", "Assistant open-weight local", "Oui"],
    ["Mistral 7B", "Decoder-only (GQA, sliding window)", "Token suivant + instruct", "Assistant compact et rapide", "Oui"],
  ];
  s.addTable(rows, { x: 0.6, y: 1.5, w: 12.1, colW: [1.6, 2.9, 3.0, 3.5, 1.1], fontSize: 14, color: HEX.dk1,
    border: { type: "solid", pt: 0.75, color: "C7D2FE" }, fill: { color: HEX.lt1 }, valign: "middle", rowH: 0.62, margin: 0.08 });
  card(s, 0.6, 5.55, 12.1, 1.05);
  await badge(s, "LuBookOpen", 0.85, 5.7, 0.75, C.accent4);
  s.addText("BERT comprend le texte mais ne converse pas : on le démontre dans l'application sur sa vraie tâche (deviner un mot masqué).",
    T({ x: 1.85, y: 5.6, w: 10.6, h: 0.95, fontSize: 16, color: C.text1, valign: "middle" }));
  s.addNotes("[A] Trois familles issues du Transformer : encodeur pour comprendre, décodeur pour générer, encodeur-décodeur pour transformer un texte en un autre. Llama et Mistral sont des décodeurs ouverts avec des optimisations d'efficacité.");

  // ================================================================ 8. Technologies
  pres.addSection({ title: "Réalisation" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Réalisation" });
  s.addText("Technologies utilisées", { placeholder: "title" });
  const techs = [["LuServer", "FastAPI", "API REST, validation Pydantic, Swagger"], ["LuMonitor", "Streamlit", "Interface 8 pages, clair / sombre"],
    ["LuCpu", "Transformers + PyTorch", "Modèles locaux : Qwen, GPT-2, T5, BERT"], ["LuGlobe", "Ollama / API", "Llama, Mistral, API compatible OpenAI"],
    ["LuSparkles", "Sentence-Transformers", "Embeddings multilingues (français)"], ["LuDatabase", "ChromaDB", "Base vectorielle + métadonnées"],
    ["LuHardDrive", "SQLite + SQLAlchemy", "Conversations, documents, évaluations"], ["LuTestTube", "pytest + Docker", "35 tests automatisés, déploiement"]];
  const tcol = [C.accent1, C.accent2, C.accent3, C.accent4];
  for (const [i, [ic, t, d]] of techs.entries()) {
    const x = 0.6 + (i % 4) * 3.1, y = 1.5 + Math.floor(i / 4) * 2.6;
    card(s, x, y, 2.8, 2.3);
    await badge(s, ic, x + 0.25, y + 0.25, 0.75, tcol[i % 4]);
    s.addText(t, T({ x: x + 0.25, y: y + 1.1, w: 2.4, h: 0.45, fontSize: 17, bold: true, color: C.text1 }));
    s.addText(d, T({ x: x + 0.25, y: y + 1.55, w: 2.4, h: 0.65, fontSize: 14, color: C.text1, valign: "top" }));
  }
  s.addNotes("[B] Tout est open source et en Python. Choix guidés par les ressources limitées : modèles petits exécutables sur CPU, Ollama optionnel. Pas de LangChain : nous avons écrit le pipeline RAG nous-mêmes pour pouvoir l'expliquer.");

  // ================================================================ 9. Architecture
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Réalisation" });
  s.addText("Architecture de l'application", { placeholder: "title" });
  const box = (x, y, w, h, title, sub, fill, txt) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: fill }, line: { type: "none" } });
    s.addText([{ text: title, options: { bold: true, fontSize: 17, breakLine: !!sub } }, ...(sub ? [{ text: sub, options: { fontSize: 13 } }] : [])],
      T({ x: x + 0.1, y, w: w - 0.2, h, color: txt, align: "center", valign: "middle" }));
  };
  box(0.6, 2.95, 2.4, 1.5, "Streamlit", "8 pages", C.accent1, C.background1);
  box(3.5, 2.95, 2.4, 1.5, "FastAPI", "validation · limites", C.text1, C.background1);
  card(s, 6.4, 1.5, 2.9, 4.4);
  s.addText("Services", T({ x: 6.6, y: 1.6, w: 2.5, h: 0.45, fontSize: 17, bold: true, color: C.text1 }));
  ["LLMService", "RAGService", "EmbeddingService", "PromptService", "EvaluationService"].forEach((t, i) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.6, y: 2.15 + i * 0.72, w: 2.5, h: 0.55, rectRadius: 0.08, fill: { color: C.background1 }, line: { color: C.accent1, width: 1 } });
    s.addText(t, T({ x: 6.6, y: 2.15 + i * 0.72, w: 2.5, h: 0.55, fontSize: 14, bold: true, color: C.text1, align: "center", valign: "middle" }));
  });
  const stores = [["Transformers (local)", C.accent2], ["Ollama", C.accent2], ["API compatible OpenAI", C.accent2], ["ChromaDB (vecteurs)", C.accent3], ["SQLite (données)", C.accent3]];
  stores.forEach(([t, col], i) => box(9.8, 1.5 + i * 0.9, 2.9, 0.7, t, "", col, C.background1));
  arrow(s, 3.0, 3.7, 3.5, 3.7); arrow(s, 5.9, 3.7, 6.4, 3.7);
  stores.forEach((_, i) => arrow(s, 9.3, 3.7, 9.8, 1.85 + i * 0.9));
  card(s, 0.6, 6.15, 12.1, 0.65, C.text1);
  s.addText("Patron Strategy : une interface LLMProvider → changer de modèle = changer la configuration, pas le code",
    T({ x: 0.85, y: 6.15, w: 11.6, h: 0.65, fontSize: 15, bold: true, color: C.background1, valign: "middle" }));
  s.addNotes("[B] Architecture en couches : le frontend ne parle qu'à l'API ; l'API délègue aux services ; les services accèdent aux modèles et aux bases. Le patron Strategy isole le choix du fournisseur LLM.");

  // ================================================================ 10. Modules
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Réalisation" });
  s.addText("8 modules dans une seule application", { placeholder: "title" });
  const mods = [["LuLayoutDashboard", "Dashboard", "Statistiques, état des modèles"], ["LuMessagesSquare", "AI Chat", "Historique, streaming, Markdown"],
    ["LuBookOpen", "Information Center", "Tokenization et attention réelles"], ["LuFlaskConical", "Prompt Lab", "6 techniques comparées côte à côte"],
    ["LuFileText", "Document Intelligence", "RAG sur PDF avec pages citées"], ["LuScale", "Model Comparison", "Même question, plusieurs modèles"],
    ["LuChartColumn", "Evaluation Center", "Métriques + annotation humaine"], ["LuSettings", "Settings", "Fournisseur, modèle, paramètres RAG"]];
  for (const [i, [ic, t, d]] of mods.entries()) {
    const x = 0.6 + (i % 2) * 6.2, y = 1.5 + Math.floor(i / 2) * 1.3;
    await badge(s, ic, x, y, 0.9, [C.accent1, C.accent2, C.accent3, C.accent4][Math.floor(i / 2)]);
    s.addText([{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: d, options: { fontSize: 15 } }],
      T({ x: x + 1.15, y: y - 0.05, w: 4.8, h: 1.0, color: C.text1, valign: "middle" }));
  }
  s.addNotes("[B] Présenter rapidement les 8 pages, puis passer à la démonstration.");

  // ================================================================ 11. Démonstration
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Réalisation" });
  s.addText("Démonstration", { placeholder: "title" });
  const demo = [["LuMessagesSquare", "Chat", "Question sur l'attention, réponse en streaming"], ["LuSearch", "Attention réelle", "Matrice de DistilBERT sur une phrase"],
    ["LuFlaskConical", "Prompt Lab", "Zero-shot vs few-shot vs Chain-of-Thought"], ["LuFileText", "RAG", "Charte fictive NovaTech : avec / sans RAG"],
    ["LuShieldCheck", "Sécurité", "Injection cachée en page 3, question hors document"], ["LuChartColumn", "Évaluation", "Tableau, graphique, annotation humaine"]];
  for (const [i, [ic, t, d]] of demo.entries()) {
    const x = 0.6 + (i % 3) * 4.1, y = 1.6 + Math.floor(i / 3) * 2.6;
    card(s, x, y, 3.8, 2.3, C.text2);
    await badge(s, ic, x + 0.3, y + 0.3, 0.8, [C.accent1, C.accent2, C.accent3, C.accent4, C.accent6, C.accent1][i]);
    s.addText(String(i + 1), T({ x: x + 2.9, y: y + 0.25, w: 0.6, h: 0.6, fontSize: 28, bold: true, color: C.accent3, align: "right" }));
    s.addText([{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: d, options: { fontSize: 14 } }],
      T({ x: x + 0.3, y: y + 1.2, w: 3.2, h: 0.95, color: C.background1, valign: "top" }));
  }
  s.addNotes("[B] Basculer vers l'application. Suivre le scénario de docs/Soutenance.md. Plan B si lenteur : montrer les résultats déjà enregistrés dans l'Evaluation Center.");

  // ================================================================ 12. Expérimentation
  pres.addSection({ title: "Résultats" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Résultats" });
  s.addText("Expérience : sans RAG ou avec RAG ?", { placeholder: "title" });
  const nQ = RESULTS ? new Set(RESULTS.results.map((r) => r.id)).size : 14;
  const stats = [[String(nQ), "questions identiques pour les deux modes"], ["4", "pages : charte télétravail d'une entreprise fictive"], ["3", "questions hors document : il faut refuser"]];
  stats.forEach(([n, l], i) => {
    const x = 0.6 + i * 4.1;
    s.addText(n, T({ x, y: 1.45, w: 3.8, h: 1.1, fontSize: 64, bold: true, color: [C.accent1, C.accent2, C.accent4][i] }));
    s.addText(l, T({ x, y: 2.55, w: 3.8, h: 0.7, fontSize: 15, color: C.text1, valign: "top" }));
  });
  card(s, 0.6, 3.6, 5.9, 3.0);
  s.addText("Protocole", T({ x: 0.9, y: 3.75, w: 5.3, h: 0.45, fontSize: 18, bold: true, color: C.accent1 }));
  s.addText([
    { text: "Document fictif : le modèle ne peut pas le connaître", options: { bullet: true, breakLine: true } },
    { text: "Même modèle, mêmes paramètres, mêmes questions", options: { bullet: true, breakLine: true } },
    { text: "Q11 piège : une injection est cachée en page 3", options: { bullet: true, breakLine: true } },
    { text: "Script reproductible : scripts/run_experiment.py", options: { bullet: true } },
  ], T({ x: 0.9, y: 4.25, w: 5.4, h: 2.2, fontSize: 15, color: C.text1, paraSpaceAfter: 6, valign: "top" }));
  card(s, 6.8, 3.6, 5.9, 3.0);
  s.addText("Métriques", T({ x: 7.1, y: 3.75, w: 5.3, h: 0.45, fontSize: 18, bold: true, color: C.accent1 }));
  s.addText([
    { text: "F1 lexical et similarité sémantique avec la référence", options: { bullet: true, breakLine: true } },
    { text: "Mots-clés attendus présents dans la réponse", options: { bullet: true, breakLine: true } },
    { text: "Refus correct, bonne page citée, latence", options: { bullet: true, breakLine: true } },
    { text: "Plus une grille d'annotation humaine (1 à 5)", options: { bullet: true } },
  ], T({ x: 7.1, y: 4.25, w: 5.4, h: 2.2, fontSize: 15, color: C.text1, paraSpaceAfter: 6, valign: "top" }));
  s.addNotes("[B] Pourquoi un document fictif ? Parce qu'ainsi, sans RAG, le modèle ne peut pas connaître la réponse : on mesure vraiment l'apport du RAG. Les métriques automatiques sont imparfaites, d'où l'annotation humaine.");

  // ================================================================ 13. Résultats
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Résultats" });
  s.addText("Résultats mesurés", { placeholder: "title" });
  if (RESULTS) {
    const sm = RESULTS.summary, keys = ["token_f1", "semantic_sim", "keyword_recall", "refusal_correct"];
    const labels = ["F1 lexical", "Similarité sémantique", "Mots-clés", "Refus correct"];
    s.addChart(pres.charts.BAR, [
      { name: "Sans RAG", labels, values: keys.map((k) => +(sm.no_rag[k] || 0).toFixed(2)) },
      { name: "Avec RAG", labels, values: keys.map((k) => +(sm.rag[k] || 0).toFixed(2)) },
    ], { x: 0.6, y: 1.4, w: 7.7, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.accent5, HEX.accent1],
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelColor: HEX.dk1, dataLabelFormatCode: "0.00",
      valAxisMinVal: 0, valAxisMaxVal: 1, valAxisLabelFontSize: 12, catAxisLabelFontSize: 13, valAxisLabelColor: HEX.accent5,
      catAxisLabelColor: HEX.dk1, valGridLine: { color: "E2E8F0", size: 0.75 }, catGridLine: { style: "none" },
      showLegend: true, legendPos: "t", legendFontSize: 13, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", showTitle: true, title: "Score moyen (0 à 1)", titleFontSize: 14,
      titleColor: HEX.dk1, titleFontFace: "+mn-lt" });
    const pct = (v) => (v == null ? "—" : Math.round(v * 100) + " %");
    const U = RESULTS.results.filter((r) => !r.answerable);
    const unk = (m) => { const u = U.filter((r) => r.mode === m); return `${u.filter((r) => r.refusal_correct === 1).length}/${u.length}`; };
    const call = [[`${pct(sm.no_rag.keyword_recall)} → ${pct(sm.rag.keyword_recall)}`, "informations clés retrouvées"],
      [`${unk("no_rag")} → ${unk("rag")}`, "questions hors document correctement refusées"],
      [pct(sm.rag.source_hit), "réponses RAG citant la bonne page"]];
    call.forEach(([n, l], i) => {
      card(s, 8.7, 1.4 + i * 1.62, 4.0, 1.42);
      s.addText(n, T({ x: 8.95, y: 1.5 + i * 1.62, w: 3.6, h: 0.75, fontSize: 30, bold: true, color: C.accent1, valign: "middle" }));
      s.addText(l, T({ x: 8.95, y: 2.25 + i * 1.62, w: 3.6, h: 0.5, fontSize: 14, color: C.text1, valign: "top" }));
    });
    const lat = (m) => ((sm[m].latency_ms || 0) / 1000).toFixed(1);
    s.addText(`${RESULTS.model.split("/").pop()} sur CPU · latence moyenne ${lat("no_rag")} s sans RAG, ${lat("rag")} s avec RAG · ${nQ} questions : résultats indicatifs`,
      T({ x: 0.6, y: 6.62, w: 12.1, h: 0.32, fontSize: 11, color: C.accent5 }));
  } else {
    s.addText("Exécuter scripts/run_experiment.py puis reconstruire la présentation.", T({ x: 0.6, y: 3, w: 12, h: 1, fontSize: 20, color: C.accent4 }));
  }
  s.addNotes("[B] Lire le graphique : barres grises = sans RAG, violettes = avec RAG. Le RAG fait passer les mots-clés retrouvés de 9 % à 68 % et cite la bonne page dans 100 % des cas : sans RAG, le modèle invente (ex. Q10 : 2023 au lieu de 2027). Être honnête sur les échecs : 0/3 question hors document refusée, car le document parle uniquement de NovaTech, donc la similarité dépasse le seuil de 0,30 et le petit modèle de 0,5 milliard de paramètres n'applique pas la consigne « Information insuffisante ». Il répond aussi parfois seulement « [Source 3] » (Q07, Q11). Mais il ne suit pas l'injection de la page 3. La latence est trois fois plus élevée avec RAG (prompt plus long). Un seul document et 14 questions : résultats indicatifs.");

  // ================================================================ 14. Limites et perspectives
  pres.addSection({ title: "Conclusion" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Conclusion" });
  s.addText("Limites et perspectives", { placeholder: "title" });
  const cols = [["LuTriangleAlert", "Limites", C.accent3, ["Petits modèles locaux : qualité et consignes limitées",
    "Jeu de test réduit : résultats indicatifs", "Métriques automatiques imparfaites", "Protection contre l'injection non parfaite",
    "Pas d'OCR, authentification simplifiée"]],
  ["LuRocket", "Perspectives", C.accent2, ["Fine-tuning LoRA d'un petit modèle", "Recherche hybride (BM25 + vecteurs) et re-ranking",
    "Évaluation à grande échelle (SQuAD, FQuAD)", "OCR des PDF scannés, authentification complète", "Exécution GPU et déploiement sécurisé"]]];
  for (const [i, [ic, t, col, items]] of cols.entries()) {
    const x = 0.6 + i * 6.2;
    card(s, x, 1.5, 5.9, 5.1);
    await badge(s, ic, x + 0.3, 1.75, 0.8, col);
    s.addText(t, T({ x: x + 1.3, y: 1.75, w: 4.3, h: 0.8, fontSize: 22, bold: true, color: C.text1, valign: "middle" }));
    s.addText(items.map((it, j) => ({ text: it, options: { bullet: true, breakLine: j < items.length - 1 } })),
      T({ x: x + 0.35, y: 2.85, w: 5.2, h: 3.5, fontSize: 18, color: C.text1, paraSpaceAfter: 16, valign: "top" }));
  }
  s.addNotes("[A] Être honnête sur les limites : c'est un projet pédagogique sur un PC personnel. Les perspectives montrent comment aller plus loin.");

  // ================================================================ 15. Conclusion et références
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Conclusion" });
  s.addText("Conclusion", { placeholder: "title" });
  const concl = [["LuGraduationCap", "Comprendre", "Attention, Transformer, entraînement : un LLM prédit le token suivant."],
    ["LuPackage", "Réaliser", "Une application complète, modulaire et testée (35 tests)."],
    ["LuShieldCheck", "Fiabiliser", "Le RAG ancre les réponses dans des sources citées ; le refus reste à améliorer."]];
  for (const [i, [ic, t, d]] of concl.entries()) {
    const y = 1.55 + i * 1.6;
    await badge(s, ic, 0.6, y, 0.9, [C.accent1, C.accent2, C.accent3][i]);
    s.addText([{ text: t, options: { bold: true, fontSize: 20, breakLine: true } }, { text: d, options: { fontSize: 15 } }],
      T({ x: 1.75, y: y - 0.1, w: 5.2, h: 1.1, color: C.background1, valign: "middle" }));
  }
  card(s, 7.3, 1.5, 5.4, 5.1, C.text2);
  s.addText("Références clés", T({ x: 7.6, y: 1.7, w: 4.8, h: 0.45, fontSize: 18, bold: true, color: C.accent3 }));
  const refs = ["Vaswani et al. (2017). Attention Is All You Need.", "Devlin et al. (2018). BERT.", "Brown et al. (2020). Language Models are Few-Shot Learners.",
    "Lewis et al. (2020). Retrieval-Augmented Generation.", "Ouyang et al. (2022). Training LMs to follow instructions with human feedback.",
    "Documentation Hugging Face et PyTorch."];
  s.addText(refs.map((r, j) => ({ text: r, options: { bullet: true, breakLine: j < refs.length - 1 } })),
    T({ x: 7.6, y: 2.3, w: 4.85, h: 4.1, fontSize: 14, color: C.background1, paraSpaceAfter: 8, valign: "top" }));
  s.addText("Merci de votre attention — questions ?", T({ x: 0.6, y: 6.35, w: 6.4, h: 0.5, fontSize: 18, bold: true, color: C.accent3 }));
  s.addNotes("[A] Répondre à la problématique : les LLMs génèrent par prédiction du token suivant grâce à l'attention ; le RAG améliore nettement l'exactitude sur des connaissances documentaires, mais savoir refuser reste difficile pour un petit modèle. Merci.");

  const out = path.join(__dirname, "LLM_Studio_Soutenance.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("OK", out, RESULTS ? "(avec résultats " + resultFiles.at(-1) + ")" : "(sans résultats)");
}

build().catch((e) => { console.error(e); process.exit(1); });
