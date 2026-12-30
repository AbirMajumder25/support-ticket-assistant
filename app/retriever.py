"""Retrieval over support tickets: TF-IDF, BM25 and (optional) sentence embeddings."""
import math
import re
from collections import Counter

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

TOKEN = re.compile(r"[a-z0-9]+")
STOPWORDS = set("a an the and or to of in on for my is are was it i me not no with at from after since this that be can cannot".split())


def tokenize(text):
    return [t for t in TOKEN.findall(text.lower()) if t not in STOPWORDS]


def ticket_text(ticket, fields):
    return " ".join(str(ticket[f]) for f in fields)


class TfidfRetriever:
    name = "tfidf-word"

    def __init__(self, analyzer="word", ngram_range=(1, 2)):
        self.vectorizer = TfidfVectorizer(analyzer=analyzer, ngram_range=ngram_range,
                                          sublinear_tf=True,
                                          stop_words="english" if analyzer == "word" else None)
        if analyzer != "word":
            self.name = "tfidf-char"

    def fit(self, texts):
        self.matrix = self.vectorizer.fit_transform(texts)
        return self

    def scores(self, query):
        return linear_kernel(self.vectorizer.transform([query]), self.matrix).ravel()


class BM25Retriever:
    """Okapi BM25, written out so every step is visible."""
    name = "bm25"

    def __init__(self, k1=1.5, b=0.75):
        self.k1, self.b = k1, b

    def fit(self, texts):
        self.docs = [Counter(tokenize(t)) for t in texts]
        self.lengths = np.array([sum(d.values()) for d in self.docs], dtype=float)
        self.avg_len = self.lengths.mean()
        df = Counter(term for d in self.docs for term in d)
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        return self

    def scores(self, query):
        out = np.zeros(len(self.docs))
        norm = self.k1 * (1 - self.b + self.b * self.lengths / self.avg_len)
        for term in set(tokenize(query)):
            if term not in self.idf:
                continue
            tf = np.array([d.get(term, 0) for d in self.docs], dtype=float)
            out += self.idf[term] * tf * (self.k1 + 1) / (tf + norm)
        return out


class EmbeddingRetriever:
    """Dense retrieval with sentence-transformers (optional dependency)."""
    name = "embeddings"

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer  # imported only when used
        self.model = SentenceTransformer(model_name)

    def fit(self, texts):
        self.matrix = self.model.encode(texts, normalize_embeddings=True)
        return self

    def scores(self, query):
        q = self.model.encode([query], normalize_embeddings=True)[0]
        return self.matrix @ q


RETRIEVERS = {
    "tfidf-word": lambda: TfidfRetriever("word", (1, 2)),
    "tfidf-char": lambda: TfidfRetriever("char_wb", (3, 5)),
    "bm25": BM25Retriever,
    "embeddings": EmbeddingRetriever,
}


def available_retrievers():
    names = ["tfidf-word", "tfidf-char", "bm25"]
    try:
        import sentence_transformers  # noqa: F401
        names.append("embeddings")
    except ImportError:
        pass
    return names


class TicketIndex:
    """Holds tickets and one fitted retriever; returns the top-k most similar tickets."""

    def __init__(self, tickets, retriever="bm25", fields=("title",)):
        self.tickets = tickets
        self.fields = tuple(fields)
        self.retriever = RETRIEVERS[retriever]().fit([ticket_text(t, self.fields) for t in tickets])
        self.retriever_name = retriever

    def search(self, query, k=5):
        scores = self.retriever.scores(query)
        top = np.argsort(-scores, kind="stable")[:k]
        return [dict(self.tickets[i], score=round(float(scores[i]), 4)) for i in top if scores[i] > 0]
