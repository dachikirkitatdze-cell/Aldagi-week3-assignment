# Mini-RAG over HR Policy Documents

Retrieval-Augmented Generation (RAG) prototype built for querying internal HR policy documents (`vacation.txt`, `benefits.txt`, and `remote_work.txt`) using **ChromaDB**, the **Google GenAI SDK (`google-genai`)**, and **Pydantic** structured outputs.

## Overview

The pipeline loads HR policy text files, splits them into paragraphs, embeds them with `gemini-embedding-001`, stores the vectors locally in a persistent ChromaDB collection (`hr_policies`) using cosine distance, retrieves the top-`k` chunks per query, and generates grounded JSON responses via `gemini-2.5-flash` validated against a Pydantic `Answer` schema.

## Project Structure

- `mini_rag.py` — End-to-end indexing, retrieval, structured generation, and source validation script
- `vacation.txt` — Annual leave, accrual, request rules, carryover limits, and sick leave policy
- `benefits.txt` — Health insurance, dependent coverage, professional development budget, and gym subsidy
- `remote_work.txt` — Remote work allowance, core hours, equipment/internet compensation, and security rules
- `requirements.txt` — Python dependencies (`chromadb`, `google-genai`, `pydantic`)
- `.gitignore` — Excludes local environment, vector storage, cache, and secret files (`.env`, `.venv/`, `data/`, `__pycache__/`)

## Setup and Usage

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1