import chromadb
from chromadb.utils import embedding_functions
from document_loader import load_all_documents

CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "ik_dokumanlari"

embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)

def get_collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn
    )
    return collection

def index_documents(folder_path="sample_docs"):
    collection = get_collection()

    existing = collection.count()
    if existing > 0:
        print(f"Veritabanında zaten {existing} parça var. Yeniden indexleme atlanıyor.")
        print("Sıfırdan indexlemek için chroma_db klasörünü sil ve tekrar çalıştır.")
        return

    chunks, metadata = load_all_documents(folder_path)

    print("\nVektörler oluşturuluyor ve kaydediliyor...")
    ids = [f"chunk_{i}" for i in range(len(chunks))]

    collection.add(
        documents=chunks,
        metadatas=metadata,
        ids=ids
    )
    print(f"{len(chunks)} parça başarıyla ChromaDB'ye kaydedildi.")

def index_single_file(filepath, filename):
    from document_loader import load_document, split_into_chunks
    collection = get_collection()

    text = load_document(filepath)
    if not text:
        return 0

    chunks = split_into_chunks(text)
    existing_count = collection.count()
    ids = [f"chunk_{existing_count + i}" for i in range(len(chunks))]
    metadata = [{"source": filename, "chunk_index": i} for i in range(len(chunks))]

    collection.add(
        documents=chunks,
        metadatas=metadata,
        ids=ids
    )
    print(f"{filename} → {len(chunks)} parça eklendi.")
    return len(chunks)

def search(query, n_results=4):
    collection = get_collection()
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    return docs, metas

def get_db_stats():
    collection = get_collection()
    count = collection.count()
    return count

if __name__ == "__main__":
    index_documents()
    print("\n--- Test Araması ---")
    docs, metas = search("yıllık izin kaç gün")
    for i, (doc, meta) in enumerate(zip(docs, metas)):
        print(f"\n[{i+1}] Kaynak: {meta['source']}")
        print(doc[:200])
        print("...")