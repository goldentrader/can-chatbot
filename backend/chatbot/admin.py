from django.contrib import admin
from .models import Team, Match, RAGDocument, SentimentRecord, Conversation, Message

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "country_code")

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("home_team", "away_team", "date", "group")

@admin.register(RAGDocument)
class RAGDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "source")

@admin.register(SentimentRecord)
class SentimentRecordAdmin(admin.ModelAdmin):
    list_display = ("team", "sentiment", "source", "created_at")

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("conversation_id", "created_at", "language")

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "conversation", "role", "created_at")
