"""
API V1 Router Initialization.
"""

from fastapi import APIRouter
from backend.src.api.v1.auth import router as auth_router
from backend.src.api.v1.workflow import router as workflow_router
from backend.src.api.v1.scheduler import router as scheduler_router
from backend.src.api.v1.research import router as research_router
from backend.src.api.v1.search import router as search_router
from backend.src.api.v1.scraper import router as scraper_router
from backend.src.api.v1.cleaner import router as cleaner_router
from backend.src.api.v1.knowledge import router as knowledge_router
from backend.src.api.v1.fact_verification import router as fact_verification_router
from backend.src.api.v1.ai import router as ai_router
from backend.src.api.v1.caption import router as caption_router
from backend.src.api.v1.translation import router as translation_router
from backend.src.api.v1.image_prompt import router as image_prompt_router
from backend.src.api.v1.dashboard import router as dashboard_router
from backend.src.api.v1.publishing import router as publishing_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(workflow_router)
api_v1_router.include_router(scheduler_router)
api_v1_router.include_router(research_router)
api_v1_router.include_router(search_router)
api_v1_router.include_router(scraper_router)
api_v1_router.include_router(cleaner_router)
api_v1_router.include_router(knowledge_router)
api_v1_router.include_router(fact_verification_router)
api_v1_router.include_router(ai_router)
api_v1_router.include_router(caption_router)
api_v1_router.include_router(translation_router)
api_v1_router.include_router(image_prompt_router)
api_v1_router.include_router(dashboard_router)
api_v1_router.include_router(publishing_router)

__all__ = ["api_v1_router"]
