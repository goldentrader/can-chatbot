#!/bin/bash
set -e

echo "🚀 CAN Chatbot Terraform Deployment"
echo ""

# Verify Azure login
echo "Verifying Azure login..."
az account show > /dev/null 2>&1 || az login

# Set subscription
echo "Setting Azure subscription..."
az account set --subscription "f88b0f24-2977-4729-b04d-d9f892277894"

# Terraform workflow
echo ""
echo "Initializing Terraform..."
terraform init

echo ""
echo "Validating Terraform configuration..."
terraform validate

echo ""
echo "Planning Terraform deployment..."
terraform plan -out=tfplan

echo ""
echo "Applying Terraform configuration..."
terraform apply tfplan

# Get Function App name from Terraform output
echo ""
echo "Retrieving Function App details..."
FUNCTION_APP=$(az functionapp list --resource-group can-chatbot-rg --query "[0].name" -o tsv)
echo "Function App: $FUNCTION_APP"

# Package backend for deployment
echo ""
echo "Packaging backend application..."
cd ../backend
zip -r ../infrastructure/function-app.zip . \
  -x "*.git*" \
  -x "*__pycache__*" \
  -x ".env" \
  -x "*.pyc" \
  -x "node_modules/*" \
  -x ".pytest_cache/*" \
  -x "*.egg-info/*" \
  -x ".venv/*" \
  > /dev/null 2>&1

echo "Deploying to Azure Functions..."
cd ../infrastructure
az functionapp deployment source config-zip \
  --resource-group can-chatbot-rg \
  --name $FUNCTION_APP \
  --src function-app.zip

# Get URL and display results
echo ""
echo "Retrieving deployment URL..."
FUNCTION_URL=$(az functionapp show --name $FUNCTION_APP --resource-group can-chatbot-rg --query defaultHostName -o tsv)

echo ""
echo "=========================================="
echo "✅ Deployment Complete!"
echo "=========================================="
echo "🌐 Function URL: https://$FUNCTION_URL"
echo "📝 Chat API: https://$FUNCTION_URL/api/chat"
echo "🔑 Key Vault: https://can2026-kv.vault.azure.net"
echo "💾 Database: can2026-cosmos.documents.azure.com"
echo "🔍 Search: can2026-search.search.windows.net"
echo "=========================================="

# Cleanup
echo ""
echo "Cleaning up temporary files..."
rm -f tfplan function-app.zip

echo "✨ Done!"
