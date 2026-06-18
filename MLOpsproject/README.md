# 🧠 RAG MLOps Stack — Local AI Pipeline with Full Experiment Tracking

> A fully containerized, end-to-end Retrieval-Augmented Generation (RAG) application with MLflow experiment tracking, Prefect DAG orchestration, Ollama local LLMs, and ChromaDB vector storage — all running on your own machine with zero cloud cost.

---

## 📌 What Is This Project?

This project is a **personal MLOps learning stack** that combines four powerful tools into one cohesive system:

| Tool | Role |
|---|---|
| **Ollama** | Runs large language models (LLama3, Mistral, Phi-3) locally — no OpenAI API key needed |
| **MLflow** | Tracks every experiment: prompt versions, parameters, metrics, and model artifacts |
| **Prefect** | Orchestrates data pipeline DAGs — document ingestion, chunking, and embedding |
| **ChromaDB** | Stores vector embeddings for semantic document retrieval |
| **Streamlit** | Provides a chat UI to query your documents and explore experiment history |

**The core idea:** You upload your own documents (PDFs, text files), the pipeline chunks and embeds them, and you can then ask questions against them — with every single query, prompt version, model choice, and response tracked and comparable in MLflow.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      Docker Network: rag-network                 │
│                                                                   │
│  ┌─────────────┐   ┌──────────────┐   ┌──────────────────────┐  │
│  │   Ollama    │   │   MLflow     │   │      Prefect         │  │
│  │  :11434     │   │   :5000      │   │      :4200           │  │
│  │             │   │              │   │                      │  │
│  │ llama3      │   │ Experiment   │   │ DAG Orchestration    │  │
│  │ mistral     │   │ Tracking +   │   │ UI + API             │  │
│  │ nomic-embed │   │ Model Reg.   │   │                      │  │
│  └──────┬──────┘   └──────┬───────┘   └──────────┬───────────┘  │
│         │                 │                       │              │
│  ┌──────┴──────┐   ┌──────┴───────┐   ┌──────────┴───────────┐  │
│  │  ChromaDB   │   │  Streamlit   │   │   Prefect Worker     │  │
│  │  :8000      │   │  App :8501   │   │   (no port)          │  │
│  │             │   │              │   │                      │  │
│  │ Vector      │   │ Chat UI +    │   │ Executes flows:      │  │
│  │ Store       │   │ RAG Queries  │   │ ingest → chunk →     │  │
│  │             │   │ + Run History│   │ embed → store        │  │
│  └─────────────┘   └──────────────┘   └──────────────────────┘  │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 End-to-End Flow — How It Works

### Phase 1: Document Ingestion (Prefect DAG)

```
Your PDFs/docs
      │
      ▼
[Task 1] load_documents()
  → Reads all PDFs from /docs folder
  → Supports PDF, TXT, Markdown
      │
      ▼
[Task 2] chunk_documents()
  → Splits into 500-char chunks with 50-char overlap
  → Overlap ensures context isn't lost at boundaries
      │
      ▼
[Task 3] embed_and_store()
  → Sends each chunk to Ollama (nomic-embed-text model)
  → Receives a 768-dimensional embedding vector
  → Stores vector + original text in ChromaDB
      │
      ▼
ChromaDB now holds your knowledge base ✅
```

Every task execution is visible in the **Prefect UI at :4200** — you can see which task ran, how long it took, and retry failed tasks individually.

---

### Phase 2: RAG Query + Experiment Tracking (MLflow)

```
User types a question in Streamlit
      │
      ▼
[Step 1] Embed the question
  → Ollama nomic-embed-text converts question → vector
      │
      ▼
[Step 2] Semantic retrieval
  → ChromaDB finds top-k most similar chunks
  → Returns context passages + similarity scores
      │
      ▼
[Step 3] Prompt construction
  → Fills selected prompt template with context + question
  → Templates versioned: v1_basic, v2_structured, v3_cot
      │
      ▼
[Step 4] LLM inference
  → Full prompt sent to Ollama (llama3 / mistral / phi3)
  → Response streamed back
      │
      ▼
[Step 5] MLflow logging (happens automatically)
  → Logs: model name, prompt version, temperature, top-k
  → Logs: full prompt text, retrieved context, response text
  → Logs: latency, response word count, retrieval distance
      │
      ▼
Answer shown in Streamlit ✅
Run logged in MLflow ✅
```

---

### Phase 3: Prompt Versioning + Comparison (MLflow)

The real power: run the **same question** with different prompt templates and compare results side-by-side in MLflow.

```
MLflow Experiment: "rag-prompt-experiments"
│
├── Run: v1_basic_llama3_143022
│     params: prompt_version=v1_basic, model=llama3, temp=0.3
│     metrics: latency=2.1s, words=87, retrieval_dist=0.34
│     artifacts: full_prompt.txt, response.txt, context.txt
│
├── Run: v2_structured_llama3_143155
│     params: prompt_version=v2_structured, model=llama3, temp=0.3
│     metrics: latency=2.8s, words=143, retrieval_dist=0.34
│     artifacts: full_prompt.txt, response.txt, context.txt
│
└── Run: v2_structured_mistral_143310
      params: prompt_version=v2_structured, model=mistral, temp=0.3
      metrics: latency=3.4s, words=156, retrieval_dist=0.34
      artifacts: full_prompt.txt, response.txt, context.txt
```

Select any two runs in MLflow → click **Compare** → see a full diff of every parameter and metric.

---

## 🗂️ Project Structure

```
rag-mlops-project/
├── docker-compose.yml          # master orchestration — start everything here
├── .env                        # environment variables (never commit to git)
├── .dockerignore
│
├── app/                        # Streamlit UI + RAG pipeline
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py                  # Streamlit entrypoint
│   ├── rag/
│   │   ├── pipeline.py         # RAG query + MLflow tracking logic
│   │   └── prompts.py          # versioned prompt templates
│   └── dags/
│       └── ingest_pipeline.py  # Prefect flow: load → chunk → embed
│
├── mlflow/
│   └── Dockerfile              # MLflow tracking server
│
├── prefect/
│   ├── Dockerfile              # Prefect worker
│   └── requirements.txt
│
└── docs/                       # drop your PDFs here (bind-mounted into containers)
    └── your_document.pdf
```

---

## ⚡ Quick Start

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- 8GB+ RAM recommended (LLMs are memory-heavy)
- 20GB+ free disk space (models are 4–8GB each)

### 1. Clone and configure

```bash
git clone https://github.com/yourusername/rag-mlops-project.git
cd rag-mlops-project

# Create your environment file
cp .env.example .env
```

### 2. Add your documents

```bash
# Drop any PDFs or text files into the docs/ folder
cp ~/Downloads/your_document.pdf ./docs/
```

### 3. Start all services

```bash
docker compose up --build -d
```

This builds 3 custom images and pulls 3 official images. First run takes ~5 minutes.

### 4. Pull Ollama models (first time only)

```bash
# Wait ~30s for Ollama to start, then pull models
docker exec ollama ollama pull llama3
docker exec ollama ollama pull nomic-embed-text

# Optional: pull additional models
docker exec ollama ollama pull mistral
docker exec ollama ollama pull phi3
```

Models are saved to a named Docker volume — you only pull once.

### 5. Trigger document ingestion

Open the Prefect UI at **http://localhost:4200**, navigate to **Flows → rag-ingestion-pipeline → Run**, or trigger via CLI:

```bash
docker exec prefect-worker python dags/ingest_pipeline.py
```

### 6. Start asking questions

Open **http://localhost:8501** — the Streamlit app is ready.

---

## 🌐 Service URLs

| Service | URL | What you'll see |
|---|---|---|
| **Streamlit App** | http://localhost:8501 | Chat UI + experiment history |
| **MLflow UI** | http://localhost:5000 | All runs, metrics, artifacts |
| **Prefect UI** | http://localhost:4200 | DAG runs, task logs, scheduling |
| **ChromaDB API** | http://localhost:8000 | Vector store REST API |
| **Ollama API** | http://localhost:11434 | LLM inference REST API |

---

## 🧪 Prompt Versioning — How to Compare Prompts

The system ships with three prompt templates. You can add your own in `app/rag/prompts.py`.

| Version | Style | Best for |
|---|---|---|
| `v1_basic` | Minimal context + question | Quick testing, baseline |
| `v2_structured` | System role + context block + instruction | General Q&A |
| `v3_cot` | Chain-of-thought step-by-step reasoning | Complex multi-step questions |

**To compare prompt versions:**

1. Ask the same question three times, selecting a different template each time
2. Open MLflow at http://localhost:5000
3. Select all three runs → click **Compare Runs**
4. Inspect the `response.txt` artifacts side-by-side and compare latency/word count metrics

---

## 📊 What MLflow Tracks Per Run

| Category | Logged Items |
|---|---|
| **Parameters** | `model`, `prompt_version`, `temperature`, `top_k`, `question` |
| **Metrics** | `latency_seconds`, `response_length_words`, `avg_retrieval_distance` |
| **Artifacts** | `full_prompt.txt`, `response.txt`, `retrieved_context.txt` |
| **Tags** | `prompt_version`, `model_family` |

---

## 🛠️ Day-to-Day Commands

```bash
# Start everything
docker compose up -d

# Stop everything (data is preserved in volumes)
docker compose down

# Rebuild after code changes to the app
docker compose up --build streamlit-app -d

# Watch live logs
docker compose logs -f streamlit-app
docker compose logs -f prefect-worker

# Shell into a container for debugging
docker exec -it streamlit-app bash
docker exec -it mlflow bash

# Check health of all containers
docker compose ps

# See resource usage
docker stats

# ⚠️  Nuclear option — stops everything AND deletes all data
docker compose down -v
```

---

## 🔧 Configuration

All configuration lives in `.env`. Key variables:

```env
MLFLOW_TRACKING_URI=http://mlflow:5000
PREFECT_API_URL=http://prefect:4200/api
OLLAMA_BASE_URL=http://ollama:11434
CHROMA_HOST=chromadb
CHROMA_PORT=8000
MLFLOW_EXPERIMENT_NAME=rag-prompt-experiments
```

**Important:** Inside Docker containers, services reach each other by container name — not `localhost`. `http://ollama:11434` works inside Docker; `http://localhost:11434` does not.

---

## 🚀 Deploying Your Image Anywhere

Images built locally only run on your machine. To run them anywhere else:

```bash
# Tag and push to Docker Hub
docker tag rag-mlops-project-streamlit-app yourdockerhubuser/rag-streamlit:v1.0
docker push yourdockerhubuser/rag-streamlit:v1.0

# On any other machine — just docker-compose.yml + .env needed
docker compose up -d
```

For production, swap Docker Hub for:
- **Azure Container Registry (ACR)** — if deploying to Azure
- **AWS ECR** — if deploying to AWS
- **GitHub Container Registry** — free, integrates with CI/CD

---

## 🧩 Tech Stack

| Layer | Technology |
|---|---|
| LLM Runtime | [Ollama](https://ollama.com) |
| Experiment Tracking | [MLflow 2.x](https://mlflow.org) |
| DAG Orchestration | [Prefect 3.x](https://prefect.io) |
| Vector Store | [ChromaDB](https://trychroma.com) |
| RAG Framework | [LangChain](https://langchain.com) |
| UI | [Streamlit](https://streamlit.io) |
| Containerization | [Docker + Compose](https://docker.com) |
| Language | Python 3.11 |

---

## 🎯 Why This Project Is Useful

**For learning:** This project covers the full MLOps lifecycle in one repo — data ingestion, embedding, retrieval, inference, tracking, versioning, and deployment. Each component is a marketable skill on its own.

**For interviews:** Being able to say "I built a fully containerized RAG pipeline with MLflow experiment tracking and Prefect orchestration" — and showing a live demo — stands out immediately for MLOps, DevOps, and AI Engineer roles.

**For real use:** Drop in your own documents — company wikis, research papers, technical docs — and have a private, local AI assistant that never sends your data to any external API.

---

## 📁 Data Persistence

All data survives container restarts via named Docker volumes:

| Volume | Stores |
|---|---|
| `ollama-models` | Downloaded LLM model weights |
| `mlflow-data` | SQLite DB with all experiment runs |
| `mlflow-artifacts` | Prompt texts, responses, model files |
| `chroma-data` | All document embeddings |
| `prefect-data` | DAG run history and metadata |

> ⚠️ `docker compose down -v` deletes all volumes. Your experiment history and embeddings will be gone. Back up `mlflow-data` before doing this.

---

## 🤝 Contributing

This is a personal learning project. Feel free to fork it and adapt it to your own documents and use cases. If you add support for new features (Grafana dashboards, LangGraph agents, evaluation pipelines), a PR is welcome.

---

## 📄 License

MIT — use freely, learn openly.