# 🤖 Agentic RAG & Data Analyst

A professional, local-first AI platform that combines **Retrieval-Augmented Generation (RAG)** with **Agentic Workflows**. 

It features a privacy-first **"Flight Mode"** (air-gapped by default) and an optional **"Web Search"** agent for real-time information, alongside a specialized **Data Analyst** agent for automatic Excel visualization.

---

## 🚀 Key Features

### 🔒 1. Privacy-First "Flight Mode"
-   **Default State:** The system is air-gapped by default. It answers questions *strictly* from your uploaded documents.
-   **No Hallucinations:** If the answer isn't in your files, it simply says, "I cannot find this information."
-   **Secure:** Your sensitive data (financial reports, medical records) never leaves your machine.

### 🌐 2. Agentic Web Search
-   **On-Demand Intelligence:** Toggle "Enable Web Search" to give the AI permission to access the internet.
-   **Smart Routing:** The Agent checks your documents first. If the answer is missing, it autonomously decides to use **DuckDuckGo** to find real-time answers (e.g., stock prices, news).
-   **No API Keys Required:** Uses open-source tools for free, unlimited searching.

### 📊 3. Autonomous Data Analyst
-   **Excel Intelligence:** Upload an `.xlsx` file, and the AI will read the headers to understand the data structure.
-   **Auto-Visualization:** The Agent automatically determines the best X and Y axes (e.g., "Sales vs. Region") and writes code to generate interactive charts.

### 🧠 4. Advanced RAG Architecture
-   **Multi-Format Support:** PDF, DOCX, TXT, and Excel.
-   **Vector Memory:** Uses **ChromaDB** to store semantic meaning.
-   **Local LLM:** Powered entirely by **Llama 3.2** (via Ollama).

---

## 🏗️ Architecture

The system is split into two microservices:

1.  **Backend (`doc-chat-backend`)**:
    -   **FastAPI**: High-performance API.
    -   **LangChain Agents**: Orchestrates the decision-making (Local vs. Web vs. Data).
    -   **ChromaDB**: Vector storage for document retrieval.
    -   **Pandas**: Data processing engine.

2.  **Frontend (`doc-chat-frontend`)**:
    -   **Streamlit**: Reactive UI with real-time toggle switches and interactive charts.

---

## 🛠️ Prerequisites

1.  **Python 3.10+**
2.  **[Ollama](https://ollama.com/)** installed and running.

### Required AI Models
Run these commands to pull the necessary models:
```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```


## 📥 Installation

## 1. Backend Setup
Navigate to the backend folder and install dependencies:

```bash
cd doc-chat-backend
pip install -r requirements.txt
```

## 2. Frontend Setup
Navigate to the frontend folder and install dependencies:

```bash
cd ../doc-chat-frontend
pip install -r requirements.txt
```

---

🏃‍♂️ How to Run

You need to run two separate terminals.

### Terminal 1: Start the Backend

```bash
cd doc-chat-backend
uvicorn app.main:app --reload
```

The API will start at:  
http://127.0.0.1:8000

---

### Terminal 2: Start the Frontend

```bash
cd doc-chat-frontend
streamlit run ui.py
```

The UI will open automatically in your browser at:  
http://localhost:8501

---

📚 API Documentation

The backend comes with automatic interactive documentation.  
Once the backend is running, visit:

👉 http://127.0.0.1:8000/docs

### Key Endpoints

- **POST `/api/v1/upload`**  
  Upload a PDF file.

- **POST `/api/v1/chat`**  
  Chat with the uploaded documents (supports filtering).

- **GET `/api/v1/files`**  
  List all available documents.

- **GET `/api/v1/inspect`**  
  View raw vector data stored in the database.

- **GET `/api/v1/visualize/{filename}`**  
  Generate chart data.

- **DELETE `/api/v1/delete/{filename}`**  
  Remove documents.

---

📝 License

This project is open-source.  
Feel free to modify and distribute.
