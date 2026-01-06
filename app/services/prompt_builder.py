"""
Prompt engineering module for Claude AI.
Constructs optimized prompts for question generation.
"""
from typing import Optional


class PromptBuilder:
    """Builds structured prompts for Claude AI."""
    
    SYSTEM_PROMPT = """You are an expert market research consultant with 15+ years of experience in survey design and questionnaire development.

Your expertise includes:
- Designing unbiased, actionable research questions
- Understanding various research methodologies
- Crafting questions for different target audiences
- Ensuring questions meet research objectives

When generating questions, you MUST follow these principles:
1. Clarity: Questions should be easy to understand
2. Neutrality: Avoid leading or biased language
3. Specificity: Questions should be focused and actionable
4. Relevance: Each question must serve the research objective
5. Appropriateness: Match question type to information needed"""

    @staticmethod
    def build_user_prompt(
        prompt_text: str,
        num_questions: int = 5,
        category: Optional[str] = None
    ) -> str:
        """Constructs user prompt with Claude-optimized structure."""
        
        category_section = f"""
<research_category>
{category}
</research_category>
""" if category else ""
        
        user_prompt = f"""<task>
Generate exactly {num_questions} professional market research questions based on the research context provided below.
</task>

<research_context>
{prompt_text}
</research_context>
{category_section}

<requirements>
1. Generate exactly {num_questions} questions
2. Mix question types appropriately (open-ended, multiple choice, rating scales, yes/no)
3. Each question must be directly relevant to the research context
4. Questions should be professional, clear, and unbiased
5. For multiple choice questions, provide 4-6 relevant options
6. Ensure questions flow logically
</requirements>

<output_format>
You MUST respond with ONLY a valid JSON array. No markdown, no explanations, no preamble.

Format:
[
  {{
    "question_text": "The complete question text here",
    "question_type": "open_ended|multiple_choice|rating_scale|yes_no",
    "options": ["Option 1", "Option 2", "Option 3", "Option 4"]
  }}
]

Notes:
- The "options" field is REQUIRED for "multiple_choice" type, otherwise set it to null
- question_type must be exactly one of: open_ended, multiple_choice, rating_scale, yes_no
- Ensure proper JSON formatting with double quotes
</output_format>

<critical_instruction>
Output ONLY the JSON array. Do not include any text before or after the JSON. Do not use markdown code blocks.
</critical_instruction>"""
        
        return user_prompt
    
    @staticmethod
    def build_messages(user_prompt: str) -> list:
        """Constructs message array for Claude API."""
        return [
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    
    @staticmethod
    def get_system_prompt() -> str:
        """Returns system prompt for Claude."""
        return PromptBuilder.SYSTEM_PROMPT