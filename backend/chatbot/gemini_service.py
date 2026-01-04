"""
Gemini Service for RAG Chat Generation
Retrieves API key from Azure Key Vault using centralized secrets manager
Uses singleton pattern for serverless efficiency
"""
import logging
from typing import Dict, Any, Optional
import google.generativeai as genai
from .secrets_manager import secrets_manager

logger = logging.getLogger(__name__)


class GeminiService:
    """Singleton service for Gemini 2.0 Flash integration"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GeminiService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.api_key = None
        self.client = None
        self.model_name = "gemini-2.0-flash-exp"
        
        # Get API key from centralized secrets manager (uses Key Vault)
        self.api_key = secrets_manager.get_secret("GeminiApiKey")
        
        # Initialize Gemini client
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                logger.info("Gemini service initialized successfully with Key Vault credentials")
            except Exception as e:
                logger.error(f"Failed to configure Gemini: {e}")
                self.api_key = None
        else:
            logger.warning("Gemini API key not found in Key Vault")
        
        GeminiService._initialized = True
    
    def generate_rag_response(
        self,
        question: str,
        context: str,
        language: str = "en",
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """
        Generate response using Gemini with RAG context
        
        Args:
            question: User's question
            context: Retrieved context from Azure Search
            language: Response language (en/fr)
            temperature: Model temperature for response creativity
            
        Returns:
            Dict with 'text' and 'confidence' keys
        """
        if not self.api_key:
            logger.warning("Gemini API key not configured, using fallback response")
            return self._fallback_response(question, language)
        
        try:
            # Build RAG prompt
            system_prompt = self._build_system_prompt(language)
            user_prompt = self._build_user_prompt(question, context, language)
            
            # Call Gemini API
            model = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=system_prompt,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": 800,
                }
            )
            
            response = model.generate_content(user_prompt)
            
            if response.text:
                return {
                    "text": response.text,
                    "confidence": 0.85  # Gemini confidence
                }
            else:
                logger.warning("Empty response from Gemini")
                return self._fallback_response(question, language)
                
        except Exception as e:
            logger.exception(f"Gemini generation failed: {e}")
            return self._fallback_response(question, language)
    
    def _build_system_prompt(self, language: str = "en") -> str:
        """Build system prompt for Gemini"""
        if language == "fr":
            return (
                "Tu es un assistant spécialisé dans la Coupe d'Afrique des Nations 2025 (CAN 2025). "
                "Réponds aux questions des utilisateurs uniquement en utilisant le contexte fourni. "
                "Cite toujours les sources de tes réponses. "
                "Si la réponse n'est pas dans le contexte, dis clairement 'Je n'ai pas cette information dans ma base de connaissances'. "
                "Sois concis et précis."
            )
        else:
            return (
                "You are a helpful assistant specialized in the Africa Cup of Nations 2025 (CAN 2025). "
                "Answer user questions using ONLY the provided context. "
                "Always cite sources for your answers. "
                "If the answer is not in the context, clearly state 'I don't have that information in my knowledge base'. "
                "Be concise and accurate."
            )
    
    def _build_user_prompt(self, question: str, context: str, language: str = "en") -> str:
        """Build user prompt with context"""
        if language == "fr":
            return (
                f"Voici le contexte pertinent des documents officiels:\n\n{context}\n\n"
                f"Question de l'utilisateur: {question}\n\n"
                f"Réponds à la question basée uniquement sur le contexte fourni ci-dessus."
            )
        else:
            return (
                f"Here is the relevant context from official documents:\n\n{context}\n\n"
                f"User question: {question}\n\n"
                f"Answer the question based ONLY on the context provided above."
            )
    
    def _fallback_response(self, question: str, language: str = "en") -> Dict[str, Any]:
        """Fallback response when Gemini is unavailable"""
        fallback_responses = {
            "en": {
                "default": "I apologize, but I'm unable to generate a response at this moment. "
                          "The Gemini API key is not configured. Please ensure the API key is set up correctly.",
            },
            "fr": {
                "default": "Je m'excuse, mais je ne peux pas générer de réponse pour le moment. "
                          "La clé API Gemini n'est pas configurée. Veuillez vérifier la configuration.",
            }
        }
        
        return {
            "text": fallback_responses.get(language, fallback_responses["en"]).get("default"),
            "confidence": 0.0
        }


# Singleton instance
gemini_service = GeminiService()
