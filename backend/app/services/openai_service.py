"""
Groq AI Service Layer for AI SQL Assistant.
Uses the OpenAI-compatible Groq API endpoint with automatic model fallback.
"""

import time
from typing import Optional, List, Dict

import openai

from app.core.config import settings
from app.core.logging import logger
from app.utils.exceptions import AIConfigurationError, AIServiceError


class OpenAIService:
    """Service class for interacting with Groq using the OpenAI-compatible SDK."""

    GROQ_BASE_URL = "https://api.groq.com/openai/v1"
    FALLBACK_MODELS = [
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "qwen/qwen3.6-27b",
    ]


    def __init__(self):
        self._client: Optional[openai.OpenAI] = None

    def _get_client(self) -> openai.OpenAI:
        """Lazily initialize and return Groq client."""
        api_key = settings.GROQ_API_KEY

        if not api_key or not api_key.strip() or api_key.startswith("your_"):
            logger.error(
                "Groq request attempted but GROQ_API_KEY is not configured."
            )
            raise AIConfigurationError(
                "Groq service is not configured. "
                "Please provide a valid GROQ_API_KEY in your .env file."
            )

        if self._client is None:
            self._client = openai.OpenAI(
                api_key=api_key.strip(),
                base_url=self.GROQ_BASE_URL,
            )

        return self._client

    def is_configured(self) -> bool:
        """Check if a non-placeholder Groq API key is configured."""
        key = settings.GROQ_API_KEY
        return bool(
            key
            and key.strip()
            and not key.startswith("your_")
        )

    def generate_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> str:
        """
        Send a prompt to Groq and return the generated text response.
        Automatically retries with fallback models if the primary model returns empty content.
        """

        client = self._get_client()

        primary_model = model or settings.GROQ_MODEL
        target_max_tokens = (
            max_tokens
            if max_tokens is not None
            else settings.GROQ_MAX_TOKENS
        )
        target_temp = (
            temperature
            if temperature is not None
            else settings.GROQ_TEMPERATURE
        )

        messages: List[Dict[str, str]] = []

        if system_prompt:
            messages.append(
                {
                    "role": "system",
                    "content": system_prompt,
                }
            )

        messages.append(
            {
                "role": "user",
                "content": prompt,
            }
        )

        models_to_try = [primary_model]
        for fallback in self.FALLBACK_MODELS:
            if fallback not in models_to_try:
                models_to_try.append(fallback)

        last_error: Optional[Exception] = None

        for current_model in models_to_try:
            logger.info(
                f"Groq request started (model: {current_model})"
            )
            start_time = time.perf_counter()

            try:
                response = client.chat.completions.create(
                    model=current_model,
                    messages=messages,
                    max_tokens=target_max_tokens,
                    temperature=target_temp,
                )

                duration_ms = (time.perf_counter() - start_time) * 1000
                logger.info(
                    f"Groq request completed in {duration_ms:.2f}ms"
                )

                content = response.choices[0].message.content or ""
                content = content.strip()

                if content:
                    return content
                else:
                    logger.warning(
                        f"Model {current_model} returned empty content, trying fallback model..."
                    )

            except openai.AuthenticationError as e:
                logger.error("Groq authentication error: Invalid API key.")
                raise AIServiceError(
                    message="Groq authentication failed. Please verify GROQ_API_KEY in .env.",
                    code="AI_AUTH_ERROR",
                    status_code=401,
                )
            except openai.RateLimitError as e:
                logger.warning(f"Groq rate limit on model {current_model}: {e}")
                last_error = e
                continue
            except openai.OpenAIError as e:
                logger.warning(f"Groq error on model {current_model}: {e}")
                last_error = e
                continue
            except Exception as e:
                logger.warning(f"Unexpected error on model {current_model}: {e}")
                last_error = e
                continue

        if last_error:
            raise AIServiceError(
                message=f"Groq API error across all models: {str(last_error)}",
                code="AI_API_ERROR",
                status_code=502,
            )

        raise AIServiceError(
            message="Unable to generate response from AI models. Please retry.",
            code="AI_EMPTY_RESPONSE",
            status_code=502,
        )


# Default singleton instance
openai_service = OpenAIService()