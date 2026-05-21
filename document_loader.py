import os
import fitz  # PyMuPDF

def load_txt(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()

def load_pdf(filepath):
    text = ""
    doc = fitz.open(filepath)
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def load_document(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".txt":
        return load_txt(filepath)
    elif ext == ".pdf":
        return load_pdf(filepath)
    else:
        print(f"Desteklenmeyen dosya tipi: {ext}")
        return ""

def split_into_chunks(text, chunk_size=500, overlap=50):
    """
    Metni örtüşen parçalara böler.
    chunk_size: her parçanın karakter sayısı
    overlap: parçalar arası örtüşme (bağlamı korumak için)
    """
    chunks = []
    start = 0
    text = text.strip()

    while start < len(text):
        end = start + chunk_size

        # Kelime ortasında kesmemek için en yakın boşluğu bul
        if end < len(text):
            while end > start and text[end] not in (" ", "\n"):
                end -= 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        start = end - overlap  # overlap kadar geri dön

    return chunks

def load_all_documents(folder_path):
    """
    Klasördeki tüm TXT ve PDF dosyalarını okuyup chunk listesi döndürür.
    Her chunk yanında hangi dosyadan geldiği bilgisini de saklar.
    """
    all_chunks = []
    all_metadata = []

    for filename in os.listdir(folder_path):
        if filename.endswith(".txt") or filename.endswith(".pdf"):
            filepath = os.path.join(folder_path, filename)
            print(f"Yükleniyor: {filename}")

            text = load_document(filepath)
            if not text:
                continue

            chunks = split_into_chunks(text)
            print(f"  → {len(chunks)} parça oluşturuldu")

            for i, chunk in enumerate(chunks):
                all_chunks.append(chunk)
                all_metadata.append({
                    "source": filename,
                    "chunk_index": i
                })

    print(f"\nToplam {len(all_chunks)} parça yüklendi.")
    return all_chunks, all_metadata


# Test için
if __name__ == "__main__":
    chunks, metadata = load_all_documents("sample_docs")
    print("\n--- İlk 2 Parça Örneği ---")
    for i in range(min(2, len(chunks))):
        print(f"\n[{metadata[i]['source']} - parça {metadata[i]['chunk_index']}]")
        print(chunks[i])
        print("-" * 50)