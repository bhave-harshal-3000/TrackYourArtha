from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Subscription
from app.schemas import (
    SubscriptionCreate,
    SubscriptionUpdate,
    SubscriptionStatusUpdate,
    SubscriptionResponse,
    DashboardMetrics,
)
from app.services import enrich_subscription, get_dashboard_metrics

router = APIRouter()


# ──────────────────────────────────────────────
# Subscription CRUD
# ──────────────────────────────────────────────

@router.post("/subscriptions", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
def create_subscription(payload: SubscriptionCreate, db: Session = Depends(get_db)):
    """Add a new subscription."""
    subscription = Subscription(
        service_name=payload.service_name,
        cost=payload.cost,
        billing_cycle=payload.billing_cycle,
        next_renewal_date=payload.next_renewal_date,
    )
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    return enrich_subscription(subscription)


@router.get("/subscriptions", response_model=List[SubscriptionResponse])
def get_subscriptions(db: Session = Depends(get_db)):
    """List all subscriptions with computed fields."""
    subscriptions = db.query(Subscription).order_by(Subscription.next_renewal_date.asc()).all()
    return [enrich_subscription(sub) for sub in subscriptions]


@router.get("/subscriptions/{subscription_id}", response_model=SubscriptionResponse)
def get_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Get a single subscription by ID."""
    subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subscription with id {subscription_id} not found",
        )
    return enrich_subscription(subscription)


@router.put("/subscriptions/{subscription_id}", response_model=SubscriptionResponse)
def update_subscription(
    subscription_id: int,
    payload: SubscriptionUpdate,
    db: Session = Depends(get_db),
):
    """Update subscription details. Only provided fields are changed."""
    subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subscription with id {subscription_id} not found",
        )

    # Apply only the fields that were explicitly sent
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(subscription, field, value)

    subscription.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(subscription)
    return enrich_subscription(subscription)


@router.patch("/subscriptions/{subscription_id}/status", response_model=SubscriptionResponse)
def toggle_subscription_status(
    subscription_id: int,
    payload: SubscriptionStatusUpdate,
    db: Session = Depends(get_db),
):
    """Toggle a subscription between ACTIVE and PAUSED."""
    subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subscription with id {subscription_id} not found",
        )

    subscription.status = payload.status
    subscription.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(subscription)
    return enrich_subscription(subscription)


@router.delete("/subscriptions/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Delete a subscription permanently."""
    subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subscription with id {subscription_id} not found",
        )
    db.delete(subscription)
    db.commit()
    return None


# ──────────────────────────────────────────────
# Dashboard Metrics
# ──────────────────────────────────────────────

@router.get("/dashboard/metrics", response_model=DashboardMetrics)
def get_metrics(db: Session = Depends(get_db)):
    """
    Get aggregated dashboard metrics:
    - Monthly burn rate (ACTIVE only, yearly normalized to monthly)
    - Upcoming renewals count (within 7 days)
    - Total active / paused counts
    """
    subscriptions = db.query(Subscription).all()
    return get_dashboard_metrics(subscriptions)
