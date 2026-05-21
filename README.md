
# 🏢 İK Asistanı — Kurumsal Bilgi Bankası (Local RAG)

Şirket içi dokümanlarınıza (PDF, TXT) dayalı olarak çalışan sorularını yanıtlayan,
tamamen yerel çalışan bir yapay zeka asistanı. İnternet bağlantısı gerektirmez,
verileriniz hiçbir zaman dışarı çıkmaz.

---

## 🎯 Ne Yapar?

Çalışanlar şu tür soruları sorabilir:

- "Yıllık izin hakkım kaç gün?"
- "Yol ücreti ne zaman ödeniyor?"
- "Özel sağlık sigortam neleri kapsıyor?"
- "Doğum izni kaç hafta sürer?"
- "Uzaktan çalışma hakkım var mı?"

Sistem, yüklenen şirket dokümanlarını analiz eder ve sadece bu dokümanlara dayanarak
cevap verir. Uydurma yapmaz; bilgi yoksa "İK departmanıyla iletişime geçin" der.

---

## 🧠 Nasıl Çalışır? (RAG Mimarisi)

    Doküman (PDF/TXT)
           ↓
       Parçalara Böl (Chunking)
           ↓
       Vektöre Çevir (Sentence Transformers)
           ↓
       ChromaDB'ye Kaydet
           ↓
    Kullanıcı Soru Sorar
           ↓
       Soruyu Vektöre Çevir
           ↓
       En Yakın Parçaları Bul (Similarity Search)
           ↓
       Parçaları + Soruyu Ollama'ya Gönder
           ↓
       Türkçe Cevap Al ✅

RAG (Retrieval-Augmented Generation): LLM'e tüm dokümanı ezberletmek yerine,
soruyla ilgili parçaları bulup bağlam olarak verme yöntemidir. Bu sayede:
- Halüsinasyon (uydurma) minimize edilir
- Güncel dokümanlarla çalışır
- Kaynak gösterilebilir

---

## 🛠️ Kullanılan Teknolojiler

| Bileşen       | Teknoloji                | Açıklama                    |
|---------------|--------------------------|-----------------------------|
| LLM           | Ollama (llama3)          | Yerel dil modeli            |
| Embedding     | sentence-transformers    | Metni vektöre çevirme       |
| Vector DB     | ChromaDB                 | Yerel vektör veritabanı     |
| UI            | Streamlit                | Web arayüzü                 |
| PDF Okuma     | PyMuPDF                  | PDF metin çıkarma           |

---

## 💻 Sistem Gereksinimleri

- OS: Windows 10/11, macOS, Linux
- Python: 3.9 veya üzeri
- RAM: Minimum 8 GB (16 GB önerilir)
- Disk: ~5 GB (Ollama modeli + embedding modeli)
- Ollama: Kurulu ve çalışır olmalı

---

## 📦 Kurulum — Adım Adım

### 1. Ollama Kurulumu

Ollama'yı indirin ve kurun:
https://ollama.com/download

Kurulum bittikten sonra llama3 modelini indirin:

    ollama pull llama3

Ollama'nın çalıştığını doğrulayın:

    ollama list

Şu çıktıyı görmelisiniz:

    NAME            ID              SIZE
    llama3:latest   a80c4f17acd5    4.7 GB

---

### 2. Projeyi İndirin / Klasörü Oluşturun

    mkdir ik_asistan
    cd ik_asistan

Tüm proje dosyalarını bu klasöre kopyalayın:

    ik_asistan/
    ├── app.py
    ├── rag_engine.py
    ├── document_loader.py
    ├── requirements.txt
    └── sample_docs/
        ├── izin_yonetmeligi.txt
        ├── yan_haklar.txt
        └── calisma_politikasi.txt

---

### 3. Python Bağımlılıklarını Kurun

    pip install -r requirements.txt

⚠️ İlk kurulumda sentence-transformers yaklaşık 500 MB model indirir.
Bu işlem internet hızınıza bağlı olarak 5-15 dakika sürebilir. Bekleyin.

Kurulumu doğrulamak için:

    python -c "import chromadb; import streamlit; print('Kurulum başarılı!')"

---

### 4. Uygulamayı Başlatın

Adım 1 — Ollama'yı başlatın (yeni bir terminal/CMD penceresi):

    ollama serve

Bu pencereyi kapatmayın, arka planda çalışmaya devam etsin.

Adım 2 — Streamlit uygulamasını başlatın (başka bir terminal):

    cd ik_asistan
    streamlit run app.py

Tarayıcı otomatik olarak açılır: http://localhost:8501

---

### 5. İlk Kullanım

1. Sol paneldeki "🚀 Örnek Dokümanları Yükle" butonuna tıklayın
2. Yeşil "✅ 17 parça yüklü" mesajını bekleyin
3. Sağ panelden örnek bir soruya tıklayın veya kendi sorunuzu yazın
4. Cevabı ve kaynakları görün!

---

## 📁 Kendi Dokümanlarınızı Eklemek

### Yöntem 1: Arayüzden Yükleme (Kolay)
- Sol paneldeki "📤 Dosya Yükle" bölümünden PDF veya TXT seçin
- "📥 Dosyayı İşle" butonuna tıklayın
- Sistem otomatik olarak vektörleştirir ve veritabanına ekler

### Yöntem 2: Klasöre Kopyalama
- Dokümanlarınızı sample_docs/ klasörüne kopyalayın
- "🚀 Örnek Dokümanları Yükle" butonuna tıklayın

### Desteklenen Formatlar
- .txt — Düz metin dosyası
- .pdf — PDF dokümanı (metin tabanlı, taranmış değil)

---

## 🗂️ Proje Dosya Yapısı

    ik_asistan/
    │
    ├── app.py                  # Ana Streamlit uygulaması ve UI
    ├── rag_engine.py           # RAG motoru: embedding, ChromaDB, arama
    ├── document_loader.py      # PDF/TXT okuma ve parçalama (chunking)
    ├── requirements.txt        # Python bağımlılıkları
    │
    ├── sample_docs/            # Örnek şirket dokümanları
    │   ├── izin_yonetmeligi.txt
    │   ├── yan_haklar.txt
    │   └── calisma_politikasi.txt
    │
    └── chroma_db/              # Vektör veritabanı (otomatik oluşur, silmeyin)

---

## ⚙️ Konfigürasyon

### Farklı Model Kullanmak

Uygulama içindeki sol panelden model seçebilirsiniz:
- llama3           — Dengeli, Türkçe desteği iyi (önerilir)
- llama3.2         — Daha hızlı, biraz daha az doğru
- gemma3:4b        — Google'ın modeli, hafif
- deepseek-r1:1.5b — Çok hızlı, düşük RAM kullanımı

### Chunk Boyutunu Ayarlamak

document_loader.py içinde:

    chunks = split_into_chunks(text, chunk_size=500, overlap=50)

- chunk_size: Büyük değer → daha fazla bağlam, yavaş arama
- overlap: Küçük değer → bağlam kaybı riski artar

### Kaç Parça Getirileceğini Ayarlamak

rag_engine.py içinde:

    results = collection.query(query_texts=[query], n_results=4)

n_results değerini artırmak daha fazla bağlam sağlar ama prompt uzar.

---

## 🔄 Veritabanını Sıfırlamak

Tüm dokümanları silip sıfırdan başlamak için:

Windows:
    rmdir /s /q chroma_db

macOS / Linux:
    rm -rf chroma_db

Ardından uygulamayı yeniden başlatın ve dokümanları tekrar yükleyin.

---

## ❓ Sık Karşılaşılan Sorunlar

### "Ollama bağlantı hatası" alıyorum

    ollama serve
    curl http://localhost:11434

### Cevaplar çok yavaş geliyor
- Daha küçük bir model deneyin: deepseek-r1:1.5b
- n_results değerini 4'ten 2'ye düşürün

### "Veritabanı boş" hatası
- chroma_db/ klasörü silinmiş olabilir
- Tekrar "Örnek Dokümanları Yükle" butonuna basın

### PDF'den metin çıkaramıyorum
- PDF taranmış (scan) görüntü olabilir — OCR desteklenmez
- Dosyayı TXT'ye çevirip yükleyin

### İlk yüklemede çok uzun sürdü
- sentence-transformers modeli ilk seferinde ~500 MB indiriyor
- Sonraki çalıştırmalarda çok daha hızlı olacak (cache'den yükler)

---

## 📜 Lisans

Bu proje MIT lisansı ile lisanslanmıştır. Ticari kullanıma uygundur.

---

## 🤝 Katkı

Hata bildirimi ve öneriler için Issue açabilirsiniz.
Pull Request'ler memnuniyetle karşılanır.
