from fastapi import APIRouter

from app.api.v1.endpoints import auth, companion, friction, hackathon, health, roles, student, syllabus

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(student.router)
api_router.include_router(syllabus.router)
api_router.include_router(friction.router)
api_router.include_router(companion.router)
api_router.include_router(roles.router)
api_router.include_router(hackathon.router)
