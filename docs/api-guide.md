# TrackYourArtha — Backend API Guide

## Renewal Tracking & Alerts

Subscriptions renewing within **7 days** are automatically flagged.

Every subscription response includes computed fields:

| Field | Type | Description |
|---|---|---|
| `days_until_renewal` | `int` | Days left until next renewal (negative = overdue) |
| `is_renewing_soon` | `bool` | `true` if renewal is within 7 days |
| `monthly_cost` | `float` | Cost normalized to monthly (yearly ÷ 12) |

### Dashboard Metrics Endpoint

```
GET /api/dashboard/metrics
```

Returns:

```json
{
  "monthly_burn_rate": 1499.50,
  "upcoming_renewals_count": 2,
  "total_active": 5,
  "total_paused": 1
}
```

- **`monthly_burn_rate`** — Sum of monthly-normalized costs for all ACTIVE subscriptions
- **`upcoming_renewals_count`** — Count of ACTIVE subs renewing within 7 days
- **`total_active`** / **`total_paused`** — Status breakdown

---

## Renewal Timeline

Subscriptions are ordered by `next_renewal_date ASC` when fetched via `GET /api/subscriptions`, giving a natural renewal timeline view.

---

## Pause & Resume Functionality

Toggle a subscription between `ACTIVE` and `PAUSED`:

```
PATCH /api/subscriptions/{id}/status
```

Request body:

```json
{ "status": "PAUSED" }
```

or to resume:

```json
{ "status": "ACTIVE" }
```

**Effects of PAUSED status:**
- Excluded from `monthly_burn_rate` calculation
- Excluded from `upcoming_renewals_count`
- `is_renewing_soon` still computed but not counted in dashboard

---

## Subscription Validation Rules

- `service_name` → 1–100 characters, whitespace stripped
- `cost` → must be `> 0`
- `next_renewal_date` → must be today or a future date
- `billing_cycle` → `MONTHLY` or `YEARLY`
