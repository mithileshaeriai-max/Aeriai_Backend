"""
Market Research Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import traceback
from typing import List, Dict

from ..database import get_db
from ..models.user import User
from ..models.prompt import Prompt
from ..models.question import Question
from ..models.user_response import UserResponse
from ..schemas.research_schema import (
    ResearchQuestionRequest,
    ResearchQuestionResponse,
    ResearchResponseRequest,
    ResearchResponseSubmission,
    ExtractedContext,
    ResearchQuestion
)
from ..services.claude_service import ClaudeService
from ..services.usage_service import UsageService

router = APIRouter(prefix="/api/v1/research", tags=["Market Research"])


def get_current_user(db: Session = Depends(get_db)) -> User:
    user = db.query(User).filter(User.email == "demo@example.com").first()
    if not user:
        user = User(email="demo@example.com", name="Demo User", tier="free")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


@router.post("/generate", response_model=ResearchQuestionResponse)
async def generate_research_questions(
    request: ResearchQuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate market research questions"""
    
    print(f"\n{'='*60}")
    print(f"🔬 RESEARCH: Generate Questions")
    print(f"👤 User: {current_user.email}")
    print(f"🆔 Conversation: {request.conversation_id}")
    print(f"{'='*60}\n")
    
    if not current_user.is_active:
        raise HTTPException(status_code=403, detail="Account inactive")
    
    has_quota, remaining = UsageService.check_quota(db, current_user)
    if not has_quota:
        raise HTTPException(status_code=429, detail="Daily limit reached")
    
    try:
        # Load conversation if follow-up
        conversation_history = []
        previous_context = None
        
        if request.conversation_id:
            prompt = db.query(Prompt).filter(Prompt.id == request.conversation_id).first()
            if not prompt or prompt.user_id != current_user.id:
                raise HTTPException(status_code=404, detail="Conversation not found")
            
            previous_context = {
                "product": prompt.extracted_product,
                "industry": prompt.extracted_industry,
                "market": prompt.extracted_market,
                "research_goal": prompt.research_goal
            }
            conversation_history = _load_conversation_history(db, prompt.id)
        
        # Generate questions
        claude_service = ClaudeService()
        result = claude_service.generate_research_questions(
            user_input=request.user_input,
            conversation_history=conversation_history,
            previous_context=previous_context
        )
        
        # Save prompt
        if request.conversation_id:
            prompt = db.query(Prompt).filter(Prompt.id == request.conversation_id).first()
            prompt.conversation_stage = "follow_up"
            prompt.total_questions_asked += len(result['questions'])
            prompt.tokens_used += result['tokens_used']
        else:
            prompt = Prompt(
                user_id=current_user.id,
                prompt_text=request.user_input,
                extracted_product=result['extracted_context'].get('product', ''),
                extracted_industry=result['extracted_context'].get('industry', ''),
                extracted_market=result['extracted_context'].get('market', ''),
                research_goal=result['extracted_context'].get('research_goal', ''),
                conversation_stage="initial",
                total_questions_asked=len(result['questions']),
                tokens_used=result['tokens_used'],
                processing_time=result['processing_time']
            )
            db.add(prompt)
        
        db.flush()
        
        # Save questions
        question_objects = []
        for idx, q_data in enumerate(result['questions']):
            question = Question(
                prompt_id=prompt.id,
                question_text=q_data['question'],
                question_type=q_data.get('question_type', 'open_ended'),
                dimension=q_data.get('dimension', 'General'),
                priority=q_data.get('priority', 'medium'),
                reasoning=q_data.get('reasoning'),
                order_index=idx
            )
            db.add(question)
            question_objects.append(question)
        
        db.commit()
        
        for q in question_objects:
            db.refresh(q)
        
        print(f"\n✅ SUCCESS! Conversation: {prompt.id}\n")
        
        return ResearchQuestionResponse(
            conversation_id=prompt.id,
            extracted_context=ExtractedContext(**result['extracted_context']),
            questions=[ResearchQuestion(
                id=q.id,
                dimension=q.dimension,
                question=q.question_text,
                priority=q.priority,
                question_type=q.question_type.value,
                reasoning=q.reasoning,
                order_index=q.order_index,
                created_at=q.created_at
            ) for q in question_objects],
            follow_up_strategy=result['follow_up_strategy'],
            tokens_used=result['tokens_used'],
            processing_time=result['processing_time'],
            conversation_stage=prompt.conversation_stage
        )
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/respond", response_model=ResearchResponseSubmission)
async def submit_responses(
    request: ResearchResponseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit answers"""
    
    prompt = db.query(Prompt).filter(Prompt.id == request.conversation_id).first()
    if not prompt or prompt.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Not found")
    
    saved = 0
    for resp in request.responses:
        question = db.query(Question).filter(Question.id == resp.question_id).first()
        if question and question.prompt_id == request.conversation_id:
            user_response = UserResponse(
                prompt_id=request.conversation_id,
                question_id=resp.question_id,
                dimension=resp.dimension,
                response_text=resp.answer
            )
            db.add(user_response)
            saved += 1
    
    prompt.questions_answered = saved
    db.commit()
    
    return ResearchResponseSubmission(
        status="success",
        conversation_id=request.conversation_id,
        answers_saved=saved
    )


def _load_conversation_history(db: Session, prompt_id: int) -> List[Dict]:
    questions = db.query(Question).filter(Question.prompt_id == prompt_id).all()
    responses = db.query(UserResponse).filter(UserResponse.prompt_id == prompt_id).all()
    
    response_map = {str(r.question_id): r.response_text for r in responses}
    
    return [{
        "questions": [{"id": q.id, "dimension": q.dimension, "question": q.question_text} for q in questions],
        "user_responses": [{"question_id": qid, "answer": ans} for qid, ans in response_map.items()]
    }]