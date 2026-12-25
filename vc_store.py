from docs import DOCUMENTS, DOC_DATES
from tokenizer import embed_document
import re

def chunk_document(doc_id, text, doc_date, max_chars=160):
    title, section, chunks, buf = doc_id, "", [], []

    def flush():
        if buf:
            body = " ".join(buf)
            header = f"[{title}] > [{section}]" if section else f"[{title}]"
            chunks.append({
                "id": f"{doc_id}#{len(chunks)}",
                "doc": doc_id,
                "doc_date": doc_date,
                "section": section,
                "text": f"{header}  {body}"
            })
            buf.clear()

    for line in text.splitlines():
        line = line.strip()
        if not line: continue
        if line.startswith("# "):
            flush()
            title = line[2:]

        elif line.startswith("## "):
            flush()
            section = line[3:]

        else:
            label = re.match(r"^(\w[\w ]*):", line)
            if label and not line.startswith(("Goal", "Student", "Patient", "Date", "Subject", "To", "From", "Member ID", "Member")):
                flush()
                section = label.group(1)
            if sum(len(b) for b in buf) + len(line) > max_chars:
                flush()
            buf.append(line)

    flush()
    return chunks

def build_index(chunk_fn=chunk_document):
    index = []
    for doc_id, text in DOCUMENTS.items():
        for c in chunk_fn(doc_id, text, DOC_DATES[doc_id]):
            c["vec"] = embed_document(c["text"])
            index.append(c)

    return index

INDEX = build_index()

# if __name__ == "__main__":
#     for i, c in enumerate(INDEX, start=1):
#         print(f"chunk {i} : \n\t{c["id"]}\n\t{c["text"][:67]}")