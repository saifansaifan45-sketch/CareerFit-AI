"""Centralized Groq API client with retries, error handling, and JSON mode support."""

from __future__ import annotations

import time
from typing import Optional

from groq import APIConnectionError, APIError, APITimeoutError, Groq, RateLimitError

from config.settings import Settings, get_settings
from utils.logger import get_logger

logger = get_logger(__name__)


class GroqAPIError(RuntimeError):
    """User-facing exception raised when Groq API calls fail."""


class GroqService:
    """Wraps the Groq Python SDK with safe configuration and error handling."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()
        if not self.settings.is_groq_configured():
            raise GroqAPIError(
                "GROQ_API_KEY is missing or invalid. Please configure it in your .env file."
            )
        self.model = self.settings.groq_model
        self.client = Groq(
            api_key=self.settings.groq_api_key,
            timeout=self.settings.groq_timeout_seconds,
        )

    def generate_json(self, prompt: str, system_prompt: str | None = None) -> str:
        """Send a prompt to Groq and return the response text, preferring JSON mode.

        Retries transient rate-limit and timeout errors with short backoff.
        """
        sys_msg = system_prompt or (
            "You are a precise analytical assistant. Respond ONLY with a valid JSON object. "
            "Do not include markdown commentary outside the JSON."
        )
        messages = [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": prompt},
        ]

        attempts = max(1, self.settings.groq_max_retries + 1)
        last_error: Optional[Exception] = None
        use_json_mode = True

        for attempt in range(1, attempts + 1):
            try:
                kwargs = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": 0.1,
                }
                if use_json_mode:
                    kwargs["response_format"] = {"type": "json_object"}

                logger.info(
                    "Calling Groq model '%s' (attempt %d/%d).",
                    self.model,
                    attempt,
                    attempts,
                )
                response = self.client.chat.completions.create(**kwargs)
                content = response.choices[0].message.content if response.choices else ""
                if not content:
                    raise GroqAPIError("Groq API returned an empty completion.")
                return content

            except RateLimitError as exc:
                last_error = exc
                logger.warning("Groq rate limit hit on attempt %d/%d.", attempt, attempts)
                if attempt < attempts:
                    time.sleep(2.0 * attempt)
                else:
                    raise GroqAPIError(
                        "Groq API rate limit exceeded. Please wait a moment and try again."
                    ) from exc

            except APITimeoutError as exc:
                last_error = exc
                logger.warning("Groq request timed out on attempt %d/%d.", attempt, attempts)
                if attempt < attempts:
                    time.sleep(1.5 * attempt)
                else:
                    raise GroqAPIError(
                        "Groq API request timed out. Please try again."
                    ) from exc

            except APIConnectionError as exc:
                last_error = exc
                logger.error("Groq connection error: %s", type(exc).__name__)
                raise GroqAPIError(
                    "Unable to connect to the Groq API. Please check your internet connection."
                ) from exc

            except APIError as exc:
                last_error = exc
                err_msg = str(exc)
                # If the selected model does not support response_format json_object, retry once without it
                if use_json_mode and "response_format" in err_msg.lower():
                    logger.warning(
                        "Model '%s' rejected json_object mode; retrying without response_format.",
                        self.model,
                    )
                    use_json_mode = False
                    continue
                logger.error("Groq API error: %s", type(exc).__name__)
                raise GroqAPIError(
                    f"Groq API error using model '{self.model}'. "
                    "Verify that the model name is valid and your API key is active."
                ) from exc

        raise GroqAPIError(f"Groq API request failed: {last_error}")
