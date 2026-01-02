# Azure Function App deployment configuration

Ensure the following environment variables are set in Azure Key Vault and referenced in the Function App:

- DJANGO_SECRET_KEY
- DJANGO_DEBUG
- ALLOWED_HOSTS
- DB_ENGINE (set to psycopg2 for Azure Database for PostgreSQL)
- DB_NAME
- DB_USER
- DB_PASSWORD
- DB_HOST
- DB_PORT
- AZURE_OPENAI_ENDPOINT
- AZURE_OPENAI_KEY
- AZURE_SEARCH_ENDPOINT
- AZURE_SEARCH_KEY
- AZURE_COSMOS_ENDPOINT
- AZURE_COSMOS_KEY
- COSMOS_DATABASE
- COSMOS_CONTAINER

Deployment Steps:

1. Create Azure Function App (Python 3.11 runtime, Consumption plan or Premium plan)
2. Configure Application Settings > Configuration with Key Vault references
3. Deploy code using Azure CLI: `func azure functionapp publish <FunctionAppName>`
4. Ensure CORS is configured on the Function App to allow requests from your Static Web App frontend

For more: https://learn.microsoft.com/en-us/azure/azure-functions/
