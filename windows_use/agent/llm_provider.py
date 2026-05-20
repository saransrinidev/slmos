"""
LLM Provider for Luffi AI Agent.
Gemini-only.
"""

import os
import json
from typing import Optional, Tuple


# Provider constants (kept for backwards compatibility with callers)
PROVIDER_GEMINI = "gemini"
VALID_PROVIDERS = [PROVIDER_GEMINI]

# Default model
DEFAULT_MODELS = {
    PROVIDER_GEMINI: "gemini-2.0-flash",
}


def create_llm(provider: str = PROVIDER_GEMINI, api_key: str = "", model: Optional[str] = None, temperature: float = 0.3):
    """
    Create a Gemini LLM instance.

    Args:
        provider: Must be 'gemini' (kept for backwards compatibility).
        api_key: Google AI Studio API key.
        model: Optional model override. Defaults to gemini-2.0-flash.
        temperature: LLM temperature.

    Returns:
        A LangChain-compatible chat model instance.
    """
    provider = (provider or PROVIDER_GEMINI).lower().strip()
    if provider != PROVIDER_GEMINI:
        raise ValueError(f"Only '{PROVIDER_GEMINI}' is supported. Got: '{provider}'")

    if not api_key or not api_key.strip():
        raise ValueError("Google API key is required for Gemini.")

    api_key = api_key.strip()
    model_name = model or DEFAULT_MODELS[PROVIDER_GEMINI]

    from langchain_google_genai import ChatGoogleGenerativeAI
    return ChatGoogleGenerativeAI(
        model=model_name,
        temperature=temperature,
        google_api_key=api_key,
    )


def prompt_provider_selection() -> Tuple[str, str]:
    """
    Interactive terminal prompt to enter Gemini API key.

    Returns:
        (provider, api_key) tuple
    """
    print("\n" + "=" * 50)
    print("🤖 Gemini API Setup")
    print("=" * 50)
    print("\nGet your Google API key from: https://aistudio.google.com/app/apikey\n")

    while True:
        try:
            api_key = input("Paste your Google API key: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            raise SystemExit(0)

        if api_key:
            break
        print("API key cannot be empty. Please try again.")

    _save_provider_config(PROVIDER_GEMINI, api_key)

    print(f"\n✅ Using Gemini ({DEFAULT_MODELS[PROVIDER_GEMINI]})")
    print("=" * 50 + "\n")

    return PROVIDER_GEMINI, api_key


def _save_provider_config(provider: str, api_key: str):
    """Persist provider + key to .env for future runs."""
    env_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        ".env",
    )

    existing_lines = []
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            existing_lines = f.readlines()

    keys_to_set = {
        "LLM_PROVIDER": PROVIDER_GEMINI,
        "GOOGLE_API_KEY": api_key,
    }

    updated_keys = set()
    new_lines = []
    for line in existing_lines:
        key = line.split("=", 1)[0].strip().strip("'\"")
        if key in keys_to_set:
            new_lines.append(f"{key}='{keys_to_set[key]}'\n")
            updated_keys.add(key)
        else:
            new_lines.append(line)

    for key, value in keys_to_set.items():
        if key not in updated_keys:
            new_lines.append(f"{key}='{value}'\n")

    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)


def load_provider_from_env() -> Tuple[Optional[str], Optional[str]]:
    """
    Load Gemini config from environment variables.

    Returns:
        (provider, api_key) or (None, None) if not configured.
    """
    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return None, None
    return PROVIDER_GEMINI, api_key


def load_provider_from_config(config_path: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Load Gemini key from the JSON config file (used by api_server).

    Args:
        config_path: Path to api_keys.json

    Returns:
        (provider, api_key) or (None, None) if not configured.
    """
    if not os.path.exists(config_path):
        return None, None

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        api_key = (data.get("google_api_key") or "").strip()
        if not api_key:
            return None, None

        return PROVIDER_GEMINI, api_key
    except Exception:
        return None, None


def get_or_prompt_llm(temperature: float = 0.3):
    """
    Main entry point for terminal apps. Loads Gemini key from env or prompts user.

    Returns:
        A LangChain-compatible chat model instance
    """
    provider, api_key = load_provider_from_env()

    if not provider:
        provider, api_key = prompt_provider_selection()

    return create_llm(provider, api_key, temperature=temperature)
