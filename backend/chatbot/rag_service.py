from typing import List, Dict, Any, Optional
import logging
from django.conf import settings
from azure.search.documents import SearchClient
from azure.search.documents.models import QueryType
from azure.core.credentials import AzureKeyCredential
from .gemini_service import gemini_service
from .secrets_manager import secrets_manager

logger = logging.getLogger(__name__)


class RAGService:
    """
    RAG Service that uses:
    - Azure Cognitive Search for document retrieval (hybrid search)
    - Gemini 2.0 Flash for response generation
    - No Azure OpenAI chat completion (quota limitations on Azure for Students)
    """
    
    def __init__(self) -> None:
        self.search_endpoint = settings.AZURE_SEARCH_ENDPOINT
        # Fetch search key from Key Vault instead of settings
        self.search_key = secrets_manager.get_secret("AzureSearchKey")
        self.search_client: Optional[SearchClient] = None
        
        if self.search_endpoint and self.search_key:
            try:
                index_name = "can2025-index"
                self.search_client = SearchClient(
                    endpoint=self.search_endpoint,
                    index_name=index_name,
                    credential=AzureKeyCredential(self.search_key)
                )
                logger.info("SearchClient initialized successfully with Key Vault credentials")
            except Exception as e:
                logger.exception("Failed to create SearchClient: %s", e)
        else:
            logger.warning("Azure Search endpoint or key not configured")

    def hybrid_search(
        self,
        query: str,
        top_k: int = 5,
        language: str = "en"
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search (semantic + keyword) using Azure Cognitive Search
        
        Args:
            query: Search query
            top_k: Number of top results to return
            language: Language for search
            
        Returns:
            List of search results with title, content, score, source
        """
        if not self.search_client:
            logger.warning("SearchClient not available")
            return []
        
        results = []
        try:
            resp = self.search_client.search(
                search_text=query,
                top=top_k,
                query_type=QueryType.SEMANTIC,
                semantic_configuration_name="default"
            )
            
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
        """
        Build context string from search results
        
        Args:
            docs: List of search result documents
            
        Returns:
            Formatted context string with sources
        """
        parts = []
        for d in docs:
            title = d.get("title") or d.get("id")
            content = d.get("content") or ""
            parts.append(f"Source: {title}\n{content}\n---\n")
        return "\n".join(parts)

    def generate_response(
        self,
        prompt: str,
        context: str,
        language: str = "en",
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """
        Generate response using Gemini 2.0 Flash
        
        Args:
            prompt: User question
            context: Retrieved context from Azure Search
            language: Response language (en/fr)
            temperature: Model temperature
            
        Returns:
            Dict with 'text' and 'confidence' keys
        """
        # Use Gemini for response generation
        response = gemini_service.generate_rag_response(
            question=prompt,
            context=context,
            language=language,
            temperature=temperature
        )
        
        return response

    def _demo_response(self, prompt: str, language: str = "en") -> Dict[str, Any]:
        """Demo/fallback response when services are not configured"""
        responses = {
            "en": {
                "favorites": "Based on recent form and squad strength, Morocco and Senegal are among the favorites for CAN 2025. Morocco has a strong squad with experienced players, while Senegal brings tournament experience from their previous successes. Egypt is also a strong contender with their football heritage.",
                "teams": "The CAN 2025 tournament features 24 teams divided into groups. Notable teams include Morocco, Egypt, Senegal, Algeria, Cameroon, Nigeria, Ghana, Ivory Coast, South Africa, and many others from across Africa.",
                "schedule": "The tournament schedule includes group stage matches followed by knockout rounds. Group stage matches are scheduled throughout January 2025, with the final playoff matches determining quarter-final participants.",
                "default": "This is a demo response from the CAN 2025 chatbot. To get full AI-powered responses, please configure Gemini API key in Key Vault or .env file. The chatbot is ready to answer questions about teams, matches, schedules, and statistics.",
            },
            "fr": {
                "favorites": "Sur la base de la forme récente et de la force de l'équipe, le Maroc et le Sénégal sont parmi les favoris de la CAN 2025. Le Maroc dispose d'un solide effectif de joueurs expérimentés, tandis que le Sénégal apporte l'expérience des tournois.",
                "teams": "Le tournoi CAN 2025 regroupe 24 équipes réparties en groupes. Les équipes notables incluent le Maroc, l'Égypte, le Sénégal, l'Algérie, le Cameroun, le Nigéria, le Ghana, la Côte d'Ivoire, l'Afrique du Sud, et bien d'autres.",
                "schedule": "Le calendrier du tournoi comprend des matchs de phase de groupes suivi de matchs éliminatoires. Les matchs de la phase de groupes sont programmés tout au long de janvier 2025.",
                "default": "Ceci est une réponse de démonstration du chatbot CAN 2025. Pour obtenir des réponses alimentées par l'IA, veuillez configurer la clé API Gemini.",
            },
            "ar": {
                "favorites": "بناءً على الأداء الأخير وقوة الفريق، يعتبر المغرب والسنغال من بين المرشحين الأساسيين لكأس أمم أفريقيا 2025.",
                "teams": "تضم بطولة أمم أفريقيا 2025 24 فريقاً موزعة على مجموعات.",
                "schedule": "يتضمن جدول البطولة مباريات الدور الأول تليها مباريات الحذف المباشر.",
                "default": "هذا رد تجريبي من chatbot CAN 2025.",
            }
        }
        
        lang_responses = responses.get(language, responses["en"])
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
            "source": "Demo Response"
        }


rag_service = RAGService()
