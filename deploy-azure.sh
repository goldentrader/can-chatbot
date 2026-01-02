#!/bin/bash
# Azure Deployment Script for CAN 2025 RAG Chatbot
# This script automates the complete deployment process to Azure

set -e

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  CAN 2025 RAG Chatbot - Azure Terraform Deployment            ║"
echo "╚════════════════════════════════════════════════════════════════╝"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
RESOURCE_GROUP="can-chatbot-rg"
LOCATION="West Europe"
PREFIX="can2025"
INFRASTRUCTURE_DIR="infrastructure"

# Step 1: Check prerequisites
echo -e "\n${YELLOW}Step 1: Checking prerequisites...${NC}"
if ! command -v az &> /dev/null; then
    echo -e "${RED}❌ Azure CLI is not installed${NC}"
    echo "Visit: https://docs.microsoft.com/cli/azure/install-azure-cli"
    exit 1
fi
echo -e "${GREEN}✓ Azure CLI${NC}"

if ! command -v terraform &> /dev/null; then
    echo -e "${RED}❌ Terraform is not installed${NC}"
    echo "Visit: https://www.terraform.io/downloads.html"
    exit 1
fi
echo -e "${GREEN}✓ Terraform${NC}"

# Step 2: Azure Authentication
echo -e "\n${YELLOW}Step 2: Azure authentication...${NC}"
if ! az account show &> /dev/null; then
    echo "Logging in to Azure..."
    az login
fi
SUBSCRIPTION=$(az account show --query id -o tsv)
echo -e "${GREEN}✓ Authenticated (Subscription: ${SUBSCRIPTION:0:8}...)${NC}"

# Step 3: Initialize Terraform
echo -e "\n${YELLOW}Step 3: Initializing Terraform...${NC}"
cd "$INFRASTRUCTURE_DIR"
terraform init
cd ..
echo -e "${GREEN}✓ Terraform initialized${NC}"

# Step 4: Plan deployment
echo -e "\n${YELLOW}Step 4: Planning infrastructure deployment...${NC}"
cd "$INFRASTRUCTURE_DIR"
terraform plan \
  -var="resource_group_name=$RESOURCE_GROUP" \
  -var="location=$LOCATION" \
  -var="prefix=$PREFIX" \
  -out=tfplan
cd ..
echo -e "${GREEN}✓ Plan generated${NC}"

# Step 5: Apply deployment
echo -e "\n${YELLOW}Step 5: Applying infrastructure...${NC}"
echo -e "${YELLOW}This will create Azure resources. Continue? (yes/no)${NC}"
read -r CONFIRM
if [ "$CONFIRM" != "yes" ]; then
    echo "Deployment cancelled."
    exit 0
fi

cd "$INFRASTRUCTURE_DIR"
terraform apply tfplan
cd ..
echo -e "${GREEN}✓ Infrastructure deployed${NC}"

# Step 6: Get outputs
echo -e "\n${YELLOW}Step 6: Retrieving deployment outputs...${NC}"
cd "$INFRASTRUCTURE_DIR"
SEARCH_SERVICE=$(terraform output -raw search_service_name)
COSMOS_ACCOUNT=$(terraform output -raw cosmos_account_name)
COSMOS_ENDPOINT=$(terraform output -raw cosmos_endpoint)
APP_URL=$(terraform output -raw app_service_url)
RESOURCE_GRP=$(terraform output -raw resource_group)
cd ..

# Step 7: Display results
echo -e "\n${GREEN}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  ✓ DEPLOYMENT SUCCESSFUL                                       ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════════╝${NC}"

echo -e "\n${YELLOW}Azure Resources Created:${NC}"
echo "  Resource Group:    $RESOURCE_GRP"
echo "  Azure Search:      $SEARCH_SERVICE"
echo "  Cosmos DB:         $COSMOS_ACCOUNT"
echo "  App Service URL:   $APP_URL"

echo -e "\n${YELLOW}Next Steps:${NC}"
echo "  1. Configure environment variables in Azure App Service"
echo "  2. Deploy backend code to Azure Functions"
echo "  3. Deploy frontend to Azure Static Web Apps"
echo "  4. Update .env with Azure resource credentials"
echo "  5. Test the deployed application"

echo -e "\n${YELLOW}Deployment Variables:${NC}"
cat << EOF > deployment-outputs.txt
# CAN 2025 RAG Chatbot - Deployment Outputs
# Generated: $(date)

RESOURCE_GROUP=$RESOURCE_GRP
LOCATION=$LOCATION
PREFIX=$PREFIX
SEARCH_SERVICE=$SEARCH_SERVICE
COSMOS_ACCOUNT=$COSMOS_ACCOUNT
COSMOS_ENDPOINT=$COSMOS_ENDPOINT
APP_URL=$APP_URL
EOF

echo "  Saved to: deployment-outputs.txt"

echo -e "\n${YELLOW}Configuration Needed:${NC}"
echo "  1. Update .env file with Azure resource details:"
echo "     AZURE_SEARCH_ENDPOINT=https://$SEARCH_SERVICE.search.windows.net"
echo "     AZURE_COSMOS_ENDPOINT=$COSMOS_ENDPOINT"
echo ""
echo "  2. Retrieve API keys from Azure Portal:"
echo "     AZURE_SEARCH_KEY=<from Azure Search - Settings - Keys>"
echo "     AZURE_COSMOS_KEY=<from Cosmos DB - Keys>"
echo "     AZURE_OPENAI_KEY=<from Azure OpenAI - Keys>"
echo ""
echo "  3. Deploy to Azure Functions:"
echo "     func azure functionapp publish ${PREFIX}-func"
echo ""
echo "  4. Deploy static frontend:"
echo "     npm run build"
echo "     az staticwebapp up --name ${PREFIX}-frontend --source ./frontend/dist"
