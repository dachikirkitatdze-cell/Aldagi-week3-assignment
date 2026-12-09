import os
import chromadb
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from dotenv import load_dotenv
load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
EMBED_MODEL = "gemini-embedding-001"
GEN_MODEL = "gemini-3.5-flash"


# ---------- 1. დოკუმენტები (10 წთ) ----------
def load_chunks():
    chunks = []
    for fname in ["vacation.txt", "benefits.txt", "remote_work.txt"]:
        with open(fname, encoding="utf-8") as f:
            text = f.read()
        # ფრაგმენტი = აბზაცი (ცარიელი ხაზით გამოყოფილი)
        for i, para in enumerate(p.strip() for p in text.split("\n\n")):
            if para:
                chunks.append({"text": para, "source": f"{fname}#{i}"})
    return chunks


# ---------- 2. ინდექსაცია (10 წთ) ----------
def embed(texts, task):
    res = client.models.embed_content(
        model=EMBED_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(task_type=task),
    )
    return [e.values for e in res.embeddings]


def build_index(chunks):
    db = chromadb.PersistentClient(path="data/chroma")
    try:
        db.delete_collection("hr_policies")  # ყოველ გაშვებაზე თავიდან ავაგოთ
    except Exception:
        pass
    collection = db.get_or_create_collection(
        name="hr_policies", metadata={"hnsw:space": "cosine"}
    )
    texts = [c["text"] for c in chunks]
    collection.add(
        ids=[f"chunk-{i}" for i in range(len(texts))],
        documents=texts,
        metadatas=[{"source": c["source"]} for c in chunks],
        embeddings=embed(texts, "RETRIEVAL_DOCUMENT"),
    )
    print(f"ინდექსში ჩაიწერა {collection.count()} ფრაგმენტი\n")
    return collection


# ---------- 3. კითხვები (15 წთ) ----------
class Answer(BaseModel):
    found: bool = Field(description="პასუხი დოკუმენტებშია თუ არა")
    answer: str = Field(description="პასუხი, მაქსიმუმ 3 წინადადება")
    sources: list[str] = Field(description="გამოყენებული წყაროები")


SYSTEM = (
    "შენ ხარ კომპანიის შიდა HR ასისტენტი. უპასუხე მხოლოდ <დოკუმენტები> ტეგში "
    "მოცემული ფრაგმენტების საფუძველზე. თუ პასუხი ფრაგმენტებში არ არის, თქვი, "
    "რომ ინფორმაცია ვერ მოიძებნა და არ გამოიგონო. ყოველ მტკიცებას მიუთითე "
    "წყარო კვადრატულ ფრჩხილებში."
)


def build_context(hits):
    parts = []
    for text, meta in zip(hits["documents"][0], hits["metadatas"][0]):
        parts.append(f"[{meta['source']}]\n{text}")
    return "\n\n".join(parts)


def ask(collection, question, k=3):
    q_vec = embed([question], "RETRIEVAL_QUERY")[0]
    hits = collection.query(query_embeddings=[q_vec], n_results=k)

    print("=" * 70)
    print("კითხვა:", question)
    print("--- top-3 ფრაგმენტი ---")
    for doc, meta, dist in zip(
        hits["documents"][0], hits["metadatas"][0], hits["distances"][0]
    ):
        similarity = 1 - dist  # cosine distance -> similarity
        print(f"  [{meta['source']}]  მსგავსება = {similarity:.3f}")
        print(f"     {doc[:90]}...")

    contents = (
        f"<დოკუმენტები>\n{build_context(hits)}\n</დოკუმენტები>\n\n"
        f"<კითხვა>\n{question}\n</კითხვა>"
    )
    res = client.models.generate_content(
        model=GEN_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            response_mime_type="application/json",
            response_schema=Answer,
        ),
    )
    result = res.parsed
    print("--- მოდელის პასუხი ---")
    print("  found:", result.found)
    print("  პასუხი:", result.answer)
    print("  წყაროები:", result.sources)

    # ვალიდაცია: მითითებული წყარო ნამდვილად არის თუ არა მოძიებულებში
    retrieved = set(m["source"] for m in hits["metadatas"][0])
    if result.found and not set(result.sources) <= retrieved:
        print("  ⚠ გაფრთხილება: უცნობი წყარო!")
    print()
    return hits["distances"][0][0]


QUESTIONS = [
    "რამდენი დღე შვებულება მაქვს წელიწადში?",
    "შემიძლია თუ არა ოჯახის წევრის დამატება დაზღვევაში?",
    "კვირაში რამდენი დღე შემიძლია სახლიდან ვიმუშაო?",
    "რამდენს მიკომპენსირებს კომპანია ინტერნეტში?",
    "რა ხელფასი აქვს გუნდის ლიდერს?",  # პასუხი დოკუმენტებში არ არის
]

if __name__ == "__main__":
    chunks = load_chunks()
    collection = build_index(chunks)

    best = []
    for q in QUESTIONS:
        d = ask(collection, q)
        best.append((q, 1 - d))

    print("=" * 70)
    print("საუკეთესო ფრაგმენტის მსგავსება თითო კითხვაზე (შესადარებლად):")
    for q, s in best:
        print(f"  {s:.3f}  {q}")