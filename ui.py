import requests
import streamlit as st

API = "http://localhost:8000"

st.set_page_config(page_title="PyDemoRAG", page_icon="🔍")
st.title("PyDemoRAG")
st.caption("Lokales RAG System powered by Ollama + ChromaDB")

# --- Sidebar: Dokument hochladen ---
with st.sidebar:
    st.header("Dokument hochladen")
    uploaded_file = st.file_uploader("PDF oder TXT", type=["pdf", "txt"])
    if uploaded_file and st.button("Einspeisen"):
        with st.spinner("Indexiert..."):
            response = requests.post(
                f"{API}/ingest",
                files={"file": (uploaded_file.name, uploaded_file, uploaded_file.type)},
            )
        if response.ok:
            data = response.json()
            st.success(f"Fertig! {data['chunks_stored']} chunks gespeichert.")
        else:
            st.error(response.text)

# --- Hauptbereich: Fragen stellen ---
st.header("Stelle eine Frage")
question = st.text_input("Ihre Frage", placeholder="Was ist ein RAG?")
top_k = st.slider("Chunks zum einholen und analysieren", min_value=1, max_value=10, value=3)

if st.button("Fragen", disabled=not question):
    with st.spinner("Denkt nach..."):
        response = requests.post(
            f"{API}/query",
            json={"question": question, "top_k": top_k},
        )
    if response.ok:
        data = response.json()
        st.markdown("### Antwort")
        st.write(data["answer"])
        st.markdown("**Quellen:** " + ", ".join(data["sources"]))
        st.caption(f"Chunks benutzt: {data['chunks_used']}")
    elif response.status_code == 404:
        st.warning("Bisher wurden keine Dokumente indexiert. Lade zuerst eine Datei hoch.")
    else:
        st.error(response.text)