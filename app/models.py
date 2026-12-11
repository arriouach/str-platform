from decimal import Decimal
from datetime import datetime

from sqlalchemy import Numeric, String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base




class PropertyModel(Base):
    __tablename__ = "property"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    city: Mapped[str] = mapped_column(String(80))
    nightly_rate: Mapped[Decimal] = mapped_column(Numeric(10,2))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
