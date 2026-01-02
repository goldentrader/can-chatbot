#!/bin/bash

# CAN 2025 Chatbot - Azure Deployment Script
# This script deploys the backend to Azure Functions and frontend to Static Web Apps

set -e

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║     CAN 2025 Chatbot - Azure Deployment Script                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
RESOURCE_GROUP="can-2025-rg"
LOCATION="West Europe"
PREFIX="can2025"
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${YELLOW}Step 1: Check Azure CLI Installation${NC}"
if ! command -v az &> /dev/null; then
    echo -e "${RED}❌ Azure CLI not found. Install it first:${NC}"
    echo "   curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash"
    exit 1
fi
echo -e "${GREEN}✅ Azure CLI found${NC}"
echo ""

echo -e "${YELLOW}Step 2: Check Azure Login Status${NC}"
if ! az account show &>/dev/null; then
    echo -e "${YELLOW}⚠️  Not logged in to Azure. Logging in...${NC}"
    az login
fi
SUBSCRIPTION_ID=$(az account show --query id -o tsv)
echo -e "${GREEN}✅ Logged in. Subscription: $SUBSCRIPTION_ID${NC}"
echo ""

echo -e "${YELLOW}Step 3: Set Environment Variables${NC}"
export RESOURCE_GROUP="can-2025-rg"
export LOCATION="West Europe"
export PREFIX="can2025"
echo "RESOURCE_GROUP: $RESOURCE_GROUP"
echo "LOCATION: $LOCATION"
echo "PREFIX: $PREFIX"
echo ""

echo -e "${YELLOW}Step 4: Create Resource Group${NC}"
if az group exists --name $RESOURCE_GROUP | grep -q true; then
    echo -e "${GREEN}✅ Resource group already exists${NC}"
else
    echo "Creating resource group..."
    az group create \
        --name $RESOURCE_GROUP \
        --location "$LOCATION"
    echo -e "${GREEN}✅ Resource group created${NC}"
fi
echo ""

echo -e "${YELLOW}Step 5: Create Storage Account${NC}"
STORAGE_ACCOUNT="${PREFIX}storage$(date +%s)"
echo "Storage account name: $STORAGE_ACCOUNT"
az storage account create \
    --name $STORAGE_ACCOUNT \
    --resource-group $RESOURCE_GROUP \
    --location "$LOCATION" \
    --sku Standard_LRS \
    --output none
echo -e "${GREEN}✅ Storage account created${NC}"
echo ""

echo -e "${YELLOW}Step 6: Create Function App${NC}"
FUNCTION_APP="${PREFIX}-backend-func"
echo "Function app name: $FUNCTION_APP"
az functionapp create \
    --resource-group $RESOURCE_GROUP \
    --consumption-plan-location "$LOCATION" \
    --runtime python \
    --runtime-version 3.10 \
    --functions-version 4 \
    --name $FUNCTION_APP \
    --storage-account $STORAGE_ACCOUNT \
    --output none
echo -e "${GREEN}✅ Function app created${NC}"
echo ""

echo -e "${YELLOW}Step 7: Deploy Backend Code${NC}"
cd "$PROJECT_ROOT/backend"
echo "Current directory: $(pwd)"

# Install Azure Functions Core Tools if needed
if ! command -v func &> /dev/null; then
    echo -e "${YELLOW}Installing Azure Functions Core Tools...${NC}"
    # For Linux, use apt
    if command -v apt-get &> /dev/null; then
        curl https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > microsoft.gpg
        sudo mv microsoft.gpg /etc/apt/trusted.gpg.d/microsoft.gpg
        sudo sh -c 'echo "deb [arch=amd64,arm64,armhf signed-by=/etc/apt/trusted.gpg.d/microsoft.gpg] https://packages.microsoft.com/repos/azure-cli/ $(lsb_release -cs) main" > /etc/apt/sources.list.d/azure-cli.list'
        sudo apt-get update
        sudo apt-get install -y azure-functions-core-tools-4
    fi
fi

echo "Publishing function app..."
func azure functionapp publish $FUNCTION_APP --build remote
echo -e "${GREEN}✅ Backend deployed to Azure Functions${NC}"
echo ""

echo -e "${YELLOW}Step 8: Get Backend URL${NC}"
BACKEND_URL=$(az functionapp show \
    --name $FUNCTION_APP \
    --resource-group $RESOURCE_GROUP \
    --query defaultHostName \
    -o tsv)
echo -e "${GREEN}Backend URL: https://$BACKEND_URL${NC}"
echo ""

echo -e "${YELLOW}Step 9: Create Static Web App${NC}"
STATIC_WEB_APP="${PREFIX}-frontend-swa"
echo "Static Web App name: $STATIC_WEB_APP"

# For Static Web Apps, we need to use GitHub integration or zip upload
# Using simpler approach: build frontend and deploy
cd "$PROJECT_ROOT/frontend"
echo "Building frontend..."
npm run build

# Create the static web app
az staticwebapp create \
    --name $STATIC_WEB_APP \
    --resource-group $RESOURCE_GROUP \
    --location "$LOCATION" \
    --source ./dist \
    --output none
echo -e "${GREEN}✅ Static Web App created${NC}"
echo ""

echo -e "${YELLOW}Step 10: Configure CORS on Backend${NC}"
# Get the Frontend URL
FRONTEND_URL=$(az staticwebapp show \
    --name $STATIC_WEB_APP \
    --resource-group $RESOURCE_GROUP \
    --query defaultHostname \
    -o tsv 2>/dev/null || echo "https://<frontend-url>")

echo -e "${YELLOW}Configuring CORS for: $FRONTEND_URL${NC}"
az functionapp config appsettings set \
    --name $FUNCTION_APP \
    --resource-group $RESOURCE_GROUP \
    --settings CORS_ALLOWED_ORIGINS="https://$FRONTEND_URL,http://localhost:3000" \
    --output none
echo -e "${GREEN}✅ CORS configured${NC}"
echo ""

echo "╔════════════════════════════════════════════════════════════════╗"
echo -e "${GREEN}            ✅ DEPLOYMENT COMPLETE!${NC}"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}PUBLIC URLs:${NC}"
echo "  Backend (Azure Functions): https://$BACKEND_URL"
echo "  Frontend (Static Web App):  https://$FRONTEND_URL"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "  1. Update your frontend .env with backend URL:"
echo "     VITE_API_BASE_URL=https://$BACKEND_URL/api"
echo ""
echo "  2. Rebuild and redeploy frontend:"
echo "     cd frontend && npm run build"
echo "     az staticwebapp upload --name $STATIC_WEB_APP --source ./dist"
echo ""
echo "  3. Test the deployment:"
echo "     Open: https://$FRONTEND_URL in your browser"
echo ""
echo -e "${YELLOW}Configuration Saved:${NC}"
echo "Resource Group: $RESOURCE_GROUP"
echo "Location: $LOCATION"
echo "Function App: $FUNCTION_APP"
echo "Static Web App: $STATIC_WEB_APP"
echo "Storage Account: $STORAGE_ACCOUNT"
echo ""
