# CAN 2025 RAG Chatbot

A production-ready Django + React chatbot with Azure integration for the Africa Cup of Nations 2025 (CAN 2025). Implements a RAG (Retrieval-Augmented Generation) pipeline using Azure OpenAI, Cognitive Search, and Cosmos DB.

## Features

- **RAG Pipeline:** Hybrid semantic + keyword search with Azure Cognitive Search
- **Multi-language Support:** English, French, Arabic
- **Conversation Persistence:** Cosmos DB for NoSQL storage, PostgreSQL for relational data
- **Real-time UI:** React with Moroccan theme (green/red/gold)
- **OpenAPI/Swagger Docs:** DRF-Spectacular for interactive API documentation
- **Django Admin:** Full CRUD for teams, matches, documents, and sentiment records
- **Error Handling & Logging:** Structured logging with JSON output for production
- **Azure-ready:** Function App wrapper, Key Vault integration, managed identities

## Architecture

```
┌─────────────────────┐
│   React Frontend    │  (Vite, localhost:3000)
│   - ChatBot UI      │
│   - Real-time msgs  │
└──────────┬──────────┘
           │
           ▼ /api
┌─────────────────────────────────────┐
│   Django Backend (DRF)              │  (localhost:8000)
│   - Teams/Matches ViewSets          │
│   - Chat RAG Endpoint               │
│   - Health/Sentiment endpoints      │
│   - Admin panel                     │
└──────────┬──────────────────────────┘
           │
    ┌──────┼──────┬──────────┐
    ▼      ▼      ▼          ▼
  PostgreSQL  Azure OpenAI  Cognitive Search  Cosmos DB
  (SQLite     (GPT-4)       (Vector DB)       (Conversations)
   dev)
```

## Quick Start (Local Development)

### Prerequisites
- Python 3.10+
- Node.js 18+
- pip, npm

### Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your settings (or leave defaults for local dev)
python manage.py migrate
python manage.py createsuperuser  # Create admin user
python manage.py runserver 127.0.0.1:8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run start  # Runs on localhost:3000 with API proxy to :8000
```

Both servers should now be running:
- **Frontend:** http://localhost:3000/
- **Backend API:** http://localhost:8000/api/
- **API Docs:** http://localhost:8000/api/docs/ (Swagger UI)
- **Admin Panel:** http://localhost:8000/admin/

## API Endpoints

### Health Check
```
GET /api/health/
Response: {"status": "ok"}
```

### Chat (RAG)
```
POST /api/chat/
Content-Type: application/json

{
  "query": "What is CAN 2025?",
  "language": "en",
  "conversation_id": "optional-uuid"
}

Response:
{
  "conversation_id": "uuid",
  "response": "CAN 2025 is...",
  "confidence": 0.85,
  "sources": [
    {
      "title": "CAN 2025 Overview",
      "source": "https://...",
      "score": 0.92
    }
  ]
}
```

### Teams
```
GET /api/teams/
GET /api/teams/?name=Morocco
GET /api/teams/{id}/

Response:
[
  {"id": 1, "name": "Morocco", "country_code": "MAR"}
]
```

### Matches
```
GET /api/matches/
GET /api/matches/?group=A
GET /api/matches/standings/
GET /api/matches/{id}/

Response:
[
  {
    "id": 1,
    "date": "2025-01-15T20:00:00Z",
    "home_team": {"id": 1, "name": "Morocco", ...},
    "away_team": {"id": 2, "name": "Egypt", ...},
    "home_score": 2,
    "away_score": 1,
    "group": "A"
  }
]
```

### Sentiment
```
GET /api/sentiment/

Response:
[
  {"team__name": "Morocco", "avg_sentiment": 0.75}
]
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
# Django
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com
DB_ENGINE=django.db.backends.sqlite3  # or psycopg2
DB_NAME=db.sqlite3

# Azure Services (optional for local dev, required for production)
AZURE_OPENAI_ENDPOINT=https://your-instance.openai.azure.com/
AZURE_OPENAI_KEY=your-key
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net/
AZURE_SEARCH_KEY=your-key
AZURE_COSMOS_ENDPOINT=https://your-cosmos.documents.azure.com:443/
AZURE_COSMOS_KEY=your-key
COSMOS_DATABASE=chatdb
COSMOS_CONTAINER=conversations

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

## Running Tests

```bash
cd backend
python manage.py test chatbot.tests
```

## Django Admin

Access the admin panel at http://localhost:8000/admin/ with your superuser credentials. Manage:
- Teams and matches
- RAG documents for indexing
- Sentiment records
- Conversations and messages

## Production Deployment (Azure)

See [AZURE_DEPLOYMENT.md](backend/AZURE_DEPLOYMENT.md) for:
- Azure Function App setup
- Key Vault integration
- PostgreSQL configuration
- Cosmos DB setup
- Static Web Apps for frontend

### Summary
1. Create Azure resources (Function App, OpenAI, Search, Cosmos DB, PostgreSQL)
2. Set environment variables via Key Vault
3. Deploy backend via `func azure functionapp publish <name>`
4. Deploy frontend via Azure Static Web Apps
5. Configure CORS and SSL

## Project Structure

```
CAN_Chatbot/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── function_app.py (Azure Functions entry point)
│   ├── AZURE_DEPLOYMENT.md
│   ├── project/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── chatbot/
│       ├── models.py (Team, Match, Conversation, Message, RAGDocument, SentimentRecord)
│       ├── views.py (DRF ViewSets + Chat endpoint)
│       ├── serializers.py
│       ├── rag_service.py (Azure OpenAI + Search integration)
│       ├── cosmos_client.py (Cosmos DB persistence)
│       ├── middleware.py (CORS + error handling)
│       ├── admin.py
│       ├── urls.py
│       ├── tests.py
│       └── logging_config.py
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   ├── src/
│   │   ├── index.jsx
│   │   ├── App.jsx
│   │   ├── styles.css
│   │   └── components/
│   │       └── ChatBot.jsx (Main UI component)
│   └── public/
│       └── index.html (public assets)
└── infrastructure/
    ├── main.tf (Azure resources: Search, Cosmos, App Service, Static Web App)
    └── variables.tf
```

## Key Dependencies

**Backend:**
- Django 4.2.7, DRF 3.14.0, drf-spectacular 0.27.1
- openai 1.3.9 (Azure OpenAI SDK)
- azure-search-documents 11.4.0
- azure-cosmos 4.4.0
- azure-identity 1.15.0

**Frontend:**
- React 18.2.0
- Vite 4.5.14
- Axios 1.4.0

**Infrastructure:**
- Terraform 1.5+
- azurerm provider 3.70+

## Error Handling & Logging

The application uses structured JSON logging:
- Console output during development
- File logging to `chatbot.log`
- Azure Application Insights integration ready

Error responses include:
- Status codes (400 for bad request, 500 for server errors)
- Descriptive error messages
- Request tracing for debugging

## License

MIT

## Support

For issues or questions, refer to the [Django documentation](https://docs.djangoproject.com/), [DRF docs](https://www.django-rest-framework.org/), and [Azure documentation](https://learn.microsoft.com/en-us/azure/).

