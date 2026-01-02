from typing import List, Dict, Any, Optional
import logging
from django.conf import settings
from azure.search.documents import SearchClient
from azure.search.documents.models import QueryType
from openai import AzureOpenAI
from azure.core.credentials import AzureKeyCredential

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(self) -> None:
        self.search_endpoint = settings.AZURE_SEARCH_ENDPOINT
        self.search_key = settings.AZURE_SEARCH_KEY
        self.openai_endpoint = settings.AZURE_OPENAI_ENDPOINT
        self.openai_key = settings.AZURE_OPENAI_KEY
        self.search_client: Optional[SearchClient] = None
        self.openai_client: Optional[AzureOpenAI] = None
        if self.search_endpoint and self.search_key:
            try:
                index_name = "can2025-index"
                self.search_client = SearchClient(endpoint=self.search_endpoint, index_name=index_name, credential=AzureKeyCredential(self.search_key))
            except Exception as e:
                logger.exception("Failed to create SearchClient: %s", e)
        if self.openai_endpoint and self.openai_key:
            try:
                self.openai_client = AzureOpenAI(api_key=self.openai_key, api_version="2023-12-01-preview", azure_endpoint=self.openai_endpoint)
            except Exception as e:
                logger.exception("Failed to create AzureOpenAI client: %s", e)

    def hybrid_search(self, query: str, top_k: int = 5, language: str = "en") -> List[Dict[str, Any]]:
        if not self.search_client:
            return []
        # Hybrid search: semantic + keyword via Azure Cognitive Search
        results = []
        try:
            search_text = query
            resp = self.search_client.search(search_text, top=top_k, query_type=QueryType.SEMANTIC, semantic_configuration_name="default")
            for r in resp:
                results.append({
                    "id": r["id"] if "id" in r else getattr(r, "id", None),
                    "title": r.get("title"),
                    "content": r.get("content"),
                    "score": getattr(r, "@search.score", None) or r.get("@search.score"),
                    "source": r.get("source"),
                })
        except Exception as e:
            logger.exception("Search failed: %s", e)
        return results

    def build_context(self, docs: List[Dict[str, Any]]) -> str:
        parts = []
        for d in docs:
            title = d.get("title") or d.get("id")
            content = d.get("content") or ""
            parts.append(f"Source: {title}\n{content}\n---\n")
        return "\n".join(parts)

    def generate_response(self, prompt: str, context: str, language: str = "en", temperature: float = 0.2) -> Dict[str, Any]:
        # Demo/Fallback mode: return mock response if OpenAI not configured
        if not self.openai_client:
            logger.warning("OpenAI client not configured, using demo mode")
            return self._demo_response(prompt, language)
        
        system_prompt = (
            "You are an assistant specialized in the Africa Cup of Nations 2025 (CAN 2025). "
            "Answer user queries using the provided context and cite sources. Respond in the requested language."
        )
        combined = f"Context:\n{context}\nUser Query:\n{prompt}\nInstructions: Use context to answer and include source citations and a confidence score."
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": combined},
                ],
                max_tokens=800,
                temperature=temperature,
            )
            content = response.choices[0].message.content
            confidence = 0.8
            return {"text": content, "confidence": confidence}
        except Exception as e:
            logger.exception("OpenAI generation failed: %s", e)
            return {"text": "I'm sorry — I couldn't generate a response right now.", "confidence": 0.0}

    def _demo_response(self, prompt: str, language: str = "en") -> Dict[str, Any]:
        """Demo/fallback response when Azure OpenAI is not configured"""
        responses = {
            "en": {
                "favorites": "Based on recent form and squad strength, Morocco and Senegal are among the favorites for CAN 2025. Morocco has a strong squad with experienced players, while Senegal brings tournament experience from their previous successes. Egypt is also a strong contender with their football heritage.",
                "teams": "The CAN 2025 tournament features 24 teams divided into groups. Notable teams include Morocco, Egypt, Senegal, Algeria, Cameroon, Nigeria, Ghana, Ivory Coast, South Africa, and many others from across Africa.",
                "schedule": "The tournament schedule includes group stage matches followed by knockout rounds. Group stage matches are scheduled throughout January 2025, with the final playoff matches determining quarter-final participants.",
                "default": "This is a demo response from the CAN 2025 chatbot. To get full AI-powered responses, please configure Azure OpenAI credentials in your .env file (AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY). The chatbot is ready to answer questions about teams, matches, schedules, and statistics.",
            },
            "fr": {
                "favorites": "Sur la base de la forme récente et de la force de l'équipe, le Maroc et le Sénégal sont parmi les favoris de la CAN 2025. Le Maroc dispose d'un solide effectif de joueurs expérimentés, tandis que le Sénégal apporte l'expérience des tournois.",
                "teams": "Le tournoi CAN 2025 regroupe 24 équipes réparties en groupes. Les équipes notables incluent le Maroc, l'Égypte, le Sénégal, l'Algérie, le Cameroun, le Nigéria, le Ghana, la Côte d'Ivoire, l'Afrique du Sud, et bien d'autres.",
                "schedule": "Le calendrier du tournoi comprend des matchs de phase de groupes suivi de matchs éliminatoires. Les matchs de la phase de groupes sont programmés tout au long de janvier 2025.",
                "default": "Ceci est une réponse de démonstration du chatbot CAN 2025. Pour obtenir des réponses alimentées par l'IA, veuillez configurer les identifiants Azure OpenAI dans votre fichier .env.",
            },
            "ar": {
                "favorites": "بناءً على الأداء الأخير وقوة الفريق، يعتبر المغرب والسنغال من بين المرشحين الأساسيين لكأس أمم أفريقيا 2025. يتمتع المغرب بفريق قوي، بينما يجلب السنغال خبرة البطولات.",
                "teams": "تضم بطولة أمم أفريقيا 2025 24 فريقاً موزعة على مجموعات. تشمل الفرق البارزة المغرب ومصر والسنغال والجزائر والكاميرون ونيجيريا وغانا وساحل العاج وجنوب أفريقيا وغيرها.",
                "schedule": "يتضمن جدول البطولة مباريات الدور الأول تليها مباريات الحذف المباشر. تُقام مباريات الدور الأول طوال شهر يناير 2025.",
                "default": "هذا رد تجريبي من chatbot CAN 2025. للحصول على استجابات مدعومة بالذكاء الاصطناعي، يرجى تكوين بيانات اعتماد Azure OpenAI في ملف .env الخاص بك.",
            }
        }
        
        # Get language-specific responses
        lang_responses = responses.get(language, responses["en"])
        
        # Match keywords in prompt to provide relevant demo response
        prompt_lower = prompt.lower()
        if any(word in prompt_lower for word in ["favorite", "strong", "best", "win"]):
            response_text = lang_responses["favorites"]
        elif any(word in prompt_lower for word in ["team", "teams", "country"]):
            response_text = lang_responses["teams"]
        elif any(word in prompt_lower for word in ["schedule", "match", "when", "date"]):
            response_text = lang_responses["schedule"]
        else:
            response_text = lang_responses["default"]
        
        return {
            "text": response_text,
            "confidence": 0.7,
            "demo_mode": True,
            "source": "Demo Response - Configure Azure OpenAI for full AI responses"
        }


rag_service = RAGService()
