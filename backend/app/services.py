from datetime import date
from typing import List

from app.models import Subscription, BillingCycle, SubscriptionStatus
from app.schemas import DashboardMetrics

# Threshold in days — subscriptions renewing within this window are flagged
RENEWAL_SOON_THRESHOLD = 7


def calculate_monthly_cost(subscription: Subscription) -> float:
    """
    Normalize a subscription's cost to a monthly value.

    - MONTHLY → cost as-is
    - YEARLY  → cost / 12

    Returns the value rounded to 2 decimal places.
    """
    if subscription.billing_cycle == BillingCycle.MONTHLY:
        return round(subscription.cost, 2)
    elif subscription.billing_cycle == BillingCycle.YEARLY:
        return round(subscription.cost / 12, 2)
    return 0.0


def calculate_days_until_renewal(next_renewal_date: date) -> int:
    """
    Calculate the number of days from today until the next renewal date.
    Returns a negative number if the renewal date has passed.
    """
    return (next_renewal_date - date.today()).days


def is_renewing_soon(next_renewal_date: date, threshold: int = RENEWAL_SOON_THRESHOLD) -> bool:
    """
    Check if a subscription is renewing soon.
    Returns True if the renewal date is within the threshold (inclusive)
    and is not in the past.
    """
    days = calculate_days_until_renewal(next_renewal_date)
    return 0 <= days <= threshold


def calculate_monthly_burn_rate(subscriptions: List[Subscription]) -> float:
    """
    Calculate the total monthly burn rate across all ACTIVE subscriptions.

    PAUSED subscriptions are excluded.
    Yearly costs are normalized to monthly (cost / 12).

    Returns the total rounded to 2 decimal places.
    """
    total = 0.0
    for sub in subscriptions:
        if sub.status == SubscriptionStatus.ACTIVE:
            total += calculate_monthly_cost(sub)
    return round(total, 2)


def count_upcoming_renewals(subscriptions: List[Subscription]) -> int:
    """
    Count how many ACTIVE subscriptions have renewal dates within the
    RENEWAL_SOON_THRESHOLD window.
    """
    count = 0
    for sub in subscriptions:
        if sub.status == SubscriptionStatus.ACTIVE and is_renewing_soon(sub.next_renewal_date):
            count += 1
    return count


def get_dashboard_metrics(subscriptions: List[Subscription]) -> DashboardMetrics:
    """
    Compute all dashboard metrics from the full list of subscriptions.

    Returns:
        DashboardMetrics with burn rate, upcoming renewal count,
        and active/paused totals.
    """
    active_count = sum(1 for s in subscriptions if s.status == SubscriptionStatus.ACTIVE)
    paused_count = sum(1 for s in subscriptions if s.status == SubscriptionStatus.PAUSED)

    return DashboardMetrics(
        monthly_burn_rate=calculate_monthly_burn_rate(subscriptions),
        upcoming_renewals_count=count_upcoming_renewals(subscriptions),
        total_active=active_count,
        total_paused=paused_count,
    )


def enrich_subscription(subscription: Subscription) -> dict:
    """
    Take a raw Subscription ORM object and return a dict with
    all computed fields attached (days_until_renewal, is_renewing_soon, monthly_cost).

    This is used to build the SubscriptionResponse.
    """
    days = calculate_days_until_renewal(subscription.next_renewal_date)
    return {
        "id": subscription.id,
        "service_name": subscription.service_name,
        "cost": subscription.cost,
        "billing_cycle": subscription.billing_cycle,
        "next_renewal_date": subscription.next_renewal_date,
        "status": subscription.status,
        "created_at": subscription.created_at,
        "updated_at": subscription.updated_at,
        "days_until_renewal": days,
        "is_renewing_soon": is_renewing_soon(subscription.next_renewal_date),
        "monthly_cost": calculate_monthly_cost(subscription),
    }
