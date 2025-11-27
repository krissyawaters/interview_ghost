# core/ai_brain.py

import json
from pathlib import Path
from typing import Dict, Any
import os
import httpx

# ================== AZURE SETTINGS ==================
AZURE_OPENAI_ENDPOINT = "https://interview-ghost-resource.cognitiveservices.azure.com/"
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
AZURE_OPENAI_DEPLOYMENT = "gpt-4.1-mini"          # must EXACTLY match your deployment name
AZURE_OPENAI_API_VERSION = "2025-01-01-preview"      # from your Azure deployment page
# ====================================================


class ProfileManager:
    def __init__(self, config_path: Path):
        self.config_path = config_path
        self._profiles = self._load_profiles()

    def _load_profiles(self) -> Dict[str, Any]:
        with self.config_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def list_profiles(self) -> Dict[str, Any]:
        return self._profiles

    def get_profile(self, key: str) -> Dict[str, Any]:
        return self._profiles.get(key, self._profiles["default"])


class AIBrain:
    def __init__(self, profile: Dict[str, Any]):
        self.profile = profile

    def build_system_prompt(self) -> str:
        summary = self.profile.get("summary", "")
        voice = self.profile.get("voice", "")
        skills = ", ".join(self.profile.get("skills", []))

        return (
            "You are a silent interview coach for the user.\n"
            f"User background: {summary}\n"
            f"User skills: {skills}\n"
            f"User voice: {voice}\n\n"
            "Your job is to suggest spoken answers to interview questions.\n"
            "Constraints:\n"
            "- 3 to 6 sentences.\n"
            "- Spoken, natural, not academic.\n"
            "- Direct and confident.\n"
            "- Answer the question clearly before adding nuance.\n"
        )

    def build_user_prompt(self, question: str, role_context: str = "") -> str:
        hero_stories_text = self._format_hero_stories()

        return (
            f"Interview question: \"{question.strip()}\".\n\n"
            f"Role context (job description or summary): {role_context.strip()}\n\n"
            "Relevant stories from the user's experience:\n"
            f"{hero_stories_text}\n\n"
            "Now craft a strong spoken answer the user could say in an interview.\n"
            "Keep it concise but complete. Return only the answer text."
        )

    def _format_hero_stories(self) -> str:
        stories = self.profile.get("hero_stories", [])
        if not stories:
            return "No stories provided."
        return "\n".join(
            [f"- {s.get('title', 'Untitled')}: {s.get('summary', '')}" for s in stories]
        )

    def suggest_answer(self, question: str, role_context: str = "") -> str:
        """Call Azure OpenAI chat completions and return an answer string (synchronous)."""
        if not question.strip():
            return "Type a question first."

        system_prompt = self.build_system_prompt()
        user_prompt = self.build_user_prompt(question, role_context)

        url = (
            f"{AZURE_OPENAI_ENDPOINT}"
            f"openai/deployments/{AZURE_OPENAI_DEPLOYMENT}/chat/completions"
            f"?api-version={AZURE_OPENAI_API_VERSION}"
        )

        headers = {
            "Content-Type": "application/json",
            "api-key": AZURE_OPENAI_KEY,
        }

        # Minimal, supported payload for gpt-5-mini on chat/completions
        payload = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_completion_tokens": 300,
            "temperature": 0.7
        }

        try:
            with httpx.Client(timeout=30) as client:
                resp = client.post(url, headers=headers, json=payload)

            if resp.status_code != 200:
                # Surface raw Azure error so we can see exactly what it hates
                return f"Azure error {resp.status_code}: {resp.text}"

            data = resp.json()
            choices = data.get("choices", [])
            if not choices:
                return f"Azure returned no choices: {data}"

            msg = choices[0].get("message", {})
            content = msg.get("content", "")
            if not content:
                return f"Azure returned empty content: {data}"

            return content.strip()

        except Exception as e:
            return f"Error calling Azure OpenAI: {e}"
