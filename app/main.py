from typing import Literal
from fastapi import FastAPI, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from .db import get_session
from .schemas import PropertyCreate, Property
from .models import PropertyModel

app = FastAPI(title="STR Platform")
GREETINGS = {"en": "Hello", "ar": "مرحبا"}
PROPERTIES : dict[int, PropertyCreate] = {}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/hello/{name}")
async def hello(name: str, lang: Literal["en", "ar"] = "en"):
    sep = ", " if lang == "en" else "، "
    return {"message": f"{GREETINGS[lang]}{sep} {name}!"}

@app.post("/properties", response_model=Property, status_code=status.HTTP_201_CREATED)
async def create_property(payload: PropertyCreate,
                           session: AsyncSession = Depends(get_session)):
    prop = PropertyModel(**payload.model_dump())
    session.add(prop)
    await session.commit()
    await session.refresh(prop)
    return prop


@app.get("/properties", response_model=list[Property])
async def list_properties(session: AsyncSession = Depends(get_session)):
    result = await session.scalars(select(PropertyModel).order_by(PropertyModel.id))
    return result.all()

@app.get("/properties/{property_id}", response_model=Property)
async def get_property(property_id: int, session: AsyncSession = Depends(get_session)):
    prop = await session.get(PropertyModel, property_id)
    if prop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property Not Found")
    return prop

@app.delete("/properties/delete/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_property(property_id: int, session: AsyncSession = Depends(get_session)):
    prop = await session.get(PropertyModel, property_id)
    if prop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property Not Found")
    await session.delete(prop)
    await session.commit()
