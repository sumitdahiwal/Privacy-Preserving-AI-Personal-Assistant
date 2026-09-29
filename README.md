# Privacy-Preserving AI Personal Assistant with Federated Learning

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React_19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Flower FL](https://img.shields.io/badge/Federated_Learning-Flower_1.38-FF5722)](https://flower.ai/)
[![PyTorch](https://img.shields.io/badge/ML-PyTorch_2.7-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)

A full-stack, local-first personal AI assistant engineered to protect user privacy. By combining **local edge LLM inference (via Ollama)** and **Federated Learning (FedAvg with Differential Privacy)**, users benefit from a personalized, intelligent assistant without sending their private chats, documents, or personal habits to external cloud providers.

---

## 🌟 Key Features

1. **Local AI Chat with Context Injection**:
   * Runs local LLM inference via **Ollama** (`llama3.2`).
   * Automatically grounds answers on user memories and uploaded documents without transmitting queries to third-party cloud APIs.
   * Multi-session conversation management with per-chat deletion.

2. **Federated Learning Intent & Task Router (Flower + PyTorch)**:
   * **On-Device Training**: Clients train a local PyTorch `IntentClassifier` on private user interactions (`Reminder`, `Memory`, `Chat`, `Document Query`).
   * **Privacy Preservation**: Raw messages and personal records never leave the device; only mathematical weight tensors (gradients) are transmitted.
   * **FedAvg + Differential Privacy**: Uses **Federated Averaging** with Gaussian Differential Privacy ($\epsilon = 1.0$) noise injection to prevent data reconstruction attacks.
   * **Real-time Verification**: Integrated directly into the React UI with interactive intent testing and live model metrics.

3. **Explicit Long-Term Memory**:
   * Full transparency and control over what the assistant remembers.
   * Users can view, create, and permanently delete facts and preferences at any time.

4. **Document Knowledge Base (RAG)**:
   * Support for `.pdf` and `.txt` document uploads.
   * Ingests and parses documents locally using `pypdf`, keeping physical files on the host machine.

5. **Personal Task & Reminder Management**:
   * Schedule alerts, deadlines, and reminders tied securely to authenticated user accounts.

6. **Secure Local Authentication**:
   * Password hashing with `bcrypt` and JWT bearer token authorization.
   * Strict user isolation across all SQLite database records.

---

## 🏗 System Architecture

```
                    ┌────────────────────────────────────────────────────────┐
                    │               React 19 + Vite Frontend                 │
                    │   Dashboard · AI Chat · Memories · Documents · Privacy │
                    └───────────────────────────┬────────────────────────────┘
                                                │ REST API (JWT Bearer)
                                                ▼
                    ┌────────────────────────────────────────────────────────┐
                    │                 FastAPI Backend Service                │
                    ├───────────────────────────┬────────────────────────────┤
                    │ Auth & Profile Routes     │ Chat & Document Routes     │
                    │ Memory & Reminder Routes  │ Federated Learning Routes  │
                    └─────────────┬─────────────┴─────────────┬──────────────┘
                                  │                           │
                    ┌─────────────┴─────────────┐ ┌───────────┴──────────────┐
                    │      Local Storage        │ │    Federated Engine      │
                    │ - SQLite (users.db)       │ │ - Flower (flwr) Client   │
                    │ - uploads/documents/      │ │ - FedAvg Strategy (DP)   │
                    │ - global_fl_model.pt      │ │ - Local Ollama (llama3.2)│
                    └───────────────────────────┘ └──────────────────────────┘
```

---

## 🛡 Federated Learning Architecture

```
    ┌──────────────────────┐         ┌──────────────────────┐
    │  Client Node 1       │         │  Client Node 2       │
    │  (Private DB)        │         │  (Private DB)        │
    │  Trains PyTorch Model│         │  Trains PyTorch Model│
    └──────────┬───────────┘         └──────────┬───────────┘
               │ Local Weights                  │ Local Weights
               │ (Zero raw text)                │ (Zero raw text)
               ▼                                ▼
         ┌─────────────────────────────────────────────┐
         │         Federated Aggregator (FedAvg)       │
         │     θ_global = Σ (n_k / N) * θ_k            │
         │   + Calibrated DP Gaussian Noise (ε = 1.0)  │
         └──────────────────────┬──────────────────────┘
                                │
                    Distributes New Global Weights
                                ▼
         ┌─────────────────────────────────────────────┐
         │  All Clients Receive Improved Global Model  │
         └─────────────────────────────────────────────┘
```

---

## 📂 Repository Structure

```
├── backend/
│   ├── auth/
│   │   ├── jwt_handler.py          # JWT authentication and user validation
│   │   └── password.py             # Bcrypt password hashing
│   ├── database/
│   │   ├── users.db                # Local SQLite database
│   │   └── global_fl_model.pt      # Aggregated federated model checkpoint
│   ├── federated/
│   │   ├── model.py                # PyTorch IntentClassifier & hash tokenizer
│   │   ├── client.py               # Flower NumPyClient for on-device training
│   │   ├── data.py                 # Dataset loader & SQLite interaction extractor
│   │   ├── strategy.py             # FedAvg implementation with Differential Privacy
│   │   ├── server.py               # Aggregation coordinator & Flower gRPC server
│   │   └── simulation.py           # Multi-client non-IID federated simulation
│   ├── models/                     # SQLAlchemy ORM models (User, Chat, Memory, etc.)
│   ├── routes/                     # FastAPI route controllers
│   │   ├── ai_routes.py            # AI chat endpoints
│   │   ├── auth_routes.py          # Signup, login, and profile
│   │   ├── document_routes.py      # PDF/TXT upload & management
│   │   ├── federated_routes.py     # FL status, prediction, and round trigger
│   │   ├── memory_routes.py        # Long-term memory CRUD
│   │   └── reminder_routes.py      # Reminders CRUD
│   ├── services/
│   │   ├── ai_service.py           # Context assembly, intent routing, Ollama bridge
│   │   ├── fl_service.py           # Global model state & FL round coordinator
│   │   ├── document_service.py     # Document text extraction (pypdf)
│   │   └── memory_service.py       # Memory persistence
│   ├── config.py                   # Configuration and secret keys
│   ├── database.py                 # Database engine and session manager
│   └── main.py                     # Root FastAPI application entry point
├── frontend/
│   ├── src/
│   │   ├── api/                    # Axios API service clients
│   │   │   ├── api.js              # Base client with JWT interceptor
│   │   │   ├── ai.js               # Chat endpoints
│   │   │   ├── documents.js        # File upload endpoints
│   │   │   ├── federated.js        # Federated learning endpoints
│   │   │   └── memories.js         # Memory endpoints
│   │   ├── components/             # Reusable UI components (Sidebar, Navbar, Layout)
│   │   ├── pages/                  # Views (Dashboard, ChatPage, Privacy, Memories, etc.)
│   │   └── App.jsx                 # App routing table
├── uploads/documents/              # Local storage directory for user documents
├── test_federated_learning.py      # Unit tests for parameter aggregation
├── test_fl_engine.py               # Full test suite for PyTorch model & FL clients
└── requirements.txt                # Python dependencies
```

---

## 🚀 Setup & Execution Guide

### Prerequisites
* Python 3.11+ (Python 3.13 supported)
* Node.js 18+ & npm
* [Ollama](https://ollama.ai/) installed and running locally with model pulled:
  ```bash
  ollama run llama3.2
  ```

### 1. Backend Setup
```powershell
# In project root:
pip install -r requirements.txt

# Start FastAPI server on port 8000
uvicorn backend.main:app --reload --port 8000
```
Backend API will be running at `http://localhost:8000`. Interactive Swagger documentation is available at `http://localhost:8000/docs`.

### 2. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
Frontend UI will be running at `http://localhost:5173`.

---

## 🧪 Testing & Verification

Run the automated test suite covering all federated learning strategies, model prediction, and client training:

```powershell
pytest
```
**Output:**
```
============================== 8 passed in 8.91s ==============================
```

To run the standalone multi-client federated simulation:
```powershell
python -m backend.federated.simulation
```

---

## 🔒 Privacy & Security Analysis

| Privacy Dimension | Traditional Cloud Assistants | This Project |
| :--- | :--- | :--- |
| **Chat Inference** | Transmitted to OpenAI/Anthropic cloud | 100% processed on-device via Ollama |
| **Data Storage** | Remote corporate cloud database | Local SQLite database (`users.db`) |
| **Model Improvement** | Centralized telemetry & raw text logging | Decentralized FedAvg (Weights only) |
| **Data Reconstruction** | Vulnerable if database breached | Protected via Differential Privacy ($\epsilon = 1.0$) |
| **Document Processing**| Uploaded to cloud document stores | Extracted and stored on local disk |
| **User Memory Control**| Inferred implicitly & stored centrally | Explicit CRUD control by user |
