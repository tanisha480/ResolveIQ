from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BACKEND_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE_DIR = BACKEND_DIR / "knowledge_base"


class RAGKnowledgeEngine:
    """Lightweight RAG engine using TF-IDF and cosine similarity."""

    def __init__(self):
        print("Loading lightweight RAG Knowledge Engine...")

        self.documents = []
        self.vectorizer = None
        self.document_matrix = None

        KNOWLEDGE_BASE_DIR.mkdir(parents=True, exist_ok=True)

        for file_path in KNOWLEDGE_BASE_DIR.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in {".txt", ".pdf"}:
                try:
                    self.ingest_document(file_path)
                except Exception as error:
                    print(f"Could not load {file_path.name}: {error}")

        print(f"RAG Knowledge Engine loaded! {len(self.documents)} chunks available.")

    def split_into_chunks(self, text, chunk_size=500, overlap=80):
        words = text.split()
        chunks = []
        start = 0

        while start < len(words):
            chunk = " ".join(words[start:start + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
            start += max(1, chunk_size - overlap)

        return chunks

    def read_document(self, file_path):
        file_path = Path(file_path)

        if file_path.suffix.lower() == ".pdf":
            from pypdf import PdfReader
            reader = PdfReader(str(file_path))
            return "\n".join(
                page.extract_text() or "" for page in reader.pages
            )

        if file_path.suffix.lower() == ".txt":
            return file_path.read_text(encoding="utf-8-sig")

        raise ValueError("Only PDF and TXT documents are supported.")

    def rebuild_index(self):
        if not self.documents:
            self.vectorizer = None
            self.document_matrix = None
            return

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )

        contents = [item["content"] for item in self.documents]

        try:
            self.document_matrix = self.vectorizer.fit_transform(contents)
        except ValueError:
            self.vectorizer = None
            self.document_matrix = None

    def ingest_document(self, file_path):
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")

        text = self.read_document(file_path)
        chunks = self.split_into_chunks(text)

        if not chunks:
            raise ValueError("No readable text found in document.")

        self.documents = [
            item for item in self.documents
            if item["source"] != file_path.name
        ]

        for index, chunk in enumerate(chunks):
            self.documents.append({
                "id": f"{file_path.stem}_{index}",
                "content": chunk,
                "source": file_path.name
            })

        self.rebuild_index()

        return {
            "document": file_path.name,
            "chunks_created": len(chunks),
            "status": "success"
        }

    def search_knowledge(self, query, top_k=3):
        if not isinstance(query, str) or not query.strip():
            return []

        if self.vectorizer is None or self.document_matrix is None:
            return []

        query_vector = self.vectorizer.transform([query])

        if query_vector.nnz == 0:
            return []

        scores = cosine_similarity(
            query_vector,
            self.document_matrix
        ).flatten()

        ranked_indices = scores.argsort()[::-1][:top_k]
        matches = []

        for index in ranked_indices:
            score = float(scores[index])

            if score < 0.05:
                continue

            item = self.documents[index]

            matches.append({
                "content": item["content"],
                "source": item["source"],
                "distance": round(1.0 - score, 4)
            })

        return matches
