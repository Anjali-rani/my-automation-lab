import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"

import chromadb
from google import genai

print("1. Connecting to Gemini...")
API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

print("2. Starting ChromaDB...")
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="rpa_policies")

print("3. Adding docs...")
docs = [
    "Invoices above $5,000 require Manager approval in UiPath Action Center.",
    "Standard SLA for unattended finance bots is 99.8% runtime reliability.",
    "Pune automation team follows a hybrid schedule of 3 days in office."
]
collection.add(documents=docs, ids=["doc1", "doc2", "doc3"])

print("4. Querying Vector DB...")
question = "What is the rule for a $7,000 invoice?"
results = collection.query(query_texts=[question], n_results=1)
context = results["documents"][0][0]

print("5. Calling Gemini...")
prompt = f"Answer using ONLY this context:\n{context}\n\nQuestion: {question}"
response = client.models.generate_content(model="gemini-3.8-flash", contents=prompt)

print("Matched Policy:", context)
print("AI Answer:", response.text)