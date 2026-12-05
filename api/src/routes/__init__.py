from fastapi import APIRouter

from .auth import router as auth_router
from .batches import router as batches_router
from .sections import router as sections_router
from .shirt_designs import router as shirt_designs_router
from .shirt_sizes import router as shirt_sizes_router
from .shirts import router as shirts_router
from .transactions import router as transactions_router


router = APIRouter(prefix="/api")
router.include_router(auth_router)
router.include_router(batches_router)
router.include_router(sections_router)
router.include_router(shirt_designs_router)
router.include_router(shirt_sizes_router)
router.include_router(shirts_router)
router.include_router(transactions_router)
