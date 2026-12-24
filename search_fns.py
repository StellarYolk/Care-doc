import math
from collections import Counter
from tokenizer import tokenize, embed_query, cosine
from vc_store import INDEX

class BM25:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.tfs = [Counter(tokenize(c['text'])) for c in chunks]
        self.lens = [sum(tf.values()) for tf in self.tfs]
        self.avg_len = sum(self.lens) / len(self.lens)
        df = Counter(w for tf in self.tfs for w in tf)
        n = len(chunks)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    def search(self, question, k=3):
        scores = []
        for c, tf, length in zip(self.chunks, self.tfs, self.lens):
            s = 0.0
            for w in tokenize(question):
                if w in tf:
                    norm = tf[w] + self.k1 * (1 - self.b + self.b*length/self.avg_len)
                    s += self.idf[w] * tf[w] * (self.k1 + 1) / norm
            scores.append((round(s, 3), c))

        return sorted(scores, key=lambda x: x[0], reverse=True)[:k]

def dense_search(question, index=INDEX, k=3):
    q = embed_query(question)
    ranked = sorted(index, key=lambda c: cosine(q, c["vec"]), reverse=True)
    
    return [(round(cosine(q, c["vec"]), 3), c) for c in ranked[:k]]

BM25_INDEX = BM25(INDEX)

def rrf(*ranked_list, k=60):
    fused = {}
    for ranked in ranked_list:
        for rank, (_, c) in enumerate(ranked, start=1):
            fused.setdefault(c['id'], [0.0, c])[0] += 1/(k+rank)
    
    return sorted(((round(s, 4), c) for s, c in fused.values()), key=lambda x: x[0], reverse=True)

def hybrid_search(question, k=3, candidates=10) -> tuple[float, dict]:
    return rrf (dense_search(question, k=candidates), BM25_INDEX.search(question, k=candidates))[:k]

def rerank_score(question, chunk_text) -> float:
    q, c = tokenize(question), tokenize(chunk_text)
    if not q : return 0.0
    coverage = sum(1 for w in set(q) if w in c) / len(set(q))
    c_text = " ".join(c)
    bigrams = [f"{a} {b}" for a, b in zip(q, q[1:])]
    phase = sum(1 for bg in bigrams if bg in c_text) / max(len(bigrams), 1)
    return round(0.8 * coverage + 0.2 * phase, 3)   # phase refers to the bigram matching score, hence giving some notion of semantic matching

def search(question, k=3, shortlist=8):
    candidates = hybrid_search(question, k=shortlist)
    rescored = [(rerank_score(question, c["text"]), c) for _, c in candidates]
    return sorted(rescored, key=lambda x: x[0], reverse=True)[:k]