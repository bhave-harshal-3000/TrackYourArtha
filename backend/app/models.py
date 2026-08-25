import enum
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Enum as SQLEnum
from app.database import Base


class BillingCycle(str, enum.Enum):
    """Billing cycle options for subscriptions."""
    MONTHLY = "MONTHLY"
    YEARLY = "YEARLY"


class SubscriptionStatus(str, enum.Enum):
    """Status of a subscription."""
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"


class Subscription(Base):
    """
    ORM model for the subscriptions table.

    Stores all subscription data. No user_id for the MVP — can be added
    later with a migration when authentication is introduced.
    """
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    service_name = Column(String(100), nullable=False)
    cost = Column(Float, nullable=False)
    billing_cycle = Column(SQLEnum(BillingCycle), nullable=False)
    next_renewal_date = Column(Date, nullable=False)
    status = Column(SQLEnum(SubscriptionStatus), nullable=False, default=SubscriptionStatus.ACTIVE)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Subscription(id={self.id}, service='{self.service_name}', status='{self.status}')>"
