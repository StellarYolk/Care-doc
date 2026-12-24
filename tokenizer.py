import re, math
import ollama

STOP = {"the", "a", "an", "is", "of", "to", "and", "in", "on", "for", "by",
        "with", "be", "when", "what", "does", "do", "how", "his", "he", "must",
        "s", "much", "many", "get", "are", "i"}

def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

def embed(text):
    vec = ollama.embeddings(model="nomic-embed-text", input=text)["embeddings"][0]
    norm = math.sqrt(sum(v*v for v in vec)) or 1.0
    return [v / norm for v in vec]

def embed_query(text):
    return embed("search_query: " + text)

def embed_document(text):
    return embed("search_document: " + text)

def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))