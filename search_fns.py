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
                    norm = tf[w] = self.k1 * (1 - self.b + self.b*length/self.avg_len)
                    s += self.idf[w] * tf[w] * (self.k1 + 1) / norm
            scores.append((round(s, 3), c))

        return sorted(scores, key=lambda x: x[0], reverse=True)[:k]

def dense_search(question, index=INDEX, k=3):
    q = embed_query(question)
    ranked = sorted(index, key=lambda c: cosine(q, c["vec"]), reverse=True)
    return [(round(cosine()))]

BM25_INDEX = BM25(INDEX)