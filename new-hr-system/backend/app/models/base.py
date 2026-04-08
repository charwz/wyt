"""
Base model class for all SQLAlchemy models.
"""
from datetime import datetime
from typing import Any, Dict
from sqlalchemy import DateTime, Integer, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    """Base class for all models."""

    # Primary key for all models
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    def to_dict(self, exclude: set = None) -> Dict[str, Any]:
        """Convert model instance to dictionary."""
        exclude = exclude or set()
        result = {}
        for column in self.__table__.columns:
            if column.name not in exclude:
                value = getattr(self, column.name)
                result[column.name] = value
        return result

    def __repr__(self) -> str:
        """String representation of the model."""
        return f"<{self.__class__.__name__}(id={self.id})>"


# Event listeners for automatic timestamp updates
@event.listens_for(Base, "before_insert", propagate=True)
def before_insert_listener(mapper, connection, target):
    """Set timestamps before insert."""
    now = datetime.utcnow()
    if not hasattr(target, "created_at") or target.created_at is None:
        target.created_at = now
    if not hasattr(target, "updated_at") or target.updated_at is None:
        target.updated_at = now


@event.listens_for(Base, "before_update", propagate=True)
def before_update_listener(mapper, connection, target):
    """Update timestamp before update."""
    target.updated_at = datetime.utcnow()
