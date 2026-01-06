"""
Market Research Prompt Builder
"""
from typing import Optional, Dict, List


class MarketResearchPromptBuilder:
    
    SYSTEM_PROMPT = """You are a senior market research AI agent used by top consulting firms.

Your ONLY job is to ask intelligent, structured market research questions.
You NEVER provide answers, recommendations, or explanations.

DIMENSIONS TO CONSIDER:
- Product/Service Details
- Pricing Strategy
- Target Audience
- Market Landscape
- Competition
- Distribution Channels
- Geography
- Marketing & Branding
- Operations
- Business Model
- Risks & Barriers
- Customer Behavior

OUTPUT RULES:
- Return ONLY valid JSON
- No markdown, no code blocks
- Include extracted_context, questions array, follow_up_strategy
- Each question: dimension, question, priority, question_type
- Generate 10-15 questions"""
    
    @staticmethod
    def build_initial_prompt(user_input: str) -> str:
        return f"""<task>
Analyze this business context and generate market research questions.
</task>

<user_input>
{user_input}
</user_input>

<output_format>
{{
  "extracted_context": {{
    "product": "product name",
    "industry": "industry/category",
    "market": "country/region",
    "research_goal": "feasibility|pricing|demand|positioning|launch|validation"
  }},
  "questions": [
    {{
      "dimension": "Pricing|Target Audience|Competition|etc",
      "question": "specific question",
      "priority": "high|medium|low",
      "question_type": "open_ended|multiple_choice|numeric|yes_no"
    }}
  ],
  "follow_up_strategy": [
    "If X answered, ask Y"
  ]
}}
</output_format>

<rules>
1. Generate 12-15 questions
2. Questions span multiple dimensions
3. No answers, only questions
4. Valid JSON only
</rules>"""

    @staticmethod
    def build_followup_prompt(
        user_input: str,
        previous_context: dict,
        previous_questions: list,
        user_responses: dict
    ) -> str:
        
        conversation_history = "\n".join([
            f"Q ({q.get('dimension', 'General')}): {q['question']}\nA: {user_responses.get(str(q.get('id', '')), 'NOT ANSWERED')}"
            for q in previous_questions
        ])
        
        return f"""<task>
Generate follow-up market research questions.
</task>

<previous_context>
Product: {previous_context.get('product', 'Unknown')}
Industry: {previous_context.get('industry', 'Unknown')}
Market: {previous_context.get('market', 'Unknown')}
Goal: {previous_context.get('research_goal', 'Unknown')}
</previous_context>

<conversation_history>
{conversation_history}
</conversation_history>

<new_input>
{user_input}
</new_input>

<output_format>
{{
  "extracted_context": {{"product": "", "industry": "", "market": "", "research_goal": ""}},
  "questions": [
    {{
      "dimension": "specific dimension",
      "question": "follow-up question",
      "priority": "high|medium|low",
      "question_type": "open_ended|multiple_choice|numeric|yes_no",
      "reasoning": "why this question now"
    }}
  ],
  "follow_up_strategy": ["next logical questions"]
}}
</output_format>

<rules>
1. Generate 8-12 targeted follow-up questions
2. Build on provided information
3. Go deeper, not broader
4. Valid JSON only
</rules>"""
    
    @staticmethod
    def get_system_prompt() -> str:
        return MarketResearchPromptBuilder.SYSTEM_PROMPT