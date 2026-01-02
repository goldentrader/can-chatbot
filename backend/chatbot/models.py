from django.db import models
from django.utils import timezone
from typing import Any
import logging
import os
from django.conf import settings
from azure.cosmos import CosmosClient, PartitionKey, exceptions

logger = logging.getLogger(__name__)


class Team(models.Model):
    name = models.CharField(max_length=128)
    country_code = models.CharField(max_length=8, blank=True, null=True)

    def __str__(self) -> str:
        return self.name


class Match(models.Model):
    date = models.DateTimeField()
    home_team = models.ForeignKey(Team, related_name="home_matches", on_delete=models.CASCADE)
    away_team = models.ForeignKey(Team, related_name="away_matches", on_delete=models.CASCADE)
    home_score = models.IntegerField(null=True, blank=True)
    away_score = models.IntegerField(null=True, blank=True)
    group = models.CharField(max_length=8, blank=True)

    def __str__(self) -> str:
        return f"{self.home_team} vs {self.away_team} on {self.date}"


class RAGDocument(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    source = models.URLField(blank=True, null=True)
    embedding_id = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self) -> str:
        return self.title


class SentimentRecord(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    sentiment = models.FloatField()  # -1..1
    source = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)


# Conversation persistence backed by Cosmos DB. Django model used for admin and compatibility,
# but persistence is implemented to Cosmos on save().
class Conversation(models.Model):
    conversation_id = models.CharField(max_length=128, primary_key=True)
    created_at = models.DateTimeField(default=timezone.now)
    language = models.CharField(max_length=8, default="en")

    class Meta:
        verbose_name = "Conversation"

    def save(self, *args: Any, **kwargs: Any) -> None:
        # Save minimal local record (allow non-managed DB) then push to Cosmos
        super().save(*args, **kwargs)
        try:
            cosmos_endpoint = settings.AZURE_COSMOS_ENDPOINT
            cosmos_key = settings.AZURE_COSMOS_KEY
            client = CosmosClient(cosmos_endpoint, credential=cosmos_key)
            db = client.create_database_if_not_exists(settings.COSMOS_DATABASE)
            container = db.create_container_if_not_exists(id=settings.COSMOS_CONTAINER, partition_key=PartitionKey(path="/conversation_id"))
            container.upsert_item({
                "id": self.conversation_id,
                "conversation_id": self.conversation_id,
                "created_at": self.created_at.isoformat(),
                "language": self.language,
            })
        except Exception as e:
            logger.exception("Failed to persist conversation to Cosmos: %s", e)


class Message(models.Model):
    id = models.CharField(max_length=128, primary_key=True)
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=16, choices=(("user", "user"), ("assistant", "assistant")))
    content = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    def save(self, *args: Any, **kwargs: Any) -> None:
        super().save(*args, **kwargs)
        try:
            cosmos_endpoint = settings.AZURE_COSMOS_ENDPOINT
            cosmos_key = settings.AZURE_COSMOS_KEY
            client = CosmosClient(cosmos_endpoint, credential=cosmos_key)
            db = client.create_database_if_not_exists(settings.COSMOS_DATABASE)
            container = db.create_container_if_not_exists(id=settings.COSMOS_CONTAINER, partition_key=PartitionKey(path="/conversation_id"))
            container.upsert_item({
                "id": self.id,
                "conversation_id": self.conversation.conversation_id,
                "role": self.role,
                "content": self.content,
                "created_at": self.created_at.isoformat(),
            })
        except Exception as e:
            logger.exception("Failed to persist message to Cosmos: %s", e)
