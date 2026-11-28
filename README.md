# My Automation & GenAI Lab

Hands-on Python, Vector Database (RAG), and Intelligent Automation projects designed to complement enterprise **UiPath** and **Microsoft Power Platform** workflows.

## Projects

### 1. Policy RAG Demo (`rag_demo.py`)
Semantic search and grounded Q&A over enterprise automation rules using **ChromaDB** and **Gemini LLM**.

 ![RAG Output](image.png)

 ### 2. PDF RAG Q&A Assistant (`pdf_rag.py`)
Multi-page PDF ingestion with **PyPDF**, vector indexing in **ChromaDB**, and automatic LLM fallback for reliable document Q&A.

 ![alt text](image-3.png)

### 3. AI Invoice Policy Auditor API (`audit_api.py`)
Production-style **FastAPI** microservice combining **ChromaDB RAG** and **Gemini LLM** to audit invoices against finance policies, return structured JSON with confidence-based **UiPath Action Center (HITL)** routing, and log every decision to `audit_log.csv`.
![alt text](image-4.png)