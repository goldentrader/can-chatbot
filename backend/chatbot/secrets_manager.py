"""
Azure Key Vault Secrets Manager
Retrieves all application secrets from Azure Key Vault
Works for both local development (via az login) and production (Managed Identity)
"""
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

KEY_VAULT_URL = "https://can2026-kv.vault.azure.net"


class SecretsManager:
    """Singleton for managing secrets from Azure Key Vault"""
    
    _instance = None
    _initialized = False
    _credential = None
    _client = None
    _cache = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SecretsManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        try:
            # Try to initialize Azure credentials
            from azure.identity import DefaultAzureCredential
            from azure.keyvault.secrets import SecretClient
            
            self._credential = DefaultAzureCredential()
            self._client = SecretClient(vault_url=KEY_VAULT_URL, credential=self._credential)
            logger.info("SecretsManager initialized with Azure Key Vault")
            SecretsManager._initialized = True
        except Exception as e:
            logger.warning(f"Failed to initialize Key Vault (will use env vars): {e}")
            SecretsManager._initialized = True  # Mark as initialized even if KV fails
    
    def get_secret(self, secret_name: str) -> Optional[str]:
        """
        Retrieve a secret from Key Vault with caching, fall back to env vars
        
        Args:
            secret_name: Name of the secret in Key Vault
            
        Returns:
            Secret value or None if not found
        """
        # Check cache first
        if secret_name in self._cache:
            logger.debug(f"Retrieved {secret_name} from cache")
            return self._cache[secret_name]
        
        # Try Key Vault first
        if self._client:
            try:
                secret = self._client.get_secret(secret_name)
                self._cache[secret_name] = secret.value
                logger.info(f"Retrieved {secret_name} from Key Vault")
                return secret.value
            except Exception as e:
                logger.debug(f"Failed to retrieve {secret_name} from Key Vault: {e}")
        
        # Fall back to environment variables
        env_key = secret_name.replace("Key", "_KEY").replace("Api", "_API")
        env_value = os.getenv(env_key) or os.getenv(secret_name)
        if env_value:
            logger.info(f"Retrieved {secret_name} from environment variable")
            self._cache[secret_name] = env_value
            return env_value
        
        logger.error(f"Secret {secret_name} not found in Key Vault or environment")
        return None
    
    def get_all_secrets(self) -> dict:
        """
        Retrieve all application secrets
        
        Returns:
            Dictionary with all secrets
        """
        secrets = {
            "GEMINI_API_KEY": self.get_secret("GeminiApiKey"),
            "AZURE_SEARCH_KEY": self.get_secret("AzureSearchKey"),
            "AZURE_OPENAI_KEY": self.get_secret("AzureOpenAIKey"),
            "COSMOS_DB_KEY": self.get_secret("CosmosDBKey"),
        }
        
        # Filter out None values
        return {k: v for k, v in secrets.items() if v is not None}


# Singleton instance
secrets_manager = SecretsManager()

