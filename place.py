from datetime import date
from sqlalchemy import String, ForeignKey, Date, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Places(Base):
    __tablename__ = 'places'

    id: Mapped[int] = mapped_column(primary_key=True)
    trip_id: Mapped[int] = mapped_column(ForeignKey('trips.id'))
    name: Mapped[str] = mapped_column(String)
    type: Mapped[str] = mapped_column(String)
    address: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    visit_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    visited: Mapped[bool] = mapped_column(Boolean, default=False)

    trip: Mapped["Trips"] = relationship()