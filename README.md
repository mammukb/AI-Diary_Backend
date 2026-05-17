# 🧠 AI Diary Backend

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-FC60A8?style=for-the-badge&logo=databricks&logoColor=white)](https://www.trychroma.com/)
[![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75C2?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)

Welcome to the **AI Diary Backend**—the cognitive hub of the AI Diary ecosystem. This server uses Retrieval-Augmented Generation (RAG), face recognition, vector database memory indexing, and emotional intelligence metrics to generate deep daily/weekly insights, suggest relevant media/activities, and manage secure user sessions.

---

## 🌟 Key Features

* **Retrieval-Augmented Generation (RAG):** Integrates ChromaDB to index your diaries as semantic embeddings. The diary chat module can recall relevant past memories in context.
* **Emotional Analysis & Suggestions:** Categorizes journal entries across five distinct emotional states and generates customized real-time recommendations (activities, media, workouts, thoughts).
* **Face recognition & Mentions:** Registers and recognizes faces in photo uploads to automatically tag and manage "My People" mentions across entries.
* **Text-to-Speech (TTS):** Generates high-quality spoken audio files for journal entries and insights using Google TTS.
* **Comprehensive Analytics:** Powers weekly emotional trend report generation.

---

## 🛠️ Tech Stack

* **Framework:** FastAPI (Python 3.10+)
* **Database:** PostgreSQL (Relational metadata) & ChromaDB (Vector store memory)
* **AI & Embeddings:** Google Generative AI (Gemini Pro), PyTorch, Sentence-Transformers
* **Computer Vision:** Face Recognition (dlib/PIL)
* **Auth:** JWT and password hashing (bcrypt)
* **Server:** Uvicorn (ASGI Server)

---

## 🚀 Getting Started (Clone & Setup Guide)

Follow these steps to set up and run the backend server locally on your machine.

### Prerequisites
Make sure you have the following installed on your system:
* **Python 3.10 or higher**
* **Git**
* **PostgreSQL** running locally or in a container

---

### Step 1: Clone the Repository

Clone the project to your local directory and navigate into it:

```bash
git clone <YOUR-GITHUB-REPO-URL-HERE>
cd backend
```

---

### Step 2: Set Up a Virtual Environment

It is highly recommended to run the project in a virtual environment to manage dependencies safely:

#### On Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### On macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

---

### Step 3: Install Dependencies

With your virtual environment activated, install the required packages:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> [!NOTE]
> **Windows Users:** The `requirements.txt` file uses `dlib-bin` to prevent compilation errors of `dlib` which standard pip sometimes runs into on Windows systems. If you are on Linux or macOS, you can replace `dlib-bin` in `requirements.txt` with standard `dlib` if needed.

---

### Step 4: Configure Environment Variables

1. Copy the `.env.example` file to create your own local config file:
   ```bash
   cp .env.example .env
   ```
2. Open the new `.env` file and replace the placeholder API key with your actual Google Gemini API key:
   ```env
   GEMINI_API_KEY=AIzaSyB...your_actual_key...
   ```

---

### Step 5: Database Setup

By default, the backend expects a PostgreSQL database called `mindmirror` running on localhost:

1. Ensure your PostgreSQL server is active.
2. Create a database called `mindmirror`:
   ```sql
   CREATE DATABASE mindmirror;
   ```
3. *(Optional)* If your local database username/password differs from the default `postgresql://postgres:password@localhost:5432/mindmirror` configured in `app/database.py`, update the connection URL in `app/database.py` line 6.
4. Run the database schema generation (which automatically happens when starting the FastAPI app, or via migrations):
   ```bash
   python alter_db.py
   ```

---

### Step 6: Start the Backend Server

Launch the development server using Uvicorn:

```bash
uvicorn app.main:app --reload
```

The server will spin up and be available at:
* **API Server:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
* **Interactive Docs (Swagger UI):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **Alternative Docs (ReDoc):** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 📂 Project Structure

Here is a quick overview of the directories:

```text
backend/
├── app/
│   ├── ai/             # RAG retrieval and embedding generation logic
│   ├── core/           # Security, config, and database utilities
│   ├── models/         # SQLAlchemy schema models
│   ├── routes/         # FastAPI endpoints (auth, journal, chat, reports)
│   ├── schemas/        # Pydantic validation schemas
│   ├── services/       # Core business logic
│   ├── utils/          # General helper functions
│   └── main.py         # App entrypoint and mount setups
├── static/             # Static files (audio files, cropped faces)
├── uploads/            # Server uploads (uploaded journal images/videos)
├── requirements.txt    # Frozen list of python package dependencies
├── .gitignore          # Tells Git what to ignore
└── .env.example        # Environment variable template
```
