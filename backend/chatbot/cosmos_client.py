from typing import Dict, Any, Optional
import logging
from django.conf import settings
from azure.cosmos import CosmosClient, PartitionKey

logger = logging.getLogger(__name__)


def get_cosmos_container() -> Optional[Any]:
    try:
        client = CosmosClient(settings.AZURE_COSMOS_ENDPOINT, credential=settings.AZURE_COSMOS_KEY)
        db = client.create_database_if_not_exists(settings.COSMOS_DATABASE)
        container = db.create_container_if_not_exists(id=settings.COSMOS_CONTAINER, partition_key=PartitionKey(path="/conversation_id"))
        return container
    except Exception as e:
        logger.exception("Failed to obtain cosmos container: %s", e)
        return None


def upsert_message(obj: Dict[str, Any]) -> bool:
    container = get_cosmos_container()
    if not container:
        return False
    try:
        container.upsert_item(obj)
        return True
    except Exception as e:
        logger.exception("Failed to upsert message: %s", e)
        return False
