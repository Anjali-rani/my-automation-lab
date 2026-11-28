import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"

from pypdf import PdfReader
import chromadb
from google import genai
from google.genai import types

API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY, http_options=types.HttpOptions(timeout=15000))

reader = PdfReader("Resume_Anjali_RPADeveloper.pdf")
pages_text = []
ids = []

for i, page in enumerate(reader.pages):
    text = page.extract_text()
    if text and text.strip():
        pages_text.append(text)
        ids.append(f"page_{i+1}")

print(f"Loaded {len(pages_text)} pages from PDF!")

chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="pdf_knowledge")
collection.add(documents=pages_text, ids=ids)

question = input("\nAsk a question about the PDF: ")
results = collection.query(query_texts=[question], n_results=1)
best_page = results["documents"][0][0]

models_to_try = [
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
    "gemma-4-31b-it",
    "gemini-3.8-flash",
]

for m in models_to_try:
    try:
        prompt = f"Answer based ONLY on this PDF text:\n{best_page}\n\nQuestion: {question}"
        response = client.models.generate_content(model=m, contents=prompt)
        print(f"\nAI Answer (via {m}):\n", response.text)
        break
    except Exception as e:
        print(f"{m} busy, trying next...")