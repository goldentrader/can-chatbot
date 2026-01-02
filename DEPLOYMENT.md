# Deployment & Scaling Guide for CAN 2025 RAG Chatbot

## Local Development

All commands should be run from the respective directories.

### Backend

```bash
cd backend

# Initial setup
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Database
python manage.py migrate
python manage.py createsuperuser

# Load sample data
python manage.py shell < ../load_sample_data.py

# Run server
python manage.py runserver 127.0.0.1:8000

# Run tests
python manage.py test chatbot.tests

# Access admin
# http://localhost:8000/admin/
```

### Frontend

```bash
cd frontend
npm install
npm run start  # http://localhost:3000
npm run build  # Production build
```

## Azure Deployment

### Prerequisites
- Azure CLI installed and authenticated
- Terraform 1.5+
- Resource Group created in Azure

### Step 1: Set Up Infrastructure with Terraform

```bash
cd infrastructure

# Edit variables
nano terraform.tfvars  # Set resource_group_name, location, prefix

terraform init
terraform plan
terraform apply
```

### Step 2: Create Azure OpenAI Service

Via Azure Portal or CLI:
```bash
az cognitiveservices account create \
  --name my-openai \
  --resource-group my-rg \
  --kind OpenAI \
  --sku S0 \
  --location westeurope

# Deploy GPT-4 model
az cognitiveservices account deployment create \
  --name my-openai \
  --resource-group my-rg \
  --deployment-name gpt-4 \
  --model-name gpt-4 \
  --model-version 0613 \
  --model-format OpenAI \
  --capacity 1
```

### Step 3: Set Up Key Vault

```bash
az keyvault create \
  --name my-kv \
  --resource-group my-rg \
  --enable-rbac-authorization true

# Add secrets
az keyvault secret set --vault-name my-kv --name DJANGO-SECRET-KEY --value <secret>
az keyvault secret set --vault-name my-kv --name AZURE-OPENAI-ENDPOINT --value <endpoint>
az keyvault secret set --vault-name my-kv --name AZURE-OPENAI-KEY --value <key>
# ... add all required secrets
```

### Step 4: Configure PostgreSQL or Cosmos DB

```bash
# PostgreSQL (relational data)
az postgres server create \
  --name my-postgres \
  --resource-group my-rg \
  --admin-user dbadmin \
  --admin-password <password> \
  --sku-name B_Gen5_2 \
  --tier Basic

# Cosmos DB (conversations)
az cosmosdb create \
  --name my-cosmos \
  --resource-group my-rg \
  --default-consistency-level Session
```

### Step 5: Deploy Django Backend via Azure Functions

```bash
# Install Azure Functions CLI
curl https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > microsoft.gpg
sudo mv microsoft.gpg /etc/apt/trusted.gpg.d/
sudo sh -c 'echo "deb [arch=amd64,arm64,armhf signed-by=/etc/apt/trusted.gpg.d/microsoft.gpg] https://packages.microsoft.com/repos/azure-cli/ focal main" > /etc/apt/sources.list.d/azure-cli.list'
sudo apt-get update
sudo apt-get install azure-functions-core-tools-4

# Create Function App
az functionapp create \
  --name my-chatbot-func \
  --resource-group my-rg \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4

# Configure app settings from Key Vault
# (via Portal or az functionapp config appsettings set)

# Deploy
cd backend
func azure functionapp publish my-chatbot-func
```

### Step 6: Deploy React Frontend via Static Web Apps

```bash
az staticwebapp create \
  --name my-chatbot-web \
  --resource-group my-rg \
  --source https://github.com/your-repo \
  --branch main \
  --login-with-github \
  --output-location dist

# Or build and upload manually
cd frontend
npm run build
az storage blob upload-batch -d '$web' -s dist/ \
  --account-name mystorageaccount
```

### Step 7: Configure CORS and Security

```bash
# Function App CORS
az functionapp cors add \
  --name my-chatbot-func \
  --resource-group my-rg \
  --allowed-origins https://my-chatbot-web.azurestaticapps.net

# Key Vault access for Function App
az role assignment create \
  --role "Key Vault Secrets User" \
  --assignee <function-app-managed-identity> \
  --scope /subscriptions/<subscription>/resourcegroups/<rg>/providers/Microsoft.KeyVault/vaults/<kv-name>
```

## Environment Variables (Production)

All should be set in Key Vault and referenced in Function App:

```env
DJANGO_SECRET_KEY=<generated-secret>
DJANGO_DEBUG=False
ALLOWED_HOSTS=my-chatbot-web.azurestaticapps.net,api.example.com
DB_ENGINE=django.db.backends.postgresql
DB_HOST=my-postgres.postgres.database.azure.com
DB_NAME=chatbot_db
DB_USER=dbadmin@my-postgres
DB_PASSWORD=<password>
DB_PORT=5432

AZURE_OPENAI_ENDPOINT=https://my-openai.openai.azure.com/
AZURE_OPENAI_KEY=<key>
AZURE_SEARCH_ENDPOINT=https://my-search.search.windows.net/
AZURE_SEARCH_KEY=<key>
AZURE_COSMOS_ENDPOINT=https://my-cosmos.documents.azure.com:443/
AZURE_COSMOS_KEY=<key>
COSMOS_DATABASE=chatdb
COSMOS_CONTAINER=conversations

CORS_ALLOWED_ORIGINS=https://my-chatbot-web.azurestaticapps.net
```

## Monitoring & Debugging

### Application Insights

```bash
az monitor app-insights component create \
  --app my-chatbot-insights \
  --location westeurope \
  --resource-group my-rg

# Link to Function App
az functionapp config appsettings set \
  --name my-chatbot-func \
  --resource-group my-rg \
  --settings APPINSIGHTS_INSTRUMENTATIONKEY=<key>
```

### Logs

```bash
# Stream function logs
func azure functionapp logstream my-chatbot-func --build remote

# Check PostgreSQL logs
az postgres server-logs list \
  --resource-group my-rg \
  --server-name my-postgres

# Query Cosmos DB
az cosmosdb database list \
  --resource-group my-rg \
  --name my-cosmos
```

## Scaling Considerations

1. **Function App:** Upgrade from Consumption to Premium plan for predictable performance
2. **PostgreSQL:** Use read replicas, connection pooling (PgBouncer)
3. **Cosmos DB:** Increase RU/s for higher throughput
4. **Cognitive Search:** Scale partitions and replicas
5. **CDN:** Add Azure CDN in front of Static Web Apps for caching

## Cost Optimization

- Use Spot VMs or Reserved Instances for persistent services
- Auto-scale based on load
- Set TTL on Cosmos DB items for automatic cleanup
- Use search indexes with appropriate redundancy level (1-3 replicas)

## Troubleshooting

**502 Bad Gateway:** Check Function App logs and CORS settings
**Slow chat responses:** Monitor Azure OpenAI quota, check Cognitive Search index size
**Database connection errors:** Verify PostgreSQL firewall rules and connection strings
**Missing environment variables:** Check Key Vault permissions and Function App configuration
