# Quick Start Guide - CAN 2025 RAG Chatbot

## 🚀 Get Running in 5 Minutes

### Local Development (Linux/Mac)

```bash
# 1. Backend Setup
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# 2. Database
python manage.py migrate
python manage.py createsuperuser  # Create admin user
python manage.py runserver 127.0.0.1:8000 &

# 3. Frontend Setup (new terminal)
cd frontend
npm install
npm run start &  # Opens http://localhost:3000

# Both servers are now running! 🎉
# - Frontend: http://localhost:3000
# - API: http://localhost:8000/api/
# - Admin: http://localhost:8000/admin/
# - Docs: http://localhost:8000/api/docs/
```

### Windows

Replace `source .venv/bin/activate` with `.venv\Scripts\activate`

## 📊 Load Sample Data (Optional)

```bash
cd backend
python manage.py shell < ../load_sample_data.py
```

This populates:
- 16 CAN 2025 teams
- Group stage matches
- Sample RAG documents
- Sentiment records

## 🔗 Test the API

### Health Check
```bash
curl http://localhost:8000/api/health/
# Response: {"status":"ok"}
```

### List Teams
```bash
curl http://localhost:8000/api/teams/
```

### Chat (Requires Azure credentials)
```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"query":"What is CAN 2025?","language":"en"}'
```

### Open API Documentation
Visit http://localhost:8000/api/docs/ for interactive Swagger UI

## 🏠 Admin Panel

1. Go to http://localhost:8000/admin/
2. Login with superuser credentials
3. Manage teams, matches, documents, and sentiment

## ⚙️ Configuration

### For Local Testing
The `.env.example` has defaults. You can leave it as-is or set:

```env
DJANGO_DEBUG=True
DB_ENGINE=django.db.backends.sqlite3
# Azure services are optional for local testing
```

### For Azure Deployment
Set these in `.env` or Azure Key Vault:

```env
AZURE_OPENAI_ENDPOINT=https://your-instance.openai.azure.com/
AZURE_OPENAI_KEY=your-key
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net/
AZURE_SEARCH_KEY=your-key
AZURE_COSMOS_ENDPOINT=https://your-cosmos.documents.azure.com:443/
AZURE_COSMOS_KEY=your-key
```

## 🧪 Run Tests

```bash
cd backend
python manage.py test chatbot.tests
```

## 📁 Project Structure

```
CAN_Chatbot/
├── backend/               # Django + DRF
│   ├── chatbot/          # Main app
│   │   ├── models.py     # Teams, Matches, Messages, RAGDocuments
│   │   ├── views.py      # DRF ViewSets + Chat endpoint
│   │   ├── rag_service.py # RAG pipeline with Azure OpenAI
│   │   ├── middleware.py  # CORS + error handling
│   │   └── tests.py      # Unit tests
│   ├── project/          # Django settings
│   └── manage.py         # Django management
├── frontend/             # React + Vite
│   ├── src/
│   │   ├── App.jsx       # Main app
│   │   └── components/ChatBot.jsx  # Chat UI
│   ├── index.html
│   └── package.json
└── infrastructure/       # Terraform (optional)
    └── main.tf          # Azure resources
```

## 🔍 Key Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/health/` | Health check |
| POST | `/api/chat/` | RAG chatbot (main) |
| GET | `/api/teams/` | List all teams |
| GET | `/api/matches/` | List all matches |
| GET | `/api/matches/standings/` | Group standings |
| GET | `/api/sentiment/` | Team sentiment analysis |
| GET | `/api/docs/` | Swagger UI |

## 🆘 Troubleshooting

**"Command not found: python"**
→ Use `python3` instead

**"Port 8000 is already in use"**
→ Kill the process: `lsof -ti:8000 | xargs kill -9`

**"ModuleNotFoundError: No module named 'django'"**
→ Activate venv: `source .venv/bin/activate`

**Chat returns error about OpenAI not configured**
→ This is expected. Azure credentials are needed for chat. Other endpoints work fine.

**Frontend shows 404**
→ Make sure Vite is running: `npm run start` in frontend folder

## 📚 Next Steps

1. **Add your teams/matches:** Use Django admin or load sample data
2. **Index documents:** Create RAGDocument entries in admin
3. **Configure Azure (production):** Follow [DEPLOYMENT.md](DEPLOYMENT.md)
4. **Deploy to Azure:** Use Terraform + Azure Functions

## 💬 Example Query Flow

```
User: "Who are the favorites?"
  ↓
Frontend sends: POST /api/chat/ with query
  ↓
Backend:
  1. Searches RAG documents in Cosmos DB
  2. Retrieves top-5 relevant documents
  3. Sends documents + query to Azure OpenAI GPT-4
  4. Gets response with confidence score
  5. Returns with source citations
  ↓
Frontend displays response with sources
```

## 📖 Learn More

- [Django Docs](https://docs.djangoproject.com/)
- [DRF Docs](https://www.django-rest-framework.org/)
- [React Docs](https://react.dev/)
- [Azure OpenAI](https://learn.microsoft.com/en-us/azure/cognitive-services/openai/)
- [Terraform Docs](https://www.terraform.io/docs)

---

**Questions?** Check the main [README.md](README.md) or [DEPLOYMENT.md](DEPLOYMENT.md) for more details.
