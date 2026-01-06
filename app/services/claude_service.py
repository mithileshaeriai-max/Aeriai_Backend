"""
Claude Service - Market Research Question Generator
Stable & Production Ready
"""

from anthropic import Anthropic
from typing import List, Dict, Optional
import json
import time
import re

from ..config import get_settings
from .market_research_prompt_builder import MarketResearchPromptBuilder

settings = get_settings()


class ClaudeService:

    def __init__(self):
        print("🔹 Initializing Claude Service...")
        self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.CLAUDE_MODEL
        self.max_tokens = settings.CLAUDE_MAX_TOKENS
        print(f"✅ Claude initialized with model: {self.model}")

    def generate_research_questions(
        self,
        user_input: str,
        conversation_history: Optional[List] = None,
        previous_context: Optional[Dict] = None
    ) -> Dict:

        print("\n🔹 Generating research questions...")
        start_time = time.time()

        if not conversation_history:
            user_prompt = MarketResearchPromptBuilder.build_initial_prompt(user_input)
        else:
            user_prompt = MarketResearchPromptBuilder.build_followup_prompt(
                user_input=user_input,
                previous_context=previous_context or {},
                previous_questions=conversation_history[-1].get("questions", []),
                user_responses=self._extract_responses(conversation_history)
            )

        system_prompt = MarketResearchPromptBuilder.get_system_prompt()

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=0.7,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )

        content = response.content[0].text
        processing_time = int((time.time() - start_time) * 1000)

        result = self._parse_json_response(content)
        result["tokens_used"] = response.usage.input_tokens + response.usage.output_tokens
        result["processing_time_ms"] = processing_time

        self._validate_output(result)

        return result

    def _extract_responses(self, conversation_history: List) -> Dict:
        responses = {}
        for turn in conversation_history:
            for resp in turn.get("user_responses", []):
                responses[str(resp.get("question_id"))] = resp.get("answer", "")
        return responses

    def _parse_json_response(self, content: str) -> Dict:
        cleaned = re.sub(r"```json|```", "", content).strip()
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise ValueError("Invalid JSON from Claude")
        return json.loads(match.group())

    def _validate_output(self, result: Dict):
        for key in ["extracted_context", "questions", "follow_up_strategy"]:
            if key not in result:
                raise ValueError(f"Missing key: {key}")

        if not result["questions"]:
            raise ValueError("No questions generated")

        for q in result["questions"]:
            q.setdefault("priority", "medium")
            q.setdefault("question_type", "open_ended")

    def validate_api_key(self) -> bool:
        self.client.messages.create(
            model=self.model,
            max_tokens=5,
            messages=[{"role": "user", "content": "ping"}],
        )
        return True
