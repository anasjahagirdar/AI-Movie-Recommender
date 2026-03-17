<div align="center">

<img src="screenshot/banner.png" alt="AI Movie Recommender Banner" width="100%"/>

# 🎬 AI Movie Recommender

### *Discover movies the way your brain thinks — by meaning, not keywords*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_DB-FF6F00?style=for-the-badge)](https://www.trychroma.com)
[![Sentence Transformers](https://img.shields.io/badge/Sentence_Transformers-Embeddings-00B4D8?style=for-the-badge)](https://www.sbert.net)


<br/>

[🚀 Features](#-features) · [🧠 How It Works](#-how-it-works) · [⚙️ Installation](#%EF%B8%8F-installation) · [🔌 API Reference](#-api-reference) · [📸 Screenshot](#-screenshot)

</div>

---

## ✨ What is this?

**AI Movie Recommender** is a full-stack, AI-powered movie discovery platform that uses **semantic vector search** to find movies by *meaning* — not just matching words. Ask for *"a story about survival in space"* and it won't just grep for the word "space" — it understands your intent.

The platform ships with a slick **Netflix-inspired dark UI**, a conversational **AI chatbot called Goku**, support for both **Hollywood and Bollywood** datasets, and explainable recommendations that tell you *why* a movie was suggested.

---

## 📸 Screenshots

<div align="center">

### 🏠 Home Page
<img src="screenshot/home.png" alt="Home Page" width="90%"/>

<br/><br/>

### 🔍 Search Results
<img src="screenshot/search.png" alt="Search Results" width="90%"/>

<br/><br/>

### 🎥 Movie Details Modal
<img src="screenshot/movie_modal.png" alt="Movie Details" width="90%"/>

<br/><br/>

### 🤖 Goku AI Chatbot
<img src="screenshot/chatbot.png" alt="Goku Chatbot" width="90%"/>

</div>

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🔍 **Semantic Search** | Search by intent, mood, or plot description — not just titles |
| 🎬 **Similar Movie Engine** | Get recommendations based on any movie with explanations |
| 🤖 **Goku Chatbot** | Conversational AI assistant trained on your movie database |
| 🌍 **Multi-Dataset** | Supports Hollywood and Bollywood datasets out of the box |
| 💡 **Explainable AI** | Every recommendation comes with a *why* |
| 🎨 **Netflix-Style UI** | Dark cinematic theme with smooth animations and poster overlays |
| ⚡ **Vector Search** | ChromaDB-powered embeddings for fast, accurate semantic retrieval |

---

## 🧠 How It Works

Instead of matching keywords, the system converts movie plots and your queries into **high-dimensional vectors** using Sentence Transformers. Movies with semantically similar meanings cluster together in vector space — so a search for *"emotional father-daughter bond"* surfaces the right films even if those words never appear in the plot.

```
Your Query
    │
    ▼
Sentence Transformer
(text → vector embedding)
    │
    ▼
ChromaDB Vector Search
(cosine similarity against all movies)
    │
    ▼
Top-N Similar Movies
    │
    ▼
Explanation Engine + UI Display
```

### 🤖 Goku Chatbot Architecture

Goku is a **Retrieval-Augmented Generation (RAG)** chatbot. It retrieves relevant movies from the vector database and uses that context to answer conversationally.

```
User Message
    │
    ▼
Embedding Generation
    │
    ▼
ChromaDB Retrieval (relevant movies)
    │
    ▼
Prompt Construction with movie context
    │
    ▼
Gemini API  ──(no API key?)──▶  Retrieval-only fallback
    │
    ▼
AI Response
```

> **No Gemini API key?** No problem. Goku falls back to retrieval-only answers directly from the dataset.

---

## 🧱 Project Structure

```
ai-movie-recommender/
│
├── backend/
│   ├── app.py                        # Flask application entry point
│   ├── config.py                     # Configuration and environment variables
│   ├── import_movies.py              # Dataset importer + embedding generator
│   │
│   ├── recommender/
│   │   ├── collection_manager.py     # ChromaDB collection management
│   │   └── service.py                # Core recommendation logic
│   │
│   ├── embeddings/
│   │   └── provider.py               # Sentence Transformer wrapper
│   │
│   ├── chatbot/
│   │   ├── chatbot_service.py        # Goku chatbot orchestration
│   │   ├── retriever.py              # RAG retrieval layer
│   │   ├── prompt_template.py        # LLM prompt engineering
│   │   └── routes.py                 # Chatbot API routes
│   │
│   ├── hollywood_movies.csv
│   └── bollywood_movies.csv
│
├── frontend/
│   ├── templates/
│   │   └── index.html                # Jinja2 HTML template
│   └── static/
│       ├── css/                      # Stylesheets
│       ├── js/                       # Client-side logic
│       └── images/                   # Static assets
│
├── screenshots/                      # README screenshots
├── requirements.txt
└── README.md
```

---

## 🧰 Tech Stack

### Backend
- **Python 3.10+** — core language
- **Flask** — lightweight web framework
- **Pandas** — CSV data ingestion and processing

### AI / Vector Search
- **Sentence Transformers** — text-to-vector embedding generation
- **ChromaDB** — local vector database for semantic similarity search

### Frontend
- **HTML / CSS / Bootstrap** — responsive UI
- **JavaScript** — dynamic interactions, modal rendering, chat UI

### AI Chatbot
- **RAG (Retrieval-Augmented Generation)** — context-grounded responses
- **Google Gemini API** *(optional)* — LLM backbone for natural language replies

---

## ⚙️ Installation

### Prerequisites
- Python 3.10 or higher
- pip

---

### 1. Clone the repository

```bash
git clone https://github.com/anasjahagirdar/ai-movie-recommender.git
cd ai-movie-recommender
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows:**
```bash
venv\Scripts\activate
```

**Mac / Linux:**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Import movie datasets

This step generates vector embeddings for all movies and loads them into ChromaDB.

```bash
python backend/import_movies.py --dataset hollywood
python backend/import_movies.py --dataset bollywood
```

> ⏳ First run may take a few minutes as embeddings are computed.

### 6. (Optional) Enable Gemini AI for Goku

**Windows PowerShell:**
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

**Mac / Linux:**
```bash
export GEMINI_API_KEY="your_api_key_here"
```

### 7. Run the application

```bash
python backend/app.py
```

### 8. Open in your browser

```
http://127.0.0.1:5000
```

---

## 🔌 API Reference

All endpoints accept and return JSON.

### `POST /api/search`
Semantic movie search from a natural language query.

```json
// Request
{ "query": "dark psychological thriller with a twist ending" }

// Response
{ "results": [ { "title": "...", "genre": "...", "rating": "...", ... } ] }
```

---

### `POST /api/similar`
Get movies similar to a given movie.

```json
// Request
{ "movie_id": "tt0816692" }
```

---

### `POST /api/explain`
Get an explanation for why a movie was recommended.

```json
// Request
{ "query": "space survival", "movie_id": "tt0816692" }

// Response
{ "explanation": "This movie was recommended because..." }
```

---

### `POST /api/chat`
Chat with Goku, the AI assistant.

```json
// Request
{ "message": "Suggest movies like Interstellar" }

// Response
{ "response": "Here are some movies you might love if you enjoyed Interstellar..." }
```

**Example questions to ask Goku:**
```
Suggest movies like Interstellar
Tell me about Inception
Best sci-fi movies of all time
What are the highest rated Bollywood movies?
Show me emotional family dramas
```

---

## 🧪 Testing

```bash
pytest
```

---

## 📈 Roadmap

- [ ] 🎞️ Movie trailer previews
- [ ] 🎙️ Voice-based search
- [ ] 👤 Personalized user profiles and watch history
- [ ] 🧠 AI mood-based recommendation mode
- [ ] 📺 Streaming platform availability integration

---

## 👨‍💻 Author

**Anas Jahagirdar**

[![GitHub](https://img.shields.io/badge/GitHub-anasjahagirdar-181717?style=for-the-badge&logo=github)](https://github.com/anasjahagirdar)

---

## ⭐ Support

If this project helped you or you find it interesting:

- ⭐ **Star** the repository
- 🍴 **Fork** it and build something cool
- 🐛 Open an **issue** for bugs or ideas
- 💬 Start a **discussion** for feature requests

---

<div align="center">

Made with ❤️ by <a href="https://github.com/anasjahagirdar">Anas Jahagirdar</a>

</div>