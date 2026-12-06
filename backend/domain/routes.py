from fastapi import APIRouter

from domain.register_routes import router as registrations
from domain.routing_routes import router as routing
from domain.sample_routes import router as samples

router = APIRouter()
for module in (registrations,samples,routing):
    router.include_router(module)
