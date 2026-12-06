"""Module 1 : AI Chat Assistant."""
import streamlit as st

from components import api
from components.ui import model_picker, page_header, show_error

page_header("💬 AI Chat Assistant", "Conversation avec un LLM — historique sauvegardé dans SQLite.")

try:
    conversations = api.get("/api/conversations")
except api.APIError as exc:
    show_error(exc)
    st.stop()

with st.sidebar:
    st.markdown("### Conversations")
    if st.button("➕ Nouvelle conversation", use_container_width=True):
        conv = api.post("/api/conversations")
        st.session_state.conv_id = conv["id"]
        st.rerun()
    for c in conversations:
        cols = st.columns([5, 1])
        label = ("▶ " if c["id"] == st.session_state.get("conv_id") else "") + c["title"]
        if cols[0].button(label, key=f"open_{c['id']}", use_container_width=True):
            st.session_state.conv_id = c["id"]
            st.rerun()
        if cols[1].button("🗑", key=f"del_{c['id']}", help="Supprimer"):
            api.delete(f"/api/conversations/{c['id']}")
            if st.session_state.get("conv_id") == c["id"]:
                st.session_state.pop("conv_id")
            st.rerun()

with st.expander("Modèle utilisé pour cette conversation", expanded=False):
    provider, model = model_picker("chat")

ids = {c["id"] for c in conversations}
if st.session_state.get("conv_id") not in ids:
    if conversations:
        st.session_state.conv_id = conversations[0]["id"]
    else:
        st.session_state.conv_id = api.post("/api/conversations")["id"]
conv_id = st.session_state.conv_id

for m in api.get(f"/api/conversations/{conv_id}/messages"):
    with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🧠"):
        st.markdown(m["content"])
        if m["role"] == "assistant" and m.get("latency_ms"):
            st.caption(f"{m['provider']} · {m['model']} · {m['latency_ms'] / 1000:.1f} s")

if prompt := st.chat_input("Posez votre question sur les LLMs, le ML, ou tout autre sujet…"):
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(prompt)
    with st.chat_message("assistant", avatar="🧠"):
        try:
            st.write_stream(api.stream(f"/api/conversations/{conv_id}/messages/stream",
                                       {"content": prompt, "provider": provider, "model": model}))
        except api.APIError as exc:
            show_error(exc)
            st.stop()
    st.rerun()
