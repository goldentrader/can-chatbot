# 🚀 Azure Deployment - Simplified Guide

Your authentication system and redesigned UI are ready for deployment! Here's what we'll do:

## Current Status

✅ JWT authentication implemented with 6 endpoints
✅ Professional UI redesigned with Moroccan theme
✅ Backend configured for Azure deployment
✅ Frontend built and ready
✅ Resource group created: `can-2025-rg`
✅ Azure CLI configured and authenticated

## Deployment Architecture

```
┌─────────────────────────────────────────┐
│           Azure Cloud                   │
├─────────────────────────────────────────┤
│                                         │
│  Frontend: Static Web Apps (CDN)        │
│  Backend: Azure Functions (Serverless)  │
│  Database: Cosmos DB + Azure Search     │
│                                         │
└─────────────────────────────────────────┘
```

## Option 1: Using Azure App Service (Recommended - Simpler)

This approach deploys both backend and frontend to Azure App Service which is easier to set up.

### Step 1: Build Backend for Deployment

```bash
cd /home/ossama/Downloads/CAN_Chatbot/backend

# Collect static files
python manage.py collectstatic --noinput

# Create requirements for production
pip freeze > requirements-prod.txt
```

### Step 2: Create App Service Plan & Web App

```bash
# Set variables
RESOURCE_GROUP="can-2025-rg"
APP_NAME="can2025-chatbot"
LOCATION="westeurope"

# Create App Service Plan
az appservice plan create \
  --name "${APP_NAME}-plan" \
  --resource-group $RESOURCE_GROUP \
  --sku B1 \
  --is-linux

# Create Web App
az webapp create \
  --resource-group $RESOURCE_GROUP \
  --plan "${APP_NAME}-plan" \
  --name $APP_NAME \
  --runtime "python|3.10"
```

### Step 3: Configure Web App Settings

```bash
az webapp config appsettings set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --settings \
    WEBSITES_ENABLE_APP_SERVICE_STORAGE=false \
    AZURE_OPENAI_ENDPOINT="your-openai-endpoint" \
    AZURE_OPENAI_KEY="your-openai-key" \
    AZURE_SEARCH_ENDPOINT="your-search-endpoint" \
    AZURE_SEARCH_KEY="your-search-key" \
    AZURE_COSMOS_ENDPOINT="your-cosmos-endpoint" \
    AZURE_COSMOS_KEY="your-cosmos-key" \
    SECRET_KEY="your-django-secret-key" \
    DEBUG="False" \
    ALLOWED_HOSTS="can2025-chatbot.azurewebsites.net"
```

### Step 4: Deploy Using Git

```bash
# Initialize git repo (if not already done)
cd /home/ossama/Downloads/CAN_Chatbot
git init
git add .
git commit -m "Initial commit with JWT auth"

# Get deployment credentials
az webapp deployment user set --user-name ossama --user-password "your-password"

# Create deployment
az webapp up --name $APP_NAME --resource-group $RESOURCE_GROUP
```

### Step 5: Deploy Frontend as Static Files

```bash
cd /home/ossama/Downloads/CAN_Chatbot/frontend

# Build production frontend
npm run build

# Update backend's static files
cp -r dist/* ../backend/staticfiles/
```

---

## Option 2: Using Azure Container Registry (More Advanced)

If you want to use containers:

```bash
# Create container registry
az acr create \
  --resource-group can-2025-rg \
  --name can2025acr \
  --sku Basic

# Build and push image
docker build -t can2025-chatbot:latest -f Dockerfile .
docker tag can2025-chatbot:latest can2025acr.azurecr.io/can2025-chatbot:latest
az acr build --registry can2025acr --image can2025-chatbot:latest .

# Deploy from registry
az container create \
  --resource-group can-2025-rg \
  --name can2025-instance \
  --image can2025acr.azurecr.io/can2025-chatbot:latest \
  --port 8000 \
  --environment-variables \
    AZURE_OPENAI_KEY=your-key \
    AZURE_OPENAI_ENDPOINT=your-endpoint
```

---

## Option 3: Full Separated Deployment (Functions + Static Web Apps)

This requires additional setup but provides best scaling:

### Prerequisites Installation

```bash
# Install Azure Functions Core Tools
# For Ubuntu:
wget -q https://packages.microsoft.com/config/ubuntu/$(lsb_release -rs)/packages-microsoft-prod.deb
sudo dpkg -i packages-microsoft-prod.deb
sudo apt-get update
sudo apt-get install -y azure-functions-core-tools-4

# Verify installation
func --version
```

### Deployment Steps

```bash
# Create Function App
az functionapp create \
  --resource-group can-2025-rg \
  --consumption-plan-location westeurope \
  --runtime python \
  --runtime-version 3.10 \
  --functions-version 4 \
  --name can2025-api \
  --storage-account can2025storage1767379754

# Deploy backend
cd backend
func azure functionapp publish can2025-api --build remote

# Create Static Web App
az staticwebapp create \
  --name can2025-frontend \
  --resource-group can-2025-rg \
  --location westeurope

# Build and deploy frontend
cd ../frontend
npm run build
az staticwebapp upload \
  --name can2025-frontend \
  --source ./dist
```

---

## Getting Your Credentials

Before deploying, you need to set these environment variables. Get them from:

**Azure OpenAI:**
```bash
# In Azure Portal:
# 1. Go to "Azure OpenAI" resource
# 2. Click "Keys and Endpoint"
# 3. Copy "Key 1" and "Endpoint"
```

**Azure Search:**
```bash
# In Azure Portal:
# 1. Go to "Azure Search" resource
# 2. Click "Settings" → "Keys"
# 3. Copy "Primary admin key" and endpoint URL
```

**Azure Cosmos:**
```bash
# In Azure Portal:
# 1. Go to "Cosmos DB" resource
# 2. Click "Keys"
# 3. Copy "Primary Connection String" or endpoint/key
```

---

## Quick Deployment Checklist

- [ ] Azure CLI installed and authenticated
- [ ] Environment variables collected
- [ ] Backend migrations run locally
- [ ] Frontend built (`npm run build`)
- [ ] .env file configured with Azure credentials
- [ ] Resource group created
- [ ] Choose deployment option (App Service recommended)
- [ ] Deploy backend
- [ ] Configure CORS with frontend URL
- [ ] Deploy frontend
- [ ] Test at public URL

---

## Post-Deployment

After deployment:

1. **Update Frontend .env**
   ```
   VITE_API_BASE_URL=https://your-app-name.azurewebsites.net/api
   ```

2. **Rebuild and redeploy frontend**
   ```bash
   npm run build
   ```

3. **Test endpoints**
   ```bash
   curl -X POST https://your-app-name.azurewebsites.net/api/auth/register/ \
     -H "Content-Type: application/json" \
     -d '{
       "username": "test@example.com",
       "email": "test@example.com",
       "password": "password123"
     }'
   ```

4. **Monitor in Azure Portal**
   - Check App Service logs
   - Monitor performance metrics
   - Set up alerts for errors

---

## Troubleshooting

**502 Bad Gateway:**
- Check if all environment variables are set
- Verify database connections
- Check application logs in Azure Portal

**CORS Errors:**
- Update `ALLOWED_HOSTS` in Django settings
- Configure CORS_ALLOWED_ORIGINS

**Static files not loading:**
- Run `python manage.py collectstatic`
- Check Azure Storage configuration

---

## Need Help?

Check these resources:
- Azure App Service: https://docs.microsoft.com/azure/app-service/
- Azure Functions: https://docs.microsoft.com/azure/azure-functions/
- Django on Azure: https://docs.microsoft.com/azure/developer/python/tutorial-python-django-web-app
- Static Web Apps: https://docs.microsoft.com/azure/static-web-apps/

---

**Recommended:** Start with **Option 1 (App Service)** for simplicity. It's the easiest to set up and manage.

