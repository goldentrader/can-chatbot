# API Reference - CAN 2025 RAG Chatbot

## Base URL
- **Development:** `http://localhost:8000/api`
- **Production:** `https://your-deployed-url/api`

## Authentication
Currently, all endpoints allow anonymous access (`AllowAny` permission). For production, implement JWT or API key authentication.

---

## Endpoints

### 1. Health Check
```http
GET /health/
```
**Description:** Check if the API is running

**Response:**
```json
{
  "status": "ok"
}
```

**Status Code:** 200 OK

---

### 2. Chat (RAG Pipeline)
```http
POST /chat/
Content-Type: application/json
```

**Description:** Main RAG chatbot endpoint. Retrieves relevant documents and generates response using Azure OpenAI.

**Request Body:**
```json
{
  "query": "What is CAN 2025?",
  "language": "en",
  "conversation_id": "optional-uuid-or-null"
}
```

**Parameters:**
- `query` (required, string): User's question
- `language` (optional, string): `en` (English), `fr` (French), `ar` (Arabic). Default: `en`
- `conversation_id` (optional, string): UUID to maintain conversation history. If null, new conversation is created.

**Response:**
```json
{
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "response": "CAN 2025 is the Africa Cup of Nations tournament hosted in Morocco, featuring 16 teams...",
  "confidence": 0.85,
  "sources": [
    {
      "title": "CAN 2025 Overview",
      "source": "https://example.com/can-2025",
      "score": 0.92
    },
    {
      "title": "Morocco National Team",
      "source": "https://example.com/morocco",
      "score": 0.88
    }
  ]
}
```

**Status Codes:**
- 200 OK: Success
- 400 Bad Request: Missing `query` parameter
- 500 Internal Server Error: Azure service error or misconfiguration

**Example cURL:**
```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Who are the favorites to win?",
    "language": "en"
  }'
```

---

### 3. Teams List
```http
GET /teams/
```

**Description:** List all teams in CAN 2025

**Query Parameters:**
- `name` (optional): Filter by team name (substring match)
- `country_code` (optional): Filter by country code (exact match)
- `limit` (optional): Number of results (default: all)
- `offset` (optional): Pagination offset

**Response:**
```json
{
  "count": 16,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Morocco",
      "country_code": "MAR"
    },
    {
      "id": 2,
      "name": "Egypt",
      "country_code": "EGY"
    }
  ]
}
```

**Status Codes:** 200 OK

**Example cURL:**
```bash
# List all teams
curl http://localhost:8000/api/teams/

# Filter by name
curl http://localhost:8000/api/teams/?name=Morocco

# Filter by country code
curl http://localhost:8000/api/teams/?country_code=MAR
```

---

### 4. Team Detail
```http
GET /teams/{id}/
```

**Description:** Get details of a specific team

**Parameters:**
- `id` (required, integer): Team ID

**Response:**
```json
{
  "id": 1,
  "name": "Morocco",
  "country_code": "MAR"
}
```

**Status Codes:**
- 200 OK
- 404 Not Found: Team doesn't exist

---

### 5. Matches List
```http
GET /matches/
```

**Description:** List all matches in CAN 2025

**Query Parameters:**
- `group` (optional): Filter by group (A, B, C, D)
- `date` (optional): Filter by date (YYYY-MM-DD)
- `home_team` (optional): Filter by home team ID
- `away_team` (optional): Filter by away team ID

**Response:**
```json
{
  "count": 48,
  "results": [
    {
      "id": 1,
      "date": "2025-01-15T20:00:00Z",
      "home_team": {
        "id": 1,
        "name": "Morocco",
        "country_code": "MAR"
      },
      "away_team": {
        "id": 2,
        "name": "Egypt",
        "country_code": "EGY"
      },
      "home_score": null,
      "away_score": null,
      "group": "A"
    }
  ]
}
```

**Status Codes:** 200 OK

**Example cURL:**
```bash
# List all matches
curl http://localhost:8000/api/matches/

# Filter by group
curl http://localhost:8000/api/matches/?group=A

# Filter by home team
curl http://localhost:8000/api/matches/?home_team=1
```

---

### 6. Match Detail
```http
GET /matches/{id}/
```

**Parameters:**
- `id` (required, integer): Match ID

**Response:**
```json
{
  "id": 1,
  "date": "2025-01-15T20:00:00Z",
  "home_team": {...},
  "away_team": {...},
  "home_score": 2,
  "away_score": 1,
  "group": "A"
}
```

---

### 7. Standings
```http
GET /matches/standings/
```

**Description:** Get group standings (matches grouped by group)

**Response:**
```json
{
  "A": [
    {
      "id": 1,
      "date": "2025-01-15T20:00:00Z",
      "home_team": {...},
      "away_team": {...},
      "home_score": 2,
      "away_score": 1,
      "group": "A"
    }
  ],
  "B": [...],
  "C": [...],
  "D": [...]
}
```

---

### 8. Sentiment Analysis
```http
GET /sentiment/
```

**Description:** Get average sentiment for all teams

**Response:**
```json
[
  {
    "team__name": "Morocco",
    "avg_sentiment": 0.85
  },
  {
    "team__name": "Egypt",
    "avg_sentiment": 0.72
  }
]
```

**Notes:**
- Sentiment ranges from -1.0 (very negative) to 1.0 (very positive)
- Based on SentimentRecord entries (typically from social media analysis)

---

## Documentation

### Interactive API Docs (Swagger UI)
- **URL:** `http://localhost:8000/api/docs/`
- **Features:** Try endpoints directly in browser, see schemas, parameter types

### ReDoc (Alternative Docs)
- **URL:** `http://localhost:8000/api/redoc/`

### OpenAPI Schema
- **URL:** `http://localhost:8000/api/schema/`
- **Format:** JSON
- **Use:** For code generation, API testing tools, etc.

---

## Error Handling

### Standard Error Response
```json
{
  "error": "Error type",
  "detail": "Detailed error message"
}
```

### Common Errors

**400 Bad Request**
```json
{
  "error": "Missing 'query' in request"
}
```

**404 Not Found**
```json
{
  "detail": "Not found."
}
```

**500 Internal Server Error**
```json
{
  "error": "Internal server error",
  "detail": "RuntimeError: OpenAI client not configured"
}
```

---

## Rate Limiting & Throttling

Not implemented by default. For production, add:
- DRF throttling classes
- Azure API Management
- CDN caching headers

---

## CORS Headers

Responses include CORS headers for cross-origin requests:
```
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization
```

---

## Pagination

List endpoints support pagination:
```http
GET /teams/?limit=10&offset=0
```

Response includes:
```json
{
  "count": 16,
  "next": "http://localhost:8000/api/teams/?limit=10&offset=10",
  "previous": null,
  "results": [...]
}
```

---

## Admin API

Django admin panel provides CRUD operations:
- **URL:** `http://localhost:8000/admin/`
- **Auth:** Django admin user (create with `createsuperuser`)
- **Models:** Team, Match, RAGDocument, SentimentRecord, Conversation, Message

---

## Implementation Notes

### RAG Pipeline Flow
1. User sends query via `/chat/` endpoint
2. Backend searches RAG documents using Azure Cognitive Search (hybrid semantic + keyword)
3. Top-5 relevant documents are retrieved
4. Documents + query sent to Azure OpenAI GPT-4
5. Response generated with confidence score
6. Sources and conversation stored in Cosmos DB

### Conversation Persistence
- Conversations and messages automatically saved to Cosmos DB and local DB
- Conversation ID returned in chat response
- Reuse conversation ID to maintain context

### Multi-language Support
- Query language specified via `language` parameter
- System prompt adapts to requested language
- Azure OpenAI translates if needed

---

## Testing Endpoints

### Using cURL
```bash
# Chat
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"query":"Test","language":"en"}' | python -m json.tool

# Teams
curl http://localhost:8000/api/teams/ | python -m json.tool
```

### Using Python
```python
import requests

response = requests.post(
    'http://localhost:8000/api/chat/',
    json={'query': 'What is CAN 2025?', 'language': 'en'}
)
print(response.json())
```

### Using JavaScript
```javascript
const response = await fetch('/api/chat/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: 'What is CAN 2025?', language: 'en' })
});
const data = await response.json();
console.log(data);
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-02 | Initial release |

---

## Support & Issues

- **Documentation:** See [README.md](../README.md) and [QUICKSTART.md](../QUICKSTART.md)
- **Deployment:** See [DEPLOYMENT.md](../DEPLOYMENT.md)
- **Code:** Check source in `backend/chatbot/` and `frontend/src/`
