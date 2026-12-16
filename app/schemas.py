from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator, EmailStr


class PropertyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    city: str = Field(min_length=1, max_length=80)
    nightly_rate: float = Field(gt=0)

class Property(PropertyCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)



class ReservationCreate(BaseModel):
    property_id: int
    guest_name: str = Field(min_length=1, max_length=120)
    check_in: date
    check_out: date

    @model_validator(mode="after")
    def check_dates(self):
        if self.check_out <= self.check_in:
            raise ValueError("check_out must be after check_in")
        return self


class Reservation(ReservationCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str

class RegisterIn(BaseModel):
    company_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tenant_id: int
    email: EmailStr
    role: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"