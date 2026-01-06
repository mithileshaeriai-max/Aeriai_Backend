"""
API routes for question generation.
Handles generation requests and quota management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import json
import traceback

from ..database import get_db
from ..models.user import User
from ..models.prompt import Prompt
from ..models.question import Question
from ..schemas.question_schema import (
    GenerateQuestionsRequest,
    GenerateQuestionsResponse,
    QuestionResponse
)
from ..services.claude_service import ClaudeService
from ..services.usage_service import UsageService

router = APIRouter(prefix="/api/v1", tags=["Question Generation"])


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Demo auth user"""
    user = db.query(User).filter(User.email == "demo@example.com").first()

    if not user:
        user = User(
            email="demo@example.com",
            name="Demo User",
            tier="free"
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    return user


@router.post("/generate", response_model=GenerateQuestionsResponse)
async def generate_questions(
    request: GenerateQuestionsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print(f"\n{'='*60}")
    print(f"🚀 NEW REQUEST: Generate {request.num_questions} questions")
    print(f"👤 User: {current_user.email} (ID: {current_user.id})")
    print(f"{'='*60}\n")

    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )

    # Quota check
    has_quota, remaining = UsageService.check_quota(db, current_user)
    print(f"📊 Quota check: {remaining} remaining")

    if not has_quota:
        reset_time = UsageService.get_quota_reset_time()
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily limit reached. Resets at {reset_time.isoformat()}Z"
        )

    try:
        # ---------------- Claude Call ----------------
        print("🔹 Initializing Claude service...")
        claude_service = ClaudeService()

        result = claude_service.generate_research_questions(
            user_input=request.prompt_text
        )

        questions_data = result["questions"]
        tokens_used = result["tokens_used"]
        processing_time = result["processing_time_ms"]

        print(f"✅ Claude generated {len(questions_data)} questions")

        # ---------------- Save Prompt ----------------
        prompt = Prompt(
            user_id=current_user.id,
            prompt_text=request.prompt_text,
            category=request.category,
            tokens_used=tokens_used,
            processing_time=processing_time
        )
        db.add(prompt)
        db.flush()

        # ---------------- Save Questions ----------------
        question_objects = []

        for idx, q in enumerate(questions_data):
            question = Question(
                prompt_id=prompt.id,
                question_text=q["question"],
                question_type=q.get("question_type", "open_ended"),
                options=json.dumps(q.get("options")) if q.get("options") else None,
                order_index=idx
            )
            db.add(question)
            question_objects.append(question)

        db.commit()

        for q in question_objects:
            db.refresh(q)

        _, remaining_after = UsageService.check_quota(db, current_user)

        print("🎉 SUCCESS")

        return GenerateQuestionsResponse(
            prompt_id=prompt.id,
            questions=[QuestionResponse.model_validate(q) for q in question_objects],
            tokens_used=tokens_used,
            processing_time=processing_time,
            remaining_quota=remaining_after
        )

    except Exception as e:
        traceback.print_exc()
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Generation failed: {str(e)}"
        )
