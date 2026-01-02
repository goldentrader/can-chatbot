import uuid
import logging
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Avg
from django_filters.rest_framework import DjangoFilterBackend
from .models import Team, Match, SentimentRecord, Conversation, Message
from .serializers import TeamSerializer, MatchSerializer, SentimentRecordSerializer, ConversationSerializer, MessageSerializer
from .rag_service import rag_service
from django.conf import settings

logger = logging.getLogger(__name__)


class TeamViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["name", "country_code"]


class MatchViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Match.objects.all()
    serializer_class = MatchSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["group", "date", "home_team", "away_team"]

    @action(detail=False, methods=["get"])
    def standings(self, request):
        # Basic standings grouping by group
        groups = {}
        for m in self.get_queryset():
            grp = m.group or "N/A"
            groups.setdefault(grp, []).append(MatchSerializer(m).data)
        return Response(groups)


class SentimentView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        # Return average sentiments per team
        qs = SentimentRecord.objects.values("team__name").annotate(avg_sentiment=Avg("sentiment"))
        return Response(list(qs))


class ChatView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        payload = request.data
        user_query = payload.get("query")
        language = payload.get("language", "en")
        conversation_id = payload.get("conversation_id") or str(uuid.uuid4())
        if not user_query:
            return Response({"error": "Missing 'query' in request"}, status=status.HTTP_400_BAD_REQUEST)
        # RAG retrieval
        docs = rag_service.hybrid_search(user_query, top_k=5, language=language)
        context = rag_service.build_context(docs)
        # generate
        gen = rag_service.generate_response(user_query, context, language=language)
        # persist conversation and messages
        conv, _ = Conversation.objects.get_or_create(conversation_id=conversation_id, defaults={"language": language})
        # Save user message
        user_msg = Message(id=str(uuid.uuid4()), conversation=conv, role="user", content=user_query)
        user_msg.save()
        # Save assistant message
        assistant_msg = Message(id=str(uuid.uuid4()), conversation=conv, role="assistant", content=gen.get("text", ""))
        assistant_msg.save()
        # Build sources list
        sources = [ {"title": d.get("title"), "source": d.get("source"), "score": d.get("score")} for d in docs ]
        return Response({
            "conversation_id": conversation_id,
            "response": gen.get("text"),
            "confidence": gen.get("confidence"),
            "sources": sources,
        })


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    return Response({"status": "ok"})
