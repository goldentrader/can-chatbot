# Azure Deployment Configuration - Separated Backend & Frontend

This guide covers deploying the CAN 2025 Chatbot to Azure with:
- **Backend**: Azure Functions (Serverless)
- **Frontend**: Azure Static Web Apps
- **Storage**: Azure Blob Storage (for static assets)
- **Database**: Cosmos DB & Azure Search

## Prerequisites

```bash
# Install Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Install Azure Functions Core Tools
brew tap azure/azure-cli
brew install azure-functions-core-tools@4

# Install Terraform
brew install terraform

# Login to Azure
az login
```

## Step 1: Set Environment Variables

```bash
export RESOURCE_GROUP="can-chatbot-rg"
export LOCATION="West Europe"
export PREFIX="can2025"
export SUBSCRIPTION_ID=$(az account show --query id -o tsv)
```

## Step 2: Create Resource Group

```bash
az group create \
  --name $RESOURCE_GROUP \
  --location "$LOCATION"
```

## Step 3: Deploy Backend to Azure Functions

### Create Storage Account (required for Functions)

```bash
STORAGE_ACCOUNT="${PREFIX}storage$(date +%s)"

az storage account create \
  --name $STORAGE_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --location "$LOCATION" \
  --sku Standard_LRS
```

### Create Function App

```bash
FUNCTION_APP="${PREFIX}-backend-func"

az functionapp create \
  --resource-group $RESOURCE_GROUP \
  --consumption-plan-location "$LOCATION" \
  --runtime python \
  --runtime-version 3.10 \
  --functions-version 4 \
  --name $FUNCTION_APP \
  --storage-account $STORAGE_ACCOUNT
```

### Deploy Function Code

```bash
cd backend

# Create Azure Functions project structure
func init --python
func new --name ChatAPI --template "HTTP trigger"

# Update function_app.py with your Django ASGI app

# Deploy
func azure functionapp publish $FUNCTION_APP
```

### Configure Function App Settings

```bash
az functionapp config appsettings set \
  --name $FUNCTION_APP \
  --resource-group $RESOURCE_GROUP \
  --settings \
    AZURE_OPENAI_ENDPOINT=$AZURE_OPENAI_ENDPOINT \
    AZURE_OPENAI_KEY=$AZURE_OPENAI_KEY \
    AZURE_SEARCH_ENDPOINT=$AZURE_SEARCH_ENDPOINT \
    AZURE_SEARCH_KEY=$AZURE_SEARCH_KEY \
    AZURE_COSMOS_ENDPOINT=$AZURE_COSMOS_ENDPOINT \
    AZURE_COSMOS_KEY=$AZURE_COSMOS_KEY \
    CORS_ALLOWED_ORIGINS=$FRONTEND_URL
```

## Step 4: Deploy Frontend to Azure Static Web Apps

### Build React App

```bash
cd frontend

npm run build
# Creates dist/ folder with optimized build
```

### Create Static Web App

```bash
STATIC_APP="${PREFIX}-frontend-swa"

az staticwebapp create \
  --name $STATIC_APP \
  --resource-group $RESOURCE_GROUP \
  --location "$LOCATION" \
  --source . \
  --branch main \
  --app-location "frontend/dist" \
  --output-location "" \
  --api-location "api" \
  --token $GITHUB_TOKEN
```

### Configure API Proxy (staticwebapp.config.json)

Create `frontend/staticwebapp.config.json`:

```json
{
  "navigationFallback": {
    "rewrite": "/index.html"
  },
  "routes": [
    {
      "route": "/api/*",
      "rewrite": "https://can2025-backend-func.azurewebsites.net/api/*",
      "allowedRoles": ["authenticated"]
    },
    {
      "route": "/*",
      "serve": "/index.html",
      "statusCode": 200
    }
  ]
}
```

### Get Static Web App URL

```bash
FRONTEND_URL=$(az staticwebapp show \
  --name $STATIC_APP \
  --resource-group $RESOURCE_GROUP \
  --query defaultHostname -o tsv)

echo "Frontend URL: https://$FRONTEND_URL"
```

## Step 5: Deploy with Terraform (Alternative)

```bash
cd infrastructure

# Plan deployment
terraform plan -var "resource_group_name=$RESOURCE_GROUP" \
              -var "location=$LOCATION" \
              -var "prefix=$PREFIX" \
              -out=tfplan

# Apply configuration
terraform apply tfplan

# Get outputs
terraform output
```

## Step 6: Configure Custom Domain (Optional)

```bash
# For Function App
az functionapp config hostname add \
  --resource-group $RESOURCE_GROUP \
  --webapp-name $FUNCTION_APP \
  --hostname api.yourdomain.com

# For Static Web App
az staticwebapp custom-domain register \
  --name $STATIC_APP \
  --resource-group $RESOURCE_GROUP \
  --domain-name yourdomain.com
```

## Step 7: Enable CORS on Function App

```bash
az functionapp cors add \
  --resource-group $RESOURCE_GROUP \
  --name $FUNCTION_APP \
  --allowed-origins "https://$FRONTEND_URL" "*"
```

## Step 8: Set Up CI/CD

### GitHub Actions Workflow

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Azure

on:
  push:
    branches: [main]

jobs:
  deploy-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: Azure/login@v1
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}
      - name: Deploy Functions
        run: |
          cd backend
          func azure functionapp publish ${{ secrets.FUNCTION_APP_NAME }}

  deploy-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: Azure/login@v1
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}
      - name: Build
        run: |
          cd frontend
          npm install
          npm run build
      - name: Deploy Static Web App
        uses: Azure/static-web-apps-deploy@v1
        with:
          azure_static_web_apps_api_token: ${{ secrets.AZURE_STATIC_WEB_APPS_API_TOKEN }}
          repo_token: ${{ secrets.GITHUB_TOKEN }}
          action: "upload"
          app_location: "frontend/dist"
          api_location: "api"
```

## Step 9: Monitoring & Logging

```bash
# View Function App Logs
az functionapp log tail \
  --name $FUNCTION_APP \
  --resource-group $RESOURCE_GROUP

# Set up Application Insights
az monitor app-insights component create \
  --app $FUNCTION_APP \
  --location "$LOCATION" \
  --resource-group $RESOURCE_GROUP \
  --application-type web
```

## Troubleshooting

### CORS Issues

If you get CORS errors, update Function App CORS:

```bash
az functionapp cors add \
  --resource-group $RESOURCE_GROUP \
  --name $FUNCTION_APP \
  --allowed-origins "*"
```

### Authentication Issues

Ensure JWT tokens are properly configured and refresh endpoints work.

### Cold Start Issues

Use Premium Plan for faster response times:

```bash
az appservice plan create \
  --name "${PREFIX}-premium-plan" \
  --resource-group $RESOURCE_GROUP \
  --sku P1V2
```

## Cost Estimation

- **Azure Functions**: ~$0.20/million executions (pay per use)
- **Static Web Apps**: Free tier (up to 100GB/month)
- **Cosmos DB**: ~$25/month (400 RU/s)
- **Azure Search**: ~$75/month (Standard tier)
- **Total**: ~$100-150/month for production

## Cleanup

```bash
az group delete \
  --name $RESOURCE_GROUP \
  --yes --no-wait
```
