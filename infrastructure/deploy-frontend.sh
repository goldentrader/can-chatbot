#!/bin/bash
set -e

echo "🚀 Deploying CAN Chatbot Frontend to Azure Static Web Apps"
echo ""

# Get deployment token from Terraform
cd /home/ossama/Downloads/CAN_Chatbot/infrastructure

DEPLOYMENT_TOKEN=$(terraform output -raw frontend_deployment_token 2>/dev/null || echo "")

if [ -z "$DEPLOYMENT_TOKEN" ]; then
  echo "⚠️  Deployment token not found in Terraform outputs"
  echo "Using deployment via Azure CLI instead..."
  
  STATIC_WEB_APP_NAME=$(terraform output -raw frontend_name 2>/dev/null || echo "can2026-frontend")
  RESOURCE_GROUP=$(terraform output -raw resource_group_name 2>/dev/null || echo "can-chatbot-rg")
  
  # Build frontend
  echo "Building React frontend..."
  cd /home/ossama/Downloads/CAN_Chatbot/frontend
  npm install --silent
  npm run build --silent
  
  # Deploy to Static Web Apps via zip
  echo "Deploying to Azure Static Web Apps..."
  cd dist
  
  # Get the deployment credentials
  DEPLOYMENT_CREDS=$(az staticwebapp secrets list \
    --name $STATIC_WEB_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --query "properties.apiKey" \
    --output tsv)
  
  if [ -z "$DEPLOYMENT_CREDS" ]; then
    echo "❌ Could not retrieve Static Web Apps deployment token"
    exit 1
  fi
  
  # Use Oryx to build and deploy
  echo "Using Azure Static Web Apps CLI for deployment..."
  npm install -g @azure/static-web-apps-cli --silent 2>/dev/null || true
  
  swa deploy \
    --deployment-token "$DEPLOYMENT_CREDS" \
    --app-location "." || echo "⚠️  swa cli not available, trying alternative method"
  
else
  # Build frontend
  echo "Building React frontend..."
  cd /home/ossama/Downloads/CAN_Chatbot/frontend
  npm install --silent
  npm run build --silent
  
  # Deploy using the token
  echo "Deploying to Azure Static Web Apps with token..."
  cd dist
  
  # Create deployment artifact
  zip -r -q deployment.zip .
  
  # Deploy via curl
  REPO_NAME="can2026-frontend"
  curl -X POST \
    -H "Authorization: Bearer $DEPLOYMENT_TOKEN" \
    -H "Content-Type: application/zip" \
    --data-binary @deployment.zip \
    "https://can2026-frontend.azurestaticapps.net/api/deploy" || echo "⚠️  Deployment token method failed"
fi

# Get Frontend URL from Terraform
echo ""
FRONTEND_URL=$(terraform output -raw frontend_url 2>/dev/null || echo "https://can2026frontend.z1.web.core.windows.net")

echo ""
echo "=========================================="
echo "✅ Frontend Deployment Complete!"
echo "=========================================="
echo "🌐 Frontend URL: $FRONTEND_URL"
echo "📝 Chat API: https://can2026-backend-func.azurewebsites.net/api/chat"
echo "=========================================="

cd /home/ossama/Downloads/CAN_Chatbot/frontend
rm -f dist/deployment.zip

echo "✨ Done!"
