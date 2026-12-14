from decimal import Decimal
from datetime import date, datetime

from sqlalchemy import Numeric, String, DateTime, func, CheckConstraint, Date, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import ExcludeConstraint

from .db import Base




class PropertyModel(Base):
    __tablename__ = "property"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    city: Mapped[str] = mapped_column(String(80))
    nightly_rate: Mapped[Decimal] = mapped_column(Numeric(10,2))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ReservationModel(Base):
    __tablename__ = "reservation"

    id: Mapped[int] = mapped_column(primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("property.id"))
    guest_name: Mapped[str] = mapped_column(String(120))
    check_in: Mapped[date] = mapped_column(Date)
    check_out: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="confirmed")
    createed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint("check_out > check_in", name="ck_reservation_dates"),
        ExcludeConstraint(
            ("property_id", "="),
            (text("daterange(check_in, check_out, '[)')"), "&&"),
            using="gist",
            where=text("status <> 'cancelled'"),
            name="no_overlap",
        ), 
    )
