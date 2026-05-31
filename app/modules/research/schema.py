from pydantic import BaseModel


class CreateHotelSearchJob(BaseModel):
    destination: str
