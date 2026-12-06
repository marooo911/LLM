"""Catalogue des modèles et démonstrations pédagogiques réelles :
tokenization, fill-mask (BERT) et matrices d'attention.

Les caractéristiques ci-dessous viennent des publications originales citées.
Aucun score de benchmark n'est reproduit ici : les comparaisons chiffrées de
l'application proviennent uniquement d'exécutions réelles (latence, métriques).
"""
from __future__ import annotations

import threading

from app.core.config import get_settings

CATALOG = [
    {
        "family": "GPT", "variant_demo": "openai-community/gpt2",
        "architecture": "Decoder-only (auto-régressif)",
        "objective": "Prédire le token suivant (modélisation causale du langage)",
        "attention": "Masquée (causale) : chaque token ne voit que les tokens précédents",
        "usage": "Génération de texte, chat (versions instruites), complétion",
        "generative": True,
        "reference": "Radford et al., 2018-2019 (GPT, GPT-2) ; Brown et al., 2020 (GPT-3, arXiv:2005.14165)",
        "demo_note": "GPT-2 (124 M paramètres) n'est pas instruit : il continue un texte, il ne suit pas d'instructions.",
    },
    {
        "family": "BERT", "variant_demo": "distilbert/distilbert-base-multilingual-cased",
        "architecture": "Encoder-only (bidirectionnel)",
        "objective": "Masked Language Modeling (deviner les mots masqués) + Next Sentence Prediction",
        "attention": "Bidirectionnelle : chaque token voit toute la phrase",
        "usage": "Compréhension : classification, NER, similarité, recherche. PAS un chatbot génératif.",
        "generative": False,
        "reference": "Devlin et al., 2018 (arXiv:1810.04805) ; DistilBERT : Sanh et al., 2019 (arXiv:1910.01108)",
        "demo_note": "Démontré sur sa vraie tâche : remplir un [MASK] et visualiser l'attention.",
    },
    {
        "family": "T5", "variant_demo": "google/flan-t5-small",
        "architecture": "Encoder-Decoder",
        "objective": "Text-to-text : toute tâche est formulée comme « texte en entrée → texte en sortie » "
                     "(pré-entraînement par débruitage de segments)",
        "attention": "Bidirectionnelle dans l'encodeur, causale dans le décodeur + attention croisée",
        "usage": "Traduction, résumé, question-réponse, classification sous forme textuelle",
        "generative": True,
        "reference": "Raffel et al., 2019 (arXiv:1910.10683) ; FLAN-T5 : Chung et al., 2022 (arXiv:2210.11416)",
        "demo_note": "FLAN-T5-small est petit et entraîné surtout en anglais : réponses courtes.",
    },
    {
        "family": "Llama", "variant_demo": "llama3.2 (via Ollama)",
        "architecture": "Decoder-only",
        "objective": "Prédiction du token suivant, puis instruction tuning et alignement (versions Instruct)",
        "attention": "Causale ; RoPE (positions rotatives), RMSNorm, SwiGLU, Grouped-Query Attention (Llama 2/3)",
        "usage": "Assistant conversationnel open-weight, exécutable localement",
        "generative": True,
        "reference": "Touvron et al., 2023 (arXiv:2302.13971) ; Grattafiori et al., 2024 — Llama 3 (arXiv:2407.21783)",
        "demo_note": "Nécessite Ollama (ex. `ollama pull llama3.2:1b`) ou une API.",
    },
    {
        "family": "Mistral", "variant_demo": "mistral (7B via Ollama) ou API Mistral",
        "architecture": "Decoder-only",
        "objective": "Prédiction du token suivant ; versions Instruct affinées",
        "attention": "Causale ; Grouped-Query Attention et Sliding Window Attention",
        "usage": "Assistant conversationnel open-weight, bon compromis taille/qualité",
        "generative": True,
        "reference": "Jiang et al., 2023 — Mistral 7B (arXiv:2310.06825)",
        "demo_note": "Nécessite Ollama (`ollama pull mistral`, ~4 Go) ou l'API Mistral.",
    },
    {
        "family": "Qwen (modèle local par défaut)", "variant_demo": "Qwen/Qwen2.5-0.5B-Instruct",
        "architecture": "Decoder-only",
        "objective": "Prédiction du token suivant + instruction tuning",
        "attention": "Causale ; RoPE, GQA",
        "usage": "Petit assistant exécutable sur CPU sans installation supplémentaire",
        "generative": True,
        "reference": "Qwen Team, 2024 — Qwen2.5 Technical Report (arXiv:2412.15115)",
        "demo_note": "0,5 milliard de paramètres : rapide sur CPU mais connaissances et raisonnement limités.",
    },
]


class PedagogyService:
    """Charge à la demande un petit modèle BERT pour les démonstrations."""

    def __init__(self, bert_model: str) -> None:
        self.bert_model = bert_model
        self._tokenizers: dict = {}
        self._mlm = None
        self._encoder = None
        self._lock = threading.Lock()

    def _tokenizer(self, name: str):
        with self._lock:
            if name not in self._tokenizers:
                from transformers import AutoTokenizer
                self._tokenizers[name] = AutoTokenizer.from_pretrained(name)
            return self._tokenizers[name]

    def tokenize(self, text: str, model_name: str) -> dict:
        tok = self._tokenizer(model_name)
        ids = tok(text, add_special_tokens=True)["input_ids"]
        tokens = tok.convert_ids_to_tokens(ids)
        return {"model": model_name, "tokens": tokens, "ids": ids, "count": len(ids),
                "characters": len(text)}

    def fill_mask(self, text: str, top_k: int = 5) -> list[dict]:
        import torch
        from transformers import AutoModelForMaskedLM
        tok = self._tokenizer(self.bert_model)
        masked = text.replace("[MASK]", tok.mask_token)
        if tok.mask_token not in masked:
            raise ValueError("La phrase doit contenir [MASK].")
        with self._lock:
            if self._mlm is None:
                self._mlm = AutoModelForMaskedLM.from_pretrained(self.bert_model).eval()
        enc = tok(masked, return_tensors="pt")
        with torch.no_grad():
            logits = self._mlm(**enc).logits
        pos = (enc["input_ids"][0] == tok.mask_token_id).nonzero()[0].item()
        probs = logits[0, pos].softmax(-1)
        top = probs.topk(top_k)
        return [{"token": tok.decode([int(i)]).strip(), "probability": round(float(p), 4)}
                for p, i in zip(top.values, top.indices)]

    def attention(self, text: str, layer: int = -1) -> dict:
        """Matrice d'attention (moyenne des têtes) d'une couche de DistilBERT."""
        import torch
        from transformers import AutoModel
        tok = self._tokenizer(self.bert_model)
        with self._lock:
            if self._encoder is None:
                self._encoder = AutoModel.from_pretrained(self.bert_model, attn_implementation="eager").eval()
        enc = tok(text, return_tensors="pt", truncation=True, max_length=32)
        with torch.no_grad():
            out = self._encoder(**enc, output_attentions=True)
        attn = out.attentions[layer][0]  # (têtes, n, n)
        tokens = tok.convert_ids_to_tokens(enc["input_ids"][0])
        return {"tokens": tokens, "layers": len(out.attentions), "heads": int(attn.shape[0]),
                "matrix": attn.mean(0).tolist(), "per_head": attn.tolist()}


_service: PedagogyService | None = None


def get_pedagogy_service() -> PedagogyService:
    global _service
    if _service is None:
        _service = PedagogyService(get_settings().bert_model)
    return _service
