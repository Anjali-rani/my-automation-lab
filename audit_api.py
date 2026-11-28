import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"

import csv
import json
from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel
import chromadb
from google import genai
from google.genai import types

app = FastAPI(title="AI Invoice Policy Auditor API")

API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY, http_options=types.HttpOptions(timeout=15000))

chroma_client = chromadb.Client()
collection = chroma_client.get_or_create_collection(name="finance_policies")
if collection.count() == 0:
    collection.add(
        documents=[
            "Invoices above $5,000 require Manager approval in UiPath Action Center.",
            "IT software or cloud invoices above $2,000 require Security & VP sign-off.",
            "Standard recurring utility invoices under $5,000 with valid PO can be auto-approved."
        ],
        ids=["pol_1", "pol_2", "pol_3"]
    )

class InvoiceRequest(BaseModel):
    vendor: str
    amount: float
    description: str

@app.post("/audit-invoice")
def audit_invoice(req: InvoiceRequest):
    query = f"{req.description} amount ${req.amount}"
    results = collection.query(query_texts=[query], n_results=1)
    matched_policy = results["documents"][0][0]

    prompt = f"""
    You are an enterprise finance auditor. Based ONLY on this policy:
    "{matched_policy}"

    Audit this invoice:
    Vendor: {req.vendor}
    Amount: ${req.amount}
    Description: {req.description}

    Return ONLY valid JSON with keys:
    "requires_manager_approval" (boolean),
    "confidence" (float 0.0 to 1.0),
    "reason" (short string)
    """

    models_to_try = ["gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.1-flash-lite"]
    ai_json = None

    for m in models_to_try:
        try:
            res = client.models.generate_content(model=m, contents=prompt)
            raw = res.text.strip().replace("```json", "").replace("```", "").strip()
            ai_json = json.loads(raw)
            break
        except Exception:
            continue

    if not ai_json:
        ai_json = {"requires_manager_approval": True, "confidence": 0.5, "reason": "Fallback to manual review"}

    route_to = "UiPath_Action_Center" if (ai_json["requires_manager_approval"] or ai_json["confidence"] < 0.85) else "Auto_Approve"

    file_exists = os.path.isfile("audit_log.csv")
    with open("audit_log.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "Vendor", "Amount", "Matched_Policy", "Route_To", "Confidence", "Reason"])
        writer.writerow([datetime.now().isoformat(), req.vendor, req.amount, matched_policy, route_to, ai_json["confidence"], ai_json["reason"]])

    return {
        "vendor": req.vendor,
        "amount": req.amount,
        "matched_policy": matched_policy,
        "route_to": route_to,
        "requires_manager_approval": ai_json["requires_manager_approval"],
        "confidence": ai_json["confidence"],
        "reason": ai_json["reason"]
    }