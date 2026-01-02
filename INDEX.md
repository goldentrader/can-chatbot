# CAN 2025 RAG Chatbot - Project Index

Welcome! This is a **complete, production-ready** implementation of a RAG-powered chatbot for the Africa Cup of Nations 2025.

## 📚 Documentation Map

Start here based on what you want to do:

### 🚀 Just Want to Run It?
→ Read [**QUICKSTART.md**](QUICKSTART.md) (5 minutes)

### 📖 Want to Understand Everything?
→ Read [**README.md**](README.md) (full architecture, features, setup)

### 🔗 Want to Know About the API?
→ Read [**API.md**](API.md) (all endpoints with examples)

### ☁️ Want to Deploy to Azure?
→ Read [**DEPLOYMENT.md**](DEPLOYMENT.md) (step-by-step Azure setup)

### 📊 Want the Project Summary?
→ Read [**IMPLEMENTATION_SUMMARY.md**](IMPLEMENTATION_SUMMARY.md) (what's included, statistics)

---

## 🏗️ Project Structure

```
CAN_Chatbot/
├── README.md                      👈 Full documentation
├── QUICKSTART.md                  👈 Quick start guide
├── DEPLOYMENT.md                  👈 Azure deployment
├── API.md                         👈 API reference
├── IMPLEMENTATION_SUMMARY.md      👈 Project summary
├── INDEX.md                       👈 This file
├── .gitignore                     
├── verify_setup.sh                # Verify project setup
├── start.sh                       # One-command startup script
│
├── backend/                       # Django REST API
│   ├── manage.py
│   ├── requirements.txt           # All Python dependencies
│   ├── .env.example               # Environment template
│   ├── load_sample_data.py        # Sample data loader
│   ├── AZURE_DEPLOYMENT.md        # Azure-specific setup
│   ├── project/                   # Django project
│   │   ├── settings.py            # Configuration
│   │   ├── urls.py                # URL routing
│   │   └── wsgi.py                # WSGI app
│   └── chatbot/                   # Main Django app
│       ├── models.py              # Database models
│       ├── views.py               # REST endpoints
│       ├── serializers.py         # DRF serializers
│       ├── rag_service.py         # RAG pipeline
│       ├── cosmos_client.py       # Cosmos DB client
│       ├── middleware.py          # CORS + error handling
│       ├── logging_setup.py       # Structured logging
│       ├── utils.py               # Utility functions
│       ├── urls.py                # App routing
│       ├── admin.py               # Django admin
│       ├── apps.py                # App config
│       ├── tests.py               # Unit tests
│       └── migrations/            # Database migrations
│
├── frontend/                      # React web UI
│   ├── package.json               # NPM dependencies
│   ├── vite.config.js             # Vite configuration
│   ├── index.html                 # HTML entry point
│   ├── public/                    # Static assets
│   └── src/
│       ├── index.jsx              # React mount point
│       ├── App.jsx                # Root component
│       ├── styles.css             # Global styles
│       └── components/
│           └── ChatBot.jsx        # Main chatbot component
│
└── infrastructure/                # Azure deployment
    ├── main.tf                    # Terraform resources
    └── variables.tf               # Terraform variables
```

---

## 🎯 Quick Navigation

### For Getting Started
| Want to... | Read... | Time |
|-----------|---------|------|
| Run locally | [QUICKSTART.md](QUICKSTART.md) | 5 min |
| Understand project | [README.md](README.md) | 15 min |
| Deploy to Azure | [DEPLOYMENT.md](DEPLOYMENT.md) | 30 min |
| See API endpoints | [API.md](API.md) | 10 min |
| Know what's inside | [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | 10 min |

### For Specific Tasks
| Task | Location |
|------|----------|
| Change Django settings | `backend/project/settings.py` |
| Add new API endpoint | `backend/chatbot/views.py` |
| Modify chat UI | `frontend/src/components/ChatBot.jsx` |
| Update styles | `frontend/src/styles.css` |
| Configure Azure | `backend/AZURE_DEPLOYMENT.md` |
| Create admin user | Run: `python manage.py createsuperuser` |
| Load sample data | Run: `python manage.py shell < load_sample_data.py` |
| Run tests | Run: `python manage.py test chatbot.tests` |

---

## 🚀 Quick Commands

### Setup
```bash
./verify_setup.sh      # Check all files are present
./start.sh            # Start both servers automatically
```

### Manual Setup
```bash
# Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver 127.0.0.1:8000

# Frontend (in new terminal)
cd frontend
npm install
npm run start
```

### Useful URLs
- Frontend: http://localhost:3000
- API: http://localhost:8000/api/
- API Docs: http://localhost:8000/api/docs/ (Swagger)
- Admin: http://localhost:8000/admin/

---

## 📊 What's Included

### Backend (Django 4.2.7 + DRF 3.14)
✅ RESTful API with 8+ endpoints  
✅ RAG pipeline with Azure OpenAI + Cognitive Search  
✅ Dual database (PostgreSQL/SQLite + Cosmos DB)  
✅ Full CRUD operations for teams, matches, documents  
✅ Conversation persistence  
✅ Multi-language support (EN, FR, AR)  
✅ Structured JSON logging  
✅ Comprehensive error handling  
✅ OpenAPI/Swagger documentation  
✅ Django admin panel  

### Frontend (React 18.2 + Vite 4.5)
✅ Interactive chatbot UI  
✅ Real-time message display  
✅ Multi-language selector  
✅ Source attribution  
✅ Confidence indicators  
✅ Moroccan theme colors  
✅ Responsive design  
✅ Error handling  

### Infrastructure (Terraform 1.5+)
✅ Azure resource definitions  
✅ Cognitive Search setup  
✅ Cosmos DB configuration  
✅ App Service provisioning  
✅ Variable templates  

### Documentation
✅ Complete README  
✅ Quick start guide  
✅ Azure deployment guide  
✅ Full API reference  
✅ Project summary  
✅ Implementation details  

---

## 🔧 Technologies

| Layer | Technology | Version |
|-------|-----------|---------|
| Backend | Django | 4.2.7 |
| | DRF | 3.14.0 |
| | OpenAI SDK | 1.3.9 |
| | Azure Cosmos | 4.4.0 |
| Frontend | React | 18.2.0 |
| | Vite | 4.5.14 |
| | Axios | 1.4.0 |
| Infrastructure | Terraform | 1.5+ |
| | Azure Provider | 3.70+ |

---

## 📈 Next Steps

### First Time?
1. Read [QUICKSTART.md](QUICKSTART.md)
2. Run `./verify_setup.sh`
3. Run `./start.sh`
4. Visit http://localhost:3000

### Want to Deploy?
1. Read [DEPLOYMENT.md](DEPLOYMENT.md)
2. Set up Azure resources
3. Configure environment variables
4. Deploy backend and frontend

### Want to Extend?
1. Read [README.md](README.md) architecture section
2. Check existing code in `backend/chatbot/` and `frontend/src/`
3. Add new models, views, or components
4. Write tests in `backend/chatbot/tests.py`

---

## ✨ Features Highlight

### RAG Pipeline
Documents → Cognitive Search (hybrid) → Azure OpenAI GPT-4 → Response with sources

### Multi-language
English, French, Arabic support with language-aware prompts

### Persistence
Conversations stored in Cosmos DB, relational data in PostgreSQL/SQLite

### Real-time UI
Live message display, confidence scores, source links

### Production Ready
Error handling, logging, CORS, security, testing

---

## 📞 Support

- **Issues?** Check the relevant documentation file
- **Setup problems?** See [QUICKSTART.md](QUICKSTART.md) troubleshooting
- **API questions?** See [API.md](API.md)
- **Azure issues?** See [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 📋 Checklists

### Before Running
- [ ] Python 3.10+ installed
- [ ] Node.js 18+ installed
- [ ] Git installed
- [ ] Enough disk space (~500MB for venv + node_modules)

### After Running
- [ ] Backend running on :8000
- [ ] Frontend running on :3000
- [ ] Admin panel accessible at :8000/admin/
- [ ] API docs at :8000/api/docs/

### Before Deploying
- [ ] Azure account created
- [ ] Resource group available
- [ ] Terraform installed
- [ ] Azure CLI authenticated

---

## 🎓 Learning Resources

- Django: https://docs.djangoproject.com/
- DRF: https://www.django-rest-framework.org/
- React: https://react.dev/
- Vite: https://vitejs.dev/
- Azure: https://learn.microsoft.com/en-us/azure/
- Terraform: https://www.terraform.io/docs

---

## 📄 File Quick Reference

| File | Purpose |
|------|---------|
| `.env` | Environment variables (local) |
| `.env.example` | Environment template |
| `manage.py` | Django management commands |
| `requirements.txt` | Python dependencies |
| `package.json` | Node.js dependencies |
| `settings.py` | Django configuration |
| `models.py` | Database models |
| `views.py` | API endpoints |
| `ChatBot.jsx` | Main UI component |
| `main.tf` | Terraform resources |

---

**Status:** ✅ Production Ready  
**Version:** 1.0  
**Last Updated:** January 2, 2026  

---

*Happy coding! 🚀 Start with [QUICKSTART.md](QUICKSTART.md)*
