from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from app.models import BillingCycle, SubscriptionStatus


# ──────────────────────────────────────────────
# Request Schemas
# ──────────────────────────────────────────────

class SubscriptionCreate(BaseModel):
    """Schema for creating a new subscription."""

    service_name: str = Field(..., min_length=1, max_length=100, description="Name of the service")
    cost: float = Field(..., gt=0, description="Subscription cost (must be positive)")
    billing_cycle: BillingCycle = Field(..., description="MONTHLY or YEARLY")
    next_renewal_date: date = Field(..., description="Next renewal date")

    @field_validator("service_name")
    @classmethod
    def strip_service_name(cls, v: str) -> str:
        """Strip whitespace from service name."""
        return v.strip()

    @field_validator("next_renewal_date")
    @classmethod
    def validate_renewal_date(cls, v: date) -> date:
        """Ensure renewal date is today or in the future."""
        if v < date.today():
            raise ValueError("Next renewal date cannot be in the past")
        return v


class SubscriptionUpdate(BaseModel):
    """Schema for updating subscription details. All fields optional."""

    service_name: Optional[str] = Field(None, min_length=1, max_length=100)
    cost: Optional[float] = Field(None, gt=0)
    billing_cycle: Optional[BillingCycle] = None
    next_renewal_date: Optional[date] = None

    @field_validator("service_name")
    @classmethod
    def strip_service_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return v.strip()
        return v

    @field_validator("next_renewal_date")
    @classmethod
    def validate_renewal_date(cls, v: Optional[date]) -> Optional[date]:
        if v is not None and v < date.today():
            raise ValueError("Next renewal date cannot be in the past")
        return v


class SubscriptionStatusUpdate(BaseModel):
    """Schema for toggling subscription status."""

    status: SubscriptionStatus = Field(..., description="ACTIVE or PAUSED")


# ──────────────────────────────────────────────
# Response Schemas
# ──────────────────────────────────────────────

class SubscriptionResponse(BaseModel):
    """Full subscription response with computed fields."""

    id: int
    service_name: str
    cost: float
    billing_cycle: BillingCycle
    next_renewal_date: date
    status: SubscriptionStatus
    created_at: datetime
    updated_at: datetime

    # Computed by the backend service layer
    days_until_renewal: int
    is_renewing_soon: bool
    monthly_cost: float

    model_config = {"from_attributes": True}


class DashboardMetrics(BaseModel):
    """Aggregated dashboard metrics."""

    monthly_burn_rate: float = Field(..., description="Total monthly cost of all ACTIVE subscriptions")
    upcoming_renewals_count: int = Field(..., description="Number of subscriptions renewing within 7 days")
    total_active: int = Field(..., description="Count of ACTIVE subscriptions")
    total_paused: int = Field(..., description="Count of PAUSED subscriptions")
