# CAN 2025 RAG Chatbot - Azure Deployment Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Azure Infrastructure](#azure-infrastructure)
3. [Deployment Steps](#deployment-steps)
4. [Post-Deployment Configuration](#post-deployment-configuration)
5. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Tools
- **Azure CLI** (>= 2.50.0) - [Install](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli)
- **Terraform** (>= 1.5) - [Install](https://www.terraform.io/downloads.html)
- **Git** - [Install](https://git-scm.com/downloads)
- **Node.js** (>= 16) - For building frontend
- **Python 3.10+** - For Django backend

### Azure Account Requirements
- Active Azure subscription
- Appropriate permissions to create resources
- (Optional) Azure OpenAI service with GPT-4 model deployed

### Resource Estimates
- **Monthly Cost**: ~$100-200 (Standard tier)
- **Build Time**: 10-15 minutes
- **Deployment Time**: 5-10 minutes

## Azure Infrastructure

### Resources Created by Terraform

| Resource | Type | Purpose | Cost |
|----------|------|---------|------|
| Resource Group | Management | Container for all resources | Free |
| Azure Search | Standard | Document indexing & semantic search | ~$250/month |
| Cosmos DB | MongoDB API | Conversation persistence | ~$50-100/month |
| App Service Plan | B2 Linux | Backend API hosting | ~$60/month |
| Linux Web App | App Service | Django backend runtime | Included in plan |
| Storage Account | Standard LRS | Frontend static website | ~$1/month |
| Key Vault | Standard | Secrets management | ~$0.60/month |

### Architecture Diagram
```
┌─────────────────────────────────────────────────────────────────┐
│                      Azure Cloud                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────┐    ┌──────────────┐    ┌──────────────┐    │
│  │  Storage Acct  │    │  App Service │    │  Key Vault   │    │
│  │  (Frontend)    │────│  (Backend)   │────│ (Secrets)    │    │
│  └────────────────┘    └──────────────┘    └──────────────┘    │
│         │                      │                                │
│         │                      │                                │
│  ┌──────▼──────┐        ┌──────▼──────┐                        │
│  │Azure Search │        │  Cosmos DB  │                        │
│  │ (Semantic)  │        │  (Mongodb)  │                        │
│  └─────────────┘        └─────────────┘                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Deployment Steps

### Step 1: Prepare Deployment Environment

```bash
# Navigate to project root
cd /path/to/CAN_Chatbot

# Ensure Azure CLI is installed
az --version

# Ensure Terraform is installed
terraform version

# Login to Azure (if not already logged in)
az login

# Set subscription (if you have multiple subscriptions)
az account set --subscription "subscription-id-or-name"
```

### Step 2: Review Terraform Configuration

```bash
# Navigate to infrastructure directory
cd infrastructure

# View the configuration
cat main.tf
cat variables.tf

# Review the planned resources
terraform init
terraform plan \
  -var="resource_group_name=can-chatbot-rg" \
  -var="location=West Europe" \
  -var="prefix=can2025"
```

### Step 3: Deploy Infrastructure

**Option A: Using Automated Script**
```bash
# From project root
./deploy-azure.sh
```

**Option B: Manual Terraform Deployment**
```bash
cd infrastructure

# Create terraform.tfvars file
cat > terraform.tfvars << 'EOF'
resource_group_name = "can-chatbot-rg"
location             = "West Europe"
prefix               = "can2025"
EOF

# Initialize Terraform
terraform init

# Plan deployment
terraform plan -out=tfplan

# Apply deployment
terraform apply tfplan

# Capture outputs
terraform output -json > outputs.json
```

### Step 4: Retrieve Azure Resource Credentials

After Terraform completes, retrieve the credentials from Azure:

```bash
# Get Azure Search Key
SEARCH_KEY=$(az search admin-key show \
  --resource-group can-chatbot-rg \
  --service-name can2025-search \
  --query primaryKey -o tsv)

# Get Cosmos DB Key
COSMOS_KEY=$(az cosmosdb keys list \
  --resource-group can-chatbot-rg \
  --name can2025-cosmos \
  --query primaryMasterKey -o tsv)

# Get Cosmos DB Endpoint
COSMOS_ENDPOINT=$(az cosmosdb show \
  --resource-group can-chatbot-rg \
  --name can2025-cosmos \
  --query documentEndpoint -o tsv)

# Print for reference
echo "AZURE_SEARCH_KEY=$SEARCH_KEY"
echo "AZURE_COSMOS_KEY=$COSMOS_KEY"
echo "AZURE_COSMOS_ENDPOINT=$COSMOS_ENDPOINT"
```

### Step 5: Configure Environment Variables

Update your App Service settings with Azure resources:

```bash
# Get App Service name from Terraform outputs
APP_NAME=$(terraform output -raw backend_url | cut -d'/' -f3 | cut -d'.' -f1)

# Configure app settings
az webapp config appsettings set \
  --resource-group can-chatbot-rg \
  --name $APP_NAME \
  --settings \
    DJANGO_DEBUG=False \
    DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')" \
    AZURE_OPENAI_ENDPOINT="https://your-openai-instance.openai.azure.com/" \
    AZURE_OPENAI_KEY="your-openai-key" \
    AZURE_SEARCH_ENDPOINT="https://can2025-search.search.windows.net" \
    AZURE_SEARCH_KEY="$SEARCH_KEY" \
    AZURE_COSMOS_ENDPOINT="$COSMOS_ENDPOINT" \
    AZURE_COSMOS_KEY="$COSMOS_KEY" \
    COSMOS_DATABASE="chatdb" \
    COSMOS_CONTAINER="conversations" \
    CORS_ALLOWED_ORIGINS="https://your-frontend-url.azurewebsites.net"
```

### Step 6: Deploy Backend Code

```bash
# From project root
git init
git add .
git commit -m "Initial commit"

# Add Azure remote
az webapp deployment source config-zip \
  --resource-group can-chatbot-rg \
  --name $APP_NAME \
  --src <(zip -r - backend/ -x ".venv/*" "*.pyc" ".git/*")
```

### Step 7: Deploy Frontend

```bash
# Build frontend
cd frontend
npm install
npm run build

# Get storage account from Terraform
STORAGE_ACCOUNT=$(terraform output -raw frontend_url | cut -d'/' -f3 | cut -d'.' -f1)

# Upload to Azure Storage
az storage blob upload-batch \
  --account-name $STORAGE_ACCOUNT \
  --destination '$web' \
  --source ./dist \
  --overwrite
```

## Post-Deployment Configuration

### Update CORS Settings

```bash
# Get backend URL from Terraform
BACKEND_URL=$(terraform output -raw backend_url)

# Update CORS in App Service
az webapp cors add \
  --resource-group can-chatbot-rg \
  --name $APP_NAME \
  --allowed-origins "$BACKEND_URL" "https://$STORAGE_ACCOUNT.z6.web.core.windows.net"
```

### Verify Deployment

```bash
# Test health endpoint
BACKEND_URL=$(terraform output -raw backend_url)
curl "$BACKEND_URL/api/health/"

# Test frontend
FRONTEND_URL=$(terraform output -raw frontend_url)
curl "$FRONTEND_URL"

# Check API documentation
curl "$BACKEND_URL/api/docs/"
```

### Configure Custom Domain (Optional)

```bash
# Add custom domain to App Service
az webapp config hostname add \
  --resource-group can-chatbot-rg \
  --webapp-name $APP_NAME \
  --hostname your-domain.com
```

## Troubleshooting

### Issue: Terraform Azure Authentication Fails
**Solution**: Re-authenticate with Azure
```bash
az logout
az login
```

### Issue: App Service Startup Fails
**Solution**: Check application logs
```bash
az webapp log stream \
  --resource-group can-chatbot-rg \
  --name $APP_NAME
```

### Issue: Database Connection Timeout
**Solution**: Verify Cosmos DB firewall settings
```bash
az cosmosdb database show \
  --resource-group can-chatbot-rg \
  --name can2025-cosmos \
  --query virtualNetworkRules
```

### Issue: Static Website Not Loading
**Solution**: Verify Storage configuration
```bash
az storage account show-connection-string \
  --resource-group can-chatbot-rg \
  --name ${STORAGE_ACCOUNT}frontend
```

## Cleanup

To delete all Azure resources:

```bash
cd infrastructure

# Destroy all resources
terraform destroy \
  -var="resource_group_name=can-chatbot-rg" \
  -var="location=West Europe" \
  -var="prefix=can2025"

# Or delete resource group directly
az group delete \
  --resource-group can-chatbot-rg \
  --yes --no-wait
```

## Scaling Recommendations

### For Production
- **App Service**: B2 or B3 with auto-scale
- **Cosmos DB**: Provisioned throughput or auto-scale
- **Azure Search**: Use replicas for high availability
- **Storage**: Enable CDN for frontend
- **Monitoring**: Enable Application Insights
- **Backup**: Enable automatic backups

### Cost Optimization
- Use consumption-based pricing where possible
- Enable auto-scaling during peak hours
- Use Azure Reservations for 1-year commitments
- Monitor usage and optimize resource sizes

## Support & Documentation

- [Azure Documentation](https://docs.microsoft.com/azure/)
- [Terraform Azure Provider](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [CAN 2025 Chatbot Documentation](./INDEX.md)
- [API Reference](./API.md)

---

**Last Updated**: January 2, 2026
