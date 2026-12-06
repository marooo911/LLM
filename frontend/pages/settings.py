"""Settings : fournisseur, modèle, paramètres de génération et du RAG."""
import streamlit as st

from components import api
from components.ui import page_header, show_error

page_header("⚙️ Settings", "Les changements s'appliquent immédiatement et sont conservés au redémarrage.")

h = api.health()
if not h:
    st.error("Backend injoignable.")
    st.stop()
rt = h["runtime"]
providers = list(h["providers"])

st.markdown("### Modèle de langage")
provider = st.selectbox("Fournisseur", providers, index=providers.index(rt["provider"]) if rt["provider"] in providers else 0,
                        format_func=lambda p: f"{p} {'🟢' if h['providers'][p]['available'] else '🔴'}")
known = h["providers"][provider]["models"]
model = st.selectbox("Modèle", known + ["(autre…)"],
                     index=known.index(rt["model"]) if rt["model"] in known else 0) if known else "(autre…)"
if model == "(autre…)":
    model = st.text_input("Nom du modèle", rt["model"] if rt["provider"] == provider else "")

c1, c2 = st.columns(2)
temperature = c1.slider("Température", 0.0, 1.5, float(rt["temperature"]), 0.05,
                        help="Contrôle l'aléatoire de l'échantillonnage des tokens.")
max_tokens = c2.slider("Tokens maximum en sortie", 64, 2048, int(rt["max_tokens"]), 32)

st.markdown("### RAG")
c3, c4 = st.columns(2)
top_k = c3.slider("Nombre de passages récupérés (top-k)", 1, 10, int(rt["top_k"]))
min_rel = c4.slider("Seuil de pertinence minimal (cosinus)", 0.0, 0.9, float(rt["min_relevance"]), 0.05,
                    help="En dessous, un passage est ignoré ; si aucun ne passe, le système répond "
                         "« information insuffisante » sans appeler le LLM.")

if st.button("Enregistrer", type="primary"):
    try:
        api.put("/api/settings", json={"provider": provider, "model": model, "temperature": temperature,
                                       "max_tokens": max_tokens, "top_k": top_k, "min_relevance": min_rel})
        api.health.clear()
        st.success("Paramètres enregistrés.")
        st.rerun()
    except api.APIError as exc:
        show_error(exc)

st.markdown("### Apparence")
st.info("Thème clair / sombre : menu **⋮** (en haut à droite) → **Settings** → **Theme**.")

with st.expander("Aide : installer d'autres modèles"):
    st.markdown("""
- **Ollama** (recommandé pour Llama et Mistral) : installez-le depuis ollama.com, puis
  `ollama pull llama3.2:1b` (~1,3 Go) et/ou `ollama pull mistral` (~4,1 Go).
- **API externe compatible OpenAI** : renseignez `OPENAI_BASE_URL`, `OPENAI_API_KEY` et `OPENAI_MODELS`
  dans le fichier `.env` (jamais dans le code), puis redémarrez le backend.
- **Hugging Face** : ajoutez un identifiant de modèle à `HF_MODELS` dans `.env`.
""")
