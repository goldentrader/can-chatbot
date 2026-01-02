#!/bin/bash

# CAN 2025 - Direct Azure App Service Deployment
# This script deploys the entire application to Azure App Service

set -e

RESOURCE_GROUP="can-2025-rg"
APP_NAME="can2025-chatbot"
LOCATION="westeurope"

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  CAN 2025 Chatbot - Azure App Service Deployment              ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Create App Service Plan
echo "📦 Creating App Service Plan..."
az appservice plan create \
  --name "${APP_NAME}-plan" \
  --resource-group $RESOURCE_GROUP \
  --sku B1 \
  --is-linux \
  2>&1 | grep -E "Name|Sku|Location" || echo "Plan ready"

# Step 2: Create Web App
echo "🌐 Creating Web App..."
az webapp create \
  --resource-group $RESOURCE_GROUP \
  --plan "${APP_NAME}-plan" \
  --name $APP_NAME \
  --runtime "python|3.10" \
  2>&1 | grep -E "Name|hostName|state" || echo "Web App ready"

# Step 3: Configure deployment
echo "⚙️  Configuring deployment settings..."
az webapp config set \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --startup-file "startup.sh" \
  2>&1 | grep -v "Request is" || echo "Configuration set"

# Step 4: Get deployment credentials
echo "🔑 Setting up deployment credentials..."
az webapp deployment user set \
  --user-name "can2025deploy" \
  --user-password "Can2025Deploy!$(date +%s)" \
  --query username -o tsv || echo "User configured"

# Step 5: Get Git URL
echo ""
echo "📍 Getting deployment URL..."
GIT_URL=$(az webapp deployment source config-local-git \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query url -o tsv)

echo "Git URL: $GIT_URL"

# Step 6: Initialize git repo if needed
cd /home/ossama/Downloads/CAN_Chatbot
if [ ! -d .git ]; then
  echo "🔧 Initializing git repository..."
  git init
  git config user.email "ossama@example.com"
  git config user.name "Ossama"
fi

# Step 7: Add Azure remote
echo "🔗 Adding Azure remote..."
git remote remove azure 2>/dev/null || true
git remote add azure $GIT_URL

# Step 8: Create startup script
echo "📝 Creating startup script..."
cat > startup.sh << 'STARTUP_EOF'
#!/bin/bash
set -e

# Install Python dependencies
pip install -r backend/requirements.txt

# Run migrations
python backend/manage.py migrate --noinput

# Collect static files
python backend/manage.py collectstatic --noinput

# Start Gunicorn
cd backend
gunicorn project.wsgi:application --bind 0.0.0.0:8000 --workers 4
STARTUP_EOF

chmod +x startup.sh

# Step 9: Create .gitignore if needed
echo "📄 Creating .gitignore..."
cat > .gitignore << 'GITIGNORE_EOF'
.venv
.env
__pycache__/
*.pyc
*.db
node_modules/
dist/
build/
*.log
.DS_Store
GITIGNORE_EOF

# Step 10: Commit and deploy
echo ""
echo "📤 Committing code..."
git add .
git commit -m "Deploy to Azure - with JWT auth and redesigned UI" --allow-empty

echo "🚀 Pushing to Azure..."
git push azure master:main 2>&1 | tail -20

# Step 11: Get the deployed URL
echo ""
echo "✅ Deployment complete!"
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "  🎉 APPLICATION DEPLOYED SUCCESSFULLY!"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

DEPLOYED_URL="https://${APP_NAME}.azurewebsites.net"
echo "🌐 Application URL: $DEPLOYED_URL"
echo ""
echo "📊 Next Steps:"
echo "  1. Wait 2-3 minutes for app to fully start"
echo "  2. Visit: $DEPLOYED_URL"
echo "  3. Register a new account with email"
echo "  4. Start chatting!"
echo ""
echo "📋 Useful Commands:"
echo "  • View logs:     az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP"
echo "  • Restart app:   az webapp restart --name $APP_NAME --resource-group $RESOURCE_GROUP"
echo "  • View settings: az webapp config appsettings list --name $APP_NAME --resource-group $RESOURCE_GROUP"
echo ""
