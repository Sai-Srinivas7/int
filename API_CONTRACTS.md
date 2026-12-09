# Application Management Dashboard — API Contracts

**Base URL:** `/api/v1`  
**Content-Type:** `application/json`  
**Authentication:** None required (agent scope is driven via `agent_id`).

All application endpoints are scoped to an `agent_id`. Querying with a different `agent_id` returns only that agent's applications and metadata.

---

## 1. List Agents

Returns available mock agents so the dashboard (or caller) can inspect/switch agent IDs.

- **Endpoint:** `GET /api/v1/agents`
- **Response `200 OK`:**
```json
{
  "agents": [
    {
      "agent_id": "AGT-1001",
      "name": "Jordan Blake",
      "agency": "NewBridge Financial Group",
      "total_applications": 12
    }
  ]
}
```

---

## 2. List Applications for an Agent (with Filters & Sorting)

Fetches all matching applications for the specified `agent_id`. Pagination is intentionally omitted.

- **Endpoint:** `GET /api/v1/applications`
- **Query Parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `agent_id` | `string` | **Yes** | — | Agent identifier (e.g. `AGT-1001`, `AGT-1002`, `AGT-1003`) |
| `product` | `string` | No | `All Products` | Filter by product name (e.g. `NewBridge Final Expense`, `NewBridge Term`) |
| `date_range` | `string` | No | `QTD` | Date window filter: `All Dates`, `QTD`, `MTD`, `YTD`, `Last 30 Days` |
| `status` | `string` | No | `All` | Status filter: `All`, `Quote Started`, `In Progress`, `Submitted`, `Issued`, `Archived` |
| `search` | `string` | No | `""` | Case-insensitive match against `owner_insured`, `application_id`, `policy_number`, or `phone` |
| `sort_by` | `string` | No | `date` | Sort field: `date` or `application_id` |
| `sort_dir` | `string` | No | `desc` | Sort direction: `asc` or `desc` |
| `include_archived` | `boolean` | No | `false` | When `status=All`, archived records are excluded unless `include_archived=true` or `status=Archived` |

- **Response `200 OK`:**
```json
{
  "agent": {
    "agent_id": "AGT-1001",
    "name": "Jordan Blake",
    "agency": "NewBridge Financial Group"
  },
  "filters": {
    "product": "All Products",
    "date_range": "QTD",
    "status": "All",
    "search": "",
    "sort_by": "date",
    "sort_dir": "desc"
  },
  "available_products": [
    "NewBridge Final Expense",
    "NewBridge Term"
  ],
  "available_statuses": [
    "Quote Started",
    "In Progress",
    "Submitted",
    "Issued",
    "Archived"
  ],
  "total_count": 12,
  "filtered_count": 10,
  "applications": [
    {
      "application_id": "ARCJ26316e103",
      "agent_id": "AGT-1001",
      "date": "2026-11-17",
      "expires_at": "2026-12-18",
      "expires_in_days": 9,
      "expires_in_label": "9 days",
      "is_expired": false,
      "owner_insured": "Stanley Steamer",
      "phone": "555-014-8821",
      "product": "NewBridge Term",
      "status": "Quote Started",
      "term": "20 Year",
      "coverage": null,
      "premium": null,
      "policy_number": null,
      "current_ruw_status": null,
      "can_resume": true,
      "is_archived": false
    }
  ]
}
```
- **Error `404 Not Found`:** Returned if `agent_id` does not exist.
```json
{
  "detail": "Agent 'AGT-9999' not found"
}
```

---

## 3. Get Application Details

Fetches full details for a single application belonging to an agent.

- **Endpoint:** `GET /api/v1/applications/{application_id}`
- **Query Parameters:**
  - `agent_id` (`string`, optional): When supplied, validates that the application belongs to that agent.
- **Response `200 OK`:** Single `ApplicationItem` object plus `support_tickets` array.
- **Error `404 Not Found`:** If the application does not exist (or does not belong to `agent_id`).

---

## 4. Create Application (`+ New Application`)

Creates a new application tied to `agent_id`.

- **Endpoint:** `POST /api/v1/applications`
- **Request Body:**
```json
{
  "agent_id": "AGT-1001",
  "owner_insured": "Clara Vance",
  "phone": "555-019-2034",
  "product": "NewBridge Term",
  "term": "20 Year",
  "coverage": "$250,000",
  "premium": "$42/mo",
  "validity_days": 30
}
```
- **Response `201 Created`:** Returns the newly created `ApplicationItem` (with generated `application_id`, today's `date`, `expires_at = date + validity_days`, dynamically calculated `expires_in_days`, `status: "Quote Started"`, `can_resume: true`).
- **Error `404 Not Found`:** If `agent_id` does not exist.

---

## 5. Resume Application (`• Resume`)

Marks an active resumable application as resumed (`In Progress`) and refreshes its activity timestamp.

- **Endpoint:** `POST /api/v1/applications/{application_id}/resume`
- **Query Parameters:**
  - `agent_id` (`string`, required)
- **Response `200 OK`:** Returns the updated `ApplicationItem`.
- **Error `400 Bad Request`:** If the application is expired or archived.
- **Error `404 Not Found`:** If the application is not found for `agent_id`.

---

## 6. Archive / Unarchive Application (`Archive`)

Toggles or sets archive state for an application.

- **Endpoint:** `PATCH /api/v1/applications/{application_id}/archive`
- **Query Parameters:**
  - `agent_id` (`string`, required)
- **Request Body:**
```json
{
  "archived": true
}
```
- **Response `200 OK`:** Returns the updated `ApplicationItem` (`is_archived: true`, `status: "Archived"` when archived; restores previous status when unarchived).

---

## 7. Open Customer Support Ticket

Creates a support ticket associated with an application and agent.

- **Endpoint:** `POST /api/v1/applications/{application_id}/support-tickets`
- **Request Body:**
```json
{
  "agent_id": "AGT-1001",
  "subject": "Unable to verify applicant phone",
  "description": "Applicant requested callback verification."
}
```
- **Response `201 Created`:**
```json
{
  "ticket_id": "TKT-1001",
  "application_id": "ARCF26338g233",
  "agent_id": "AGT-1001",
  "subject": "Unable to verify applicant phone",
  "description": "Applicant requested callback verification.",
  "status": "Open",
  "created_at": "2026-12-09T14:05:00Z"
}
```

---

## 8. Export Filtered Applications (CSV)

Downloads the filtered application list for an agent as a CSV file.

- **Endpoint:** `GET /api/v1/applications/export`
- **Query Parameters:** Same filter/sort parameters as `GET /api/v1/applications`.
- **Response `200 OK`:** `text/csv` attachment (`applications_<agent_id>.csv`).

---

## 9. Health Check

- **Endpoint:** `GET /api/v1/health`
- **Response `200 OK`:**
```json
{
  "status": "ok"
}
```
