# Bridge Chatbot BEYN — Assistant Bancaire RAG (DZiriBERT + Qdrant + Angular 19)

Assistant conversationnel de service client bancaire en marque blanche (**BEYN Algérie / Bridge**), conçu pour fonctionner **en lecture seule** (aucune opération d'écriture via le chat) et en conformité avec la **Loi 18-07**.

## Architecture

* **Embeddings agnostiques (marque blanche) :** `EMBEDDING_PROVIDER` = `huggingface` (défaut **`alger-ia/dziribert`** FR / العربية / Darija / Arabizi), `openai_compatible` (`/v1/embeddings`), `ollama` (`/api/embed`) ou `hash` (mode léger sans PyTorch/GPU).
* **LLM agnostique (marque blanche) :** `LLM_PROVIDER` = `ollama`, `openai_compatible` (**vLLM, LM Studio, LiteLLM, OpenAI, Mistral, Groq**, passerelle privée banque) ou `none` (mode extractif sans LLM). Surcharges **par banque** via `TENANT_PROFILES_PATH` (voir `backend/tenants.example.json`).
* **Base vectorielle hybride :** **Qdrant** (vecteurs denses + vecteurs sparses mots-clés BM25-like, fusion **RRF**, filtrage strict par `tenant_id` indexé, contrôle de dimension au démarrage).
* **Streaming & API :** `POST /rag/ask` (JSON typé) et `POST /rag/ask/stream` (SSE).
* **Frontend :** **Angular 19** modulaire (sidebar interactive, multi-conversations persistées en `localStorage`, vues *Comptes & Cartes*, *Virements*, *Historique*, affichage des sources RAG dépliables, rendu Markdown sûr, support `dir="auto"` arabe/RTL).
* **Sécurité :** masquage PII (`IBAN`, `RIB` espacé ou collé, carte 16 chiffres, `NIN`, téléphones DZ, email, `PIN/CVV/OTP`), allowlist `tenant_id`, analytics fail-closed, rate limiting glissant.

## Arborescence

```text
bridge-chatbot-beyn/
├── backend/              # API FastAPI, DZiriBERT, Qdrant hybride, PII, routeur, eval, tests
├── frontend/bridge-chatbot/  # Application Angular 19 modulaire et cliquable
├── PFE-BEYN-Chatbot/     # Vault de cadrage et Architecture Decision Records (ADR-001 à ADR-009)
├── WIMPY-KB/             # Encyclopédie & corpus JSONL/PDF/Markdown (WimPay, BEYN, réglementation DZ)
├── docker-compose.yml    # Orchestration Qdrant + Redis + Backend + Frontend
└── .env.example          # Modèle de configuration portable
```

## Démarrage rapide

### 1. Avec Docker Compose
```bash
cp .env.example .env
docker compose up --build
```
Puis ingérer la base de connaissances (`bridge_faq.jsonl` + `WIMPY-KB/rag/*.jsonl`) :
```bash
docker compose exec backend python -m backend.rag.ingest --bootstrap-all --tenant BRIDGE
```
* Frontend Angular : `http://localhost:4200`
* API FastAPI / Swagger : `http://localhost:8000/docs`

### 2. En local (développement)
```bash
# Backend
pip install -r backend/requirements.txt
cp .env.example .env
python -m backend.rag.ingest --bootstrap-all --tenant BRIDGE
uvicorn backend.main:app --reload --port 8000

# Frontend Angular
cd frontend/bridge-chatbot
npm install
npm start
```

## Tests & évaluation RAG

```bash
# Tests unitaires et d'intégration API
pytest backend/tests -v

# Évaluation Recall@k & latence (une fois Qdrant alimenté)
python -m backend.eval.eval_rag --top-k 4 --tenant BRIDGE

# Vérification build Angular
cd frontend/bridge-chatbot && npm run build
```

## Endpoints principaux

* `GET /health` — statut API, mémoire (`redis` / `in-memory`), mode Analytics, modèle DZiriBERT et tenants autorisés.
* `POST /rag/ask` — réponse JSON typée (`AskResponse`).
* `POST /rag/ask/stream` — réponse streaming SSE (`meta`, `token`, `done`).
* `DELETE /rag/session/{session_id}?tenant_id=BRIDGE` — réinitialisation de session (protégée par `X-Session-Token` si configuré).
