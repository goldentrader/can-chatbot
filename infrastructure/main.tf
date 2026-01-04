terraform {
  required_version = ">= 1.5"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.70"
    }
  }
}

provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = false
    }
    key_vault {
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = true
    }
  }
}

# Data source for current Azure client config
data "azurerm_client_config" "current" {}

# ============================================
# RESOURCE GROUP
# ============================================
resource "azurerm_resource_group" "rg" {
  name     = var.resource_group_name
  location = var.location

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
    managed_by  = "terraform"
  }
}

# ============================================
# MONITORING & OBSERVABILITY
# ============================================

# Log Analytics Workspace
resource "azurerm_log_analytics_workspace" "main" {
  name                = "${var.prefix}-logs"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "PerGB2018"
  retention_in_days   = 30

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Application Insights
resource "azurerm_application_insights" "main" {
  name                = "${var.prefix}-appinsights"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  workspace_id        = azurerm_log_analytics_workspace.main.id
  application_type    = "web"

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# ============================================
# AZURE COGNITIVE SEARCH
# ============================================
resource "azurerm_search_service" "search" {
  name                = "${var.prefix}-search"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "basic"
  replica_count       = 1
  partition_count     = 1

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Diagnostic settings for Search
resource "azurerm_monitor_diagnostic_setting" "search" {
  name                       = "search-diagnostics"
  target_resource_id         = azurerm_search_service.search.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  enabled_log {
    category = "OperationLogs"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}

# ============================================
# COSMOS DB
# ============================================
resource "azurerm_cosmosdb_account" "cosmos" {
  name                              = "${var.prefix}-cosmos"
  location                          = azurerm_resource_group.rg.location
  resource_group_name               = azurerm_resource_group.rg.name
  offer_type                        = "Standard"
  kind                              = "MongoDB"
  public_network_access_enabled     = true
  is_virtual_network_filter_enabled = false
  local_authentication_disabled     = false

  consistency_policy {
    consistency_level       = "Session"
    max_interval_in_seconds = 5
    max_staleness_prefix    = 100
  }

  geo_location {
    location          = azurerm_resource_group.rg.location
    failover_priority = 0
    zone_redundant    = false
  }

  backup {
    type                = "Periodic"
    interval_in_minutes = 240
    retention_in_hours  = 8
  }

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Cosmos DB Database
resource "azurerm_cosmosdb_mongo_database" "db" {
  name                = "chatdb"
  resource_group_name = azurerm_resource_group.rg.name
  account_name        = azurerm_cosmosdb_account.cosmos.name
}

# Diagnostic settings for Cosmos DB
resource "azurerm_monitor_diagnostic_setting" "cosmos" {
  name                       = "cosmos-diagnostics"
  target_resource_id         = azurerm_cosmosdb_account.cosmos.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  enabled_log {
    category = "DataPlaneRequests"
  }

  enabled_log {
    category = "QueryRuntimeStatistics"
  }

  enabled_log {
    category = "MongoRequests"
  }

  metric {
    category = "Requests"
    enabled  = true
  }
}

# ============================================
# AZURE OPENAI
# ============================================
resource "azurerm_cognitive_account" "openai" {
  name                          = "${var.prefix}-openai"
  location                      = azurerm_resource_group.rg.location
  resource_group_name           = azurerm_resource_group.rg.name
  kind                          = "OpenAI"
  sku_name                      = "S0"
  public_network_access_enabled = true
  local_auth_enabled            = true

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Diagnostic settings for OpenAI
resource "azurerm_monitor_diagnostic_setting" "openai" {
  name                       = "openai-diagnostics"
  target_resource_id         = azurerm_cognitive_account.openai.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  enabled_log {
    category = "Audit"
  }

  enabled_log {
    category = "RequestResponse"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}

# ============================================
# KEY VAULT
# ============================================
resource "azurerm_key_vault" "kv" {
  name                       = "${var.prefix}-kv"
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  soft_delete_retention_days = 7
  purge_protection_enabled   = false
  enable_rbac_authorization  = false

  network_acls {
    default_action = "Allow"
    bypass         = "AzureServices"
  }

  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = data.azurerm_client_config.current.object_id

    secret_permissions = [
      "Get",
      "List",
      "Set",
      "Delete",
      "Purge",
      "Recover"
    ]
  }

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Diagnostic settings for Key Vault
resource "azurerm_monitor_diagnostic_setting" "keyvault" {
  name                       = "keyvault-diagnostics"
  target_resource_id         = azurerm_key_vault.kv.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  enabled_log {
    category = "AuditEvent"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}

# ============================================
# KEY VAULT SECRETS
# ============================================
resource "azurerm_key_vault_secret" "cosmos_connection" {
  name         = "cosmos-connection-string"
  value        = azurerm_cosmosdb_account.cosmos.primary_mongodb_connection_string
  key_vault_id = azurerm_key_vault.kv.id
}

resource "azurerm_key_vault_secret" "search_key" {
  name         = "search-admin-key"
  value        = azurerm_search_service.search.primary_key
  key_vault_id = azurerm_key_vault.kv.id
}

resource "azurerm_key_vault_secret" "openai_key" {
  name         = "openai-api-key"
  value        = azurerm_cognitive_account.openai.primary_access_key
  key_vault_id = azurerm_key_vault.kv.id
}

# ============================================
# SERVERLESS BACKEND (Azure Functions)
# ============================================

# Storage Account for Azure Functions
resource "azurerm_storage_account" "functions" {
  name                       = "${var.prefix}funcstore"
  resource_group_name        = azurerm_resource_group.rg.name
  location                   = azurerm_resource_group.rg.location
  account_tier               = "Standard"
  account_replication_type   = "LRS"
  min_tls_version            = "TLS1_2"
  https_traffic_only_enabled = true

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Function App Service Plan - SERVERLESS
resource "azurerm_service_plan" "functions" {
  name                = "${var.prefix}-func-plan"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  os_type             = "Linux"
  sku_name            = "Y1"

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Linux Function App
resource "azurerm_linux_function_app" "backend" {
  name                       = "${var.prefix}-backend-func"
  resource_group_name        = azurerm_resource_group.rg.name
  location                   = azurerm_resource_group.rg.location
  service_plan_id            = azurerm_service_plan.functions.id
  storage_account_name       = azurerm_storage_account.functions.name
  storage_account_access_key = azurerm_storage_account.functions.primary_access_key
  https_only                 = true

  identity {
    type = "SystemAssigned"
  }

  site_config {
    application_stack {
      python_version = "3.10"
    }

    cors {
      allowed_origins = [
        azurerm_storage_account.frontend.primary_web_endpoint,
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000"
      ]
      support_credentials = true
    }

    use_32_bit_worker                      = false
    application_insights_key               = azurerm_application_insights.main.instrumentation_key
    application_insights_connection_string = azurerm_application_insights.main.connection_string
    pre_warmed_instance_count              = 1
  }

  app_settings = {
    "AzureWebJobsStorage"                   = azurerm_storage_account.functions.primary_connection_string
    "FUNCTIONS_WORKER_RUNTIME"              = "python"
    "FUNCTIONS_EXTENSION_VERSION"           = "~4"
    "PYTHON_ENABLE_WORKER_EXTENSIONS"       = "1"
    "APPLICATIONINSIGHTS_CONNECTION_STRING" = azurerm_application_insights.main.connection_string

    # Use Key Vault references for ALL sensitive data
    "COSMOS_CONNECTION_STRING" = "@Microsoft.KeyVault(SecretUri=${azurerm_key_vault.kv.vault_uri}secrets/cosmos-connection-string/)"
    "COSMOS_DATABASE_NAME"     = azurerm_cosmosdb_mongo_database.db.name

    "AZURE_SEARCH_ENDPOINT" = "https://${azurerm_search_service.search.name}.search.windows.net"
    "AZURE_SEARCH_KEY"      = "@Microsoft.KeyVault(SecretUri=${azurerm_key_vault.kv.vault_uri}secrets/search-admin-key/)"

    "AZURE_OPENAI_ENDPOINT" = azurerm_cognitive_account.openai.endpoint
    "AZURE_OPENAI_KEY"      = "@Microsoft.KeyVault(SecretUri=${azurerm_key_vault.kv.vault_uri}secrets/openai-api-key/)"

    # Gemini API Key from Key Vault (your Python code expects GEMINI_API_KEY)
    "GEMINI_API_KEY" = "@Microsoft.KeyVault(SecretUri=${azurerm_key_vault.kv.vault_uri}secrets/GeminiApiKey/)"

    "KEY_VAULT_URI" = azurerm_key_vault.kv.vault_uri

    # CORS Configuration for Frontend
    "CORS_ALLOWED_ORIGINS" = "${azurerm_storage_account.frontend.primary_web_endpoint},http://localhost:3000,http://localhost:5173,http://localhost:8000"

    "WEBSITE_ENABLE_SYNC_UPDATE_SITE" = "true"
    "WEBSITE_RUN_FROM_PACKAGE"        = "1"
    "ENVIRONMENT"                     = "production"
  }

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Key Vault Access Policy for Function App
resource "azurerm_key_vault_access_policy" "function_app" {
  key_vault_id = azurerm_key_vault.kv.id
  tenant_id    = data.azurerm_client_config.current.tenant_id
  object_id    = azurerm_linux_function_app.backend.identity[0].principal_id

  secret_permissions = ["Get", "List"]

  depends_on = [azurerm_linux_function_app.backend]
}

# Diagnostic settings for Function App
resource "azurerm_monitor_diagnostic_setting" "function_app" {
  name                       = "function-diagnostics"
  target_resource_id         = azurerm_linux_function_app.backend.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  enabled_log {
    category = "FunctionAppLogs"
  }

  metric {
    category = "AllMetrics"
    enabled  = true
  }
}

# ============================================
# FRONTEND (Static Website)
# ============================================

# Storage Account for frontend
resource "azurerm_storage_account" "frontend" {
  name                       = "${var.prefix}frontend"
  resource_group_name        = azurerm_resource_group.rg.name
  location                   = azurerm_resource_group.rg.location
  account_tier               = "Standard"
  account_replication_type   = "LRS"
  min_tls_version            = "TLS1_2"
  https_traffic_only_enabled = true

  tags = {
    environment = "production"
    project     = "can-2025-chatbot"
  }
}

# Static Website hosting
resource "azurerm_storage_account_static_website" "frontend" {
  storage_account_id = azurerm_storage_account.frontend.id
  index_document     = "index.html"
  error_404_document = "index.html"
}

# ============================================
# ALERTS & MONITORING
# ============================================

# Alert for high Cosmos DB RU consumption
resource "azurerm_monitor_metric_alert" "cosmos_high_ru" {
  name                = "${var.prefix}-cosmos-high-ru"
  resource_group_name = azurerm_resource_group.rg.name
  scopes              = [azurerm_cosmosdb_account.cosmos.id]
  description         = "Alert when Cosmos DB RU consumption is high"
  severity            = 2
  frequency           = "PT5M"
  window_size         = "PT15M"

  criteria {
    metric_namespace = "Microsoft.DocumentDB/databaseAccounts"
    metric_name      = "TotalRequestUnits"
    aggregation      = "Total"
    operator         = "GreaterThan"
    threshold        = 10000
  }
}

# Alert for Function App errors
resource "azurerm_monitor_metric_alert" "function_errors" {
  name                = "${var.prefix}-function-errors"
  resource_group_name = azurerm_resource_group.rg.name
  scopes              = [azurerm_linux_function_app.backend.id]
  description         = "Alert when Function App has high error rate"
  severity            = 1
  frequency           = "PT5M"
  window_size         = "PT15M"

  criteria {
    metric_namespace = "Microsoft.Web/sites"
    metric_name      = "Http5xx"
    aggregation      = "Total"
    operator         = "GreaterThan"
    threshold        = 10
  }
}

# ============================================
# OUTPUTS
# ============================================
output "resource_group_name" {
  value       = azurerm_resource_group.rg.name
  description = "Resource Group name"
}

output "function_app_url" {
  value       = "https://${azurerm_linux_function_app.backend.default_hostname}"
  description = "Serverless Backend Function App URL"
}

output "frontend_url" {
  value       = azurerm_storage_account.frontend.primary_web_endpoint
  description = "Frontend static website URL (use this directly)"
}

output "cosmos_endpoint" {
  value       = azurerm_cosmosdb_account.cosmos.endpoint
  description = "Cosmos DB endpoint"
}

output "openai_endpoint" {
  value       = azurerm_cognitive_account.openai.endpoint
  description = "Azure OpenAI endpoint"
}

output "search_service_name" {
  value       = azurerm_search_service.search.name
  description = "Azure Search service name"
}

output "key_vault_name" {
  value       = azurerm_key_vault.kv.name
  description = "Key Vault name"
}

output "app_insights_instrumentation_key" {
  value       = azurerm_application_insights.main.instrumentation_key
  description = "Application Insights instrumentation key"
  sensitive   = true
}

output "app_insights_connection_string" {
  value       = azurerm_application_insights.main.connection_string
  description = "Application Insights connection string"
  sensitive   = true
}

output "log_analytics_workspace_id" {
  value       = azurerm_log_analytics_workspace.main.id
  description = "Log Analytics Workspace ID"
}

output "function_identity_principal_id" {
  value       = azurerm_linux_function_app.backend.identity[0].principal_id
  description = "Function App Managed Identity Principal ID"
}
