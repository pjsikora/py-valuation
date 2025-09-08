# import datetime
# # import utcnow as utcnow
# from sqlmodel import Field, Session, SQLModel, create_engine, select, TIMESTAMP

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import UUID
from uuid import uuid4
from datetime import datetime
from helpers.db import Base


class Estimation(Base):
    __tablename__ = "estimations"
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4()
    )
    name: Mapped[str] = mapped_column(nullable=True)
    description: Mapped[str] = mapped_column(nullable=True)
    min_value: Mapped[int] = mapped_column(nullable=True)
    max_value: Mapped[int] = mapped_column(nullable=True)
    image_url: Mapped[str] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now())

    def __str__(self):
        return f"<Estimation {self.created_at}>"
