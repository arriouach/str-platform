from pydantic import BaseModel, ConfigDict, Field


class PropertyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    city: str = Field(min_length=1, max_length=80)
    nightly_rate: float = Field(gt=0)

class Property(PropertyCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)