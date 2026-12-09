# Palmmind RAG Backend

An AI-powered document question-answering backend built using **Retrieval-Augmented Generation (RAG)**, Google Gemini, FastAPI, Qdrant, and Redis.

Palmmind allows users to upload PDF and TXT documents, ask questions about their contents, maintain conversational context, and book interviews through natural language conversations.

## Features

- **Document Upload:** Supports PDF and TXT documents.
- **Text Extraction:** Extracts text from uploaded documents.
- **Text Chunking:** Supports fixed-size and recursive chunking strategies.
- **Embedding Generation:** Generates vector embeddings using Google's Gemini embedding model.
- **Vector Database:** Stores and retrieves document embeddings using Qdrant.
- **Conversational RAG:** Generates context-aware answers using a custom RAG pipeline.
- **Chat Memory:** Maintains multi-turn conversation history using Redis.
- **Interview Booking:** Extracts interview details such as name, email, date, and time using an LLM.
- **Database Storage:** Stores document metadata and interview booking information using SQLite and SQLAlchemy.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API framework |
| Google Gemini | Text generation and embeddings |
| Qdrant | Vector database |
| Redis | Conversational memory |
| SQLite | Relational database |
| SQLAlchemy | Database ORM |
| Docker | Running infrastructure services |
| Pytest | Automated testing |

## Architecture

The application follows a modular service-based architecture.

```text
palmmind-rag-backend/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── sample_documents/
├── tests/
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── README.md
```

### RAG Pipeline

1. A user uploads a PDF or TXT document.
2. The backend extracts its text.
3. Text is divided into smaller chunks using the selected chunking strategy.
4. Gemini generates embeddings for the chunks.
5. Embeddings and associated metadata are stored in Qdrant.
6. A user submits a question.
7. The system retrieves relevant document chunks using semantic similarity.
8. Gemini generates an answer using the retrieved context.

### Conversational Memory

Redis stores conversation history using session IDs, allowing the system to maintain context across multiple messages.

### Interview Booking

The booking service uses Gemini to extract interview details from natural language messages. It identifies missing information, validates the extracted details, and stores confirmed bookings in SQLite.

## Getting Started

1. Clone the repository.
2. Install dependencies using `pip install -r requirements.txt`.
3. Configure the required environment variables in a `.env` file.
4. Start Qdrant and Redis using Docker.
5. Run the application using `uvicorn app.main:app --reload`.

Access the interactive API documentation at:

`http://127.0.0.1:8000/docs`

**Note:** A valid Google Gemini API key and running Qdrant and Redis services are required.

### Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| POST | `/api/v1/documents/upload` | Upload and index documents |
| POST | `/api/v1/chat/` | Conversational RAG |
| POST | `/api/v1/bookings/` | Interview booking |

Use Swagger UI to inspect request parameters, submit documents, and test the endpoints.

## Running Tests

Run the complete automated test suite:

```powershell
python -m pytest -v
```

The project test suite currently contains 16 tests covering chunking, embeddings, Qdrant, document ingestion, document APIs, chat APIs, and booking APIs.

## Author

**Yesha Khadka**

GitHub: https://github.com/Yeshakh

## License

This project was developed as a AI/ML internship project.