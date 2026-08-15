"""
Groq AI Service Layer for AI SQL Assistant.
Uses the OpenAI-compatible Groq API endpoint.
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

        :param prompt: User prompt or instruction
        :param system_prompt: Optional system instructions
        :param model: Target Groq model
        :param max_tokens: Maximum tokens in response
        :param temperature: Sampling temperature
        :return: Generated string response
        """

        client = self._get_client()

        target_model = model or settings.GROQ_MODEL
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

        logger.info(
            f"Groq request started (model: {target_model})"
        )

        start_time = time.perf_counter()

        try:
            response = client.chat.completions.create(
                model=target_model,
                messages=messages,
                max_tokens=target_max_tokens,
                temperature=target_temp,
            )

            duration_ms = (
                time.perf_counter() - start_time
            ) * 1000

            logger.info(
                f"Groq request completed in {duration_ms:.2f}ms"
            )

            content = response.choices[0].message.content or ""

            return content.strip()

        except openai.AuthenticationError:
            logger.error(
                "Groq authentication error: Invalid API key."
            )
            raise AIServiceError(
                message=(
                    "Groq authentication failed. "
                    "Please verify GROQ_API_KEY in .env."
                ),
                code="AI_AUTH_ERROR",
                status_code=401,
            )

        except openai.RateLimitError:
            logger.warning(
                "Groq rate limit or quota error."
            )
            raise AIServiceError(
                message=(
                    "Groq rate limit or quota exceeded. "
                    "Please retry later or check your Groq account limits."
                ),
                code="AI_RATE_LIMIT",
                status_code=429,
            )

        except openai.APITimeoutError:
            logger.error(
                "Groq request timed out."
            )
            raise AIServiceError(
                message="Groq request timed out. Please retry.",
                code="AI_TIMEOUT",
                status_code=504,
            )

        except openai.APIConnectionError:
            logger.error(
                "Groq connection error."
            )
            raise AIServiceError(
                message=(
                    "Unable to connect to Groq servers. "
                    "Check network connectivity."
                ),
                code="AI_CONNECTION_ERROR",
                status_code=502,
            )

        except openai.OpenAIError as e:
            logger.error(
                f"Groq API error: {type(e).__name__}"
            )
            raise AIServiceError(
                message=f"Groq API returned an error: {str(e)}",
                code="AI_API_ERROR",
                status_code=502,
            )

        except Exception as e:
            logger.error(
                f"Unexpected error during Groq call: {type(e).__name__}"
            )
            raise AIServiceError(
                message=(
                    "An unexpected error occurred while "
                    "communicating with Groq."
                ),
                code="AI_UNEXPECTED_ERROR",
                status_code=500,
            )


# Default singleton instance
openai_service = OpenAIService()