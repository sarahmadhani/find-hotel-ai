from fastapi import APIRouter, status

from app.modules.research.schema import CreateHotelSearchJob
from app.modules.research.tasks import start_process_hotel_search

hotel_router = APIRouter(prefix="/hotels", tags=["hotels"])


@hotel_router.post("/", status_code=status.HTTP_202_ACCEPTED)
def create_hotel_search_job(payload: CreateHotelSearchJob):

    # Running in background!
    start_process_hotel_search.delay(payload.destination)  # type: ignore

    return {"message": "hotel search job in-process!"}
