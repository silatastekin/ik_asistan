import streamlit as st
import requests
import os
from rag_engine import index_documents, index_single_file, search, get_db_stats

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"

st.set_page_config(
    page_title="Nova İK Asistanı",
    page_icon="🏢",
    layout="wide"
)

st.markdown("""
<style>
.main-header {
    background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
    color: white;
    padding: 2rem;
    border-radius: 12px;
    margin-bottom: 1.5rem;
    text-align: center;
}
.source-badge {
    background: #1a5276;
    border: 1px solid #2d6a9f;
    border-radius: 8px;
    padding: 0.4rem 0.8rem;
    font-size: 0.8rem;
    color: #aed6f1;
    display: inline-block;
    margin: 2px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>🏢 Nova Teknoloji İK Asistanı</h1>
    <p>Şirket dokümanlarına dayalı sorularınızı yanıtlar</p>
</div>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "db_ready" not in st.session_state:
    st.session_state.db_ready = False

with st.sidebar:
    st.header("⚙️ Yönetim Paneli")

    st.subheader("📊 Veritabanı Durumu")
    try:
        count = get_db_stats()
        if count > 0:
            st.success(f"✅ {count} parça yüklü")
            st.session_state.db_ready = True
        else:
            st.warning("⚠️ Veritabanı boş")
    except Exception as e:
        st.error(f"Hata: {e}")
        count = 0

    st.divider()

    st.subheader("📂 Örnek Dokümanlar")
    if st.button("🚀 Örnek Dokümanları Yükle", use_container_width=True):
        with st.spinner("Dokümanlar işleniyor..."):
            try:
                index_documents("sample_docs")
                st.session_state.db_ready = True
                st.success("✅ Dokümanlar yüklendi!")
                st.rerun()
            except Exception as e:
                st.error(f"Hata: {e}")

    st.divider()

    st.subheader("📤 Dosya Yükle")
    uploaded_file = st.file_uploader(
        "PDF veya TXT yükle",
        type=["pdf", "txt"],
        help="Kendi şirket dokümanlarınızı ekleyin"
    )
    if uploaded_file is not None:
        if st.button("📥 Dosyayı İşle", use_container_width=True):
            with st.spinner("Dosya işleniyor..."):
                try:
                    temp_path = f"temp_{uploaded_file.name}"
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    chunk_count = index_single_file(temp_path, uploaded_file.name)
                    os.remove(temp_path)
                    st.success(f"✅ {chunk_count} parça eklendi!")
                    st.session_state.db_ready = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Hata: {e}")

    st.divider()

    st.subheader("🤖 Model Ayarları")
    model = st.selectbox(
        "Ollama Modeli",
        ["llama3", "llama3.2", "gemma3:4b", "deepseek-r1:1.5b", "granite3-moe"],
        index=0
    )
    MODEL_NAME = model

    st.divider()
    if st.button("🗑️ Sohbeti Temizle", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

col1, col2 = st.columns([2, 1])

with col2:
    st.subheader("💡 Örnek Sorular")
    sample_questions = [
        "Yıllık izin hakkım kaç gün?",
        "Yol ücreti ne zaman ödeniyor?",
        "Doğum izni kaç hafta?",
        "Uzaktan çalışma hakkım var mı?",
        "Özel sağlık sigortam neyi kapsıyor?",
        "Eğitim bütçem ne kadar?",
        "Maaş ne zaman yatıyor?",
        "Evlenince kaç gün izin alabilirim?",
    ]
    for q in sample_questions:
        if st.button(q, use_container_width=True, key=q):
            st.session_state.pending_question = q
            st.rerun()

with col1:
    st.subheader("💬 Sohbet")

    for msg in st.session_state.messages:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        else:
            with st.chat_message("assistant"):
                # Cevabı düz write ile göster (CSS sorununu bypass eder)
                st.write(msg["content"])
                if "sources" in msg:
                    st.caption("📄 Kaynaklar: " + " | ".join(msg["sources"]))

    if not st.session_state.db_ready:
        st.info("👈 Önce sol panelden 'Örnek Dokümanları Yükle' butonuna tıklayın.")

    question = st.chat_input("Sorunuzu yazın... (örn: Yıllık iznim kaç gün?)")

    if hasattr(st.session_state, "pending_question"):
        question = st.session_state.pending_question
        del st.session_state.pending_question

    if question and st.session_state.db_ready:
        st.session_state.messages.append({"role": "user", "content": question})

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Dokümanlarda aranıyor..."):
                try:
                    docs, metas = search(question, n_results=4)
                except Exception as e:
                    st.error(f"Arama hatası: {e}")
                    st.stop()

                context = ""
                sources = list(set([m["source"] for m in metas]))
                for i, (doc, meta) in enumerate(zip(docs, metas)):
                    context += f"[Kaynak: {meta['source']}]\n{doc}\n\n"

                prompt = f"""Sen Nova Teknoloji A.Ş.'nin İnsan Kaynakları asistanısın.
Aşağıdaki şirket dokümanlarına dayanarak soruyu Türkçe olarak yanıtla.
Sadece dokümanlarda yazan bilgileri kullan. Eğer bilgi dokümanlarda yoksa "Bu konuda elimde bilgi yok, lütfen İK departmanıyla iletişime geçin." de.
Cevabı madde madde ve anlaşılır şekilde ver.

DOKÜMAN İÇERİKLERİ:
{context}

SORU: {question}

CEVAP:"""

                try:
                    response = requests.post(
                        OLLAMA_URL,
                        json={
                            "model": MODEL_NAME,
                            "prompt": prompt,
                            "stream": False
                        },
                        timeout=120
                    )
                    raw = response.json()
                    answer = raw.get("response", "Yanıt alınamadı.")
                except Exception as e:
                    answer = f"Ollama bağlantı hatası: {str(e)}"

                # Düz st.write ile göster — dark mode uyumlu
                st.write(answer)
                st.caption("📄 Kaynaklar: " + " | ".join(sources))

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

    elif question and not st.session_state.db_ready:
        st.warning("⚠️ Önce dokümanları yükleyin!")