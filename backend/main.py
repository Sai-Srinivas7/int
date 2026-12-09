import csv
import io
import random
import string
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import List, Optional, Tuple

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from database import (
    compute_expires_at,
    get_connection,
    get_reference_date,
    init_db,
    serialize_application,
)
from schemas import (
    ActiveFilters,
    AgentInfo,
    AgentListResponse,
    AgentSummary,
    ApplicationDetailResponse,
    ApplicationItem,
    ApplicationListResponse,
    ArchiveApplicationRequest,
    CreateApplicationRequest,
    CreateSupportTicketRequest,
    SupportTicketOut,
)

init_db()

app = FastAPI(
    title="Application Management Dashboard API",
    version="1.0.0",
    description="Agent-scoped Application Management API backed by SQLite.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def compute_date_cutoff(date_range: str) -> Optional[str]:
    ref = get_reference_date()
    normalized = (date_range or "All Dates").strip()
    if normalized == "All Dates":
        return None
    if normalized == "MTD":
        return date(ref.year, ref.month, 1).isoformat()
    if normalized == "QTD":
        quarter_start_month = ((ref.month - 1) // 3) * 3 + 1
        return date(ref.year, quarter_start_month, 1).isoformat()
    if normalized == "YTD":
        return date(ref.year, 1, 1).isoformat()
    if normalized == "Last 30 Days":
        return (ref - timedelta(days=30)).isoformat()
    return None


def query_agent_applications(
    agent_id: str,
    product: str,
    date_range: str,
    status: str,
    search: str,
    sort_by: str,
    sort_dir: str,
    include_archived: bool,
) -> Tuple[dict, List[dict], List[str], List[str], int]:
    conn = get_connection()
    try:
        agent_row = conn.execute(
            "SELECT agent_id, name, agency FROM agents WHERE agent_id = ?",
            (agent_id,),
        ).fetchone()
        if not agent_row:
            raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found")

        total_count = conn.execute(
            "SELECT COUNT(*) AS cnt FROM applications WHERE agent_id = ? AND is_archived = 0",
            (agent_id,),
        ).fetchone()["cnt"]

        product_rows = conn.execute(
            "SELECT DISTINCT product FROM applications WHERE agent_id = ? ORDER BY product ASC",
            (agent_id,),
        ).fetchall()
        available_products = [r["product"] for r in product_rows]

        status_rows = conn.execute(
            "SELECT DISTINCT status FROM applications WHERE agent_id = ? ORDER BY status ASC",
            (agent_id,),
        ).fetchall()
        available_statuses = [r["status"] for r in status_rows]
        for default_status in ("Quote Started", "In Progress", "Submitted", "Issued", "Archived"):
            if default_status not in available_statuses:
                available_statuses.append(default_status)

        clauses = ["agent_id = ?"]
        params: List = [agent_id]

        if product and product != "All Products":
            clauses.append("product = ?")
            params.append(product)

        cutoff = compute_date_cutoff(date_range)
        if cutoff:
            clauses.append("date >= ?")
            params.append(cutoff)

        if status and status != "All":
            clauses.append("status = ?")
            params.append(status)
        elif not include_archived:
            clauses.append("is_archived = 0")

        if search and search.strip():
            term = f"%{search.strip().lower()}%"
            clauses.append(
                "("
                "LOWER(COALESCE(owner_insured, '')) LIKE ? OR "
                "LOWER(application_id) LIKE ? OR "
                "LOWER(COALESCE(policy_number, '')) LIKE ? OR "
                "LOWER(COALESCE(phone, '')) LIKE ?"
                ")"
            )
            params.extend([term, term, term, term])

        sort_column = "application_id" if sort_by == "application_id" else "date"
        sort_direction = "ASC" if (sort_dir or "").lower() == "asc" else "DESC"

        sql = (
            f"SELECT * FROM applications WHERE {' AND '.join(clauses)} "
            f"ORDER BY {sort_column} {sort_direction}, application_id ASC"
        )
        rows = conn.execute(sql, params).fetchall()
        items = [serialize_application(r) for r in rows]

        return dict(agent_row), items, available_products, available_statuses, total_count
    finally:
        conn.close()


def generate_application_id(product: str) -> str:
    prefix_map = {
        "NewBridge Final Expense": "ARCF",
        "NewBridge Term": "ARCJ",
        "NewBridge Whole Life": "ARCW",
        "NewBridge IUL": "ARCI",
    }
    prefix = prefix_map.get(product, "ARCA")
    digits = f"26{random.randint(340, 399)}"
    letter = random.choice(string.ascii_lowercase + string.ascii_uppercase)
    tail = f"{random.randint(100, 999)}"
    return f"{prefix}{digits}{letter}{tail}"


@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/v1/agents", response_model=AgentListResponse)
def list_agents():
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT a.agent_id, a.name, a.agency,
                   COUNT(CASE WHEN app.is_archived = 0 THEN 1 END) AS total_applications
            FROM agents a
            LEFT JOIN applications app ON app.agent_id = a.agent_id
            GROUP BY a.agent_id, a.name, a.agency
            ORDER BY a.agent_id ASC
            """
        ).fetchall()
        return AgentListResponse(
            agents=[
                AgentSummary(
                    agent_id=r["agent_id"],
                    name=r["name"],
                    agency=r["agency"],
                    total_applications=r["total_applications"],
                )
                for r in rows
            ]
        )
    finally:
        conn.close()


@app.get("/api/v1/applications", response_model=ApplicationListResponse)
def list_applications(
    agent_id: str = Query(..., description="Agent ID to scope dashboard data"),
    product: str = Query("All Products"),
    date_range: str = Query("QTD"),
    status: str = Query("All"),
    search: str = Query(""),
    sort_by: str = Query("date"),
    sort_dir: str = Query("desc"),
    include_archived: bool = Query(False),
):
    agent, items, available_products, available_statuses, total_count = query_agent_applications(
        agent_id=agent_id,
        product=product,
        date_range=date_range,
        status=status,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
        include_archived=include_archived,
    )

    return ApplicationListResponse(
        agent=AgentInfo(**agent),
        filters=ActiveFilters(
            product=product,
            date_range=date_range,
            status=status,
            search=search,
            sort_by="application_id" if sort_by == "application_id" else "date",
            sort_dir="asc" if sort_dir.lower() == "asc" else "desc",
        ),
        available_products=available_products,
        available_statuses=available_statuses,
        total_count=total_count,
        filtered_count=len(items),
        applications=[ApplicationItem(**item) for item in items],
    )


@app.get("/api/v1/applications/export")
def export_applications_csv(
    agent_id: str = Query(...),
    product: str = Query("All Products"),
    date_range: str = Query("QTD"),
    status: str = Query("All"),
    search: str = Query(""),
    sort_by: str = Query("date"),
    sort_dir: str = Query("desc"),
    include_archived: bool = Query(False),
):
    _, items, _, _, _ = query_agent_applications(
        agent_id=agent_id,
        product=product,
        date_range=date_range,
        status=status,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
        include_archived=include_archived,
    )

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Application ID",
            "Agent ID",
            "Date",
            "Expires At",
            "Expires In",
            "Owner / Insured",
            "Phone",
            "Product",
            "Status",
            "Term",
            "Coverage",
            "Premium",
            "Policy #",
            "Current RUW Status",
        ]
    )
    for app_item in items:
        writer.writerow(
            [
                app_item["application_id"],
                app_item["agent_id"],
                app_item["date"],
                app_item["expires_at"] or "",
                app_item["expires_in_label"],
                app_item["owner_insured"] or "",
                app_item["phone"] or "",
                app_item["product"],
                app_item["status"],
                app_item["term"] or "",
                app_item["coverage"] or "",
                app_item["premium"] or "",
                app_item["policy_number"] or "",
                app_item["current_ruw_status"] or "",
            ]
        )

    buf.seek(0)
    filename = f"applications_{agent_id}.csv"
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/api/v1/applications/{application_id}", response_model=ApplicationDetailResponse)
def get_application_detail(
    application_id: str,
    agent_id: Optional[str] = Query(None),
):
    conn = get_connection()
    try:
        if agent_id:
            row = conn.execute(
                "SELECT * FROM applications WHERE application_id = ? AND agent_id = ?",
                (application_id, agent_id),
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT * FROM applications WHERE application_id = ?",
                (application_id,),
            ).fetchone()

        if not row:
            raise HTTPException(status_code=404, detail=f"Application '{application_id}' not found")

        tickets = conn.execute(
            "SELECT * FROM support_tickets WHERE application_id = ? ORDER BY created_at DESC",
            (application_id,),
        ).fetchall()

        data = serialize_application(row)
        data["support_tickets"] = [SupportTicketOut(**dict(t)) for t in tickets]
        return ApplicationDetailResponse(**data)
    finally:
        conn.close()


@app.post("/api/v1/applications", response_model=ApplicationItem, status_code=201)
def create_application(payload: CreateApplicationRequest):
    conn = get_connection()
    try:
        agent = conn.execute(
            "SELECT agent_id FROM agents WHERE agent_id = ?",
            (payload.agent_id,),
        ).fetchone()
        if not agent:
            raise HTTPException(status_code=404, detail=f"Agent '{payload.agent_id}' not found")

        app_id = generate_application_id(payload.product)
        while conn.execute(
            "SELECT 1 FROM applications WHERE application_id = ?", (app_id,)
        ).fetchone():
            app_id = generate_application_id(payload.product)

        created_on = get_reference_date()
        today_str = created_on.isoformat()
        expires_at_str = compute_expires_at(created_on, status="Quote Started", is_archived=False)
        conn.execute(
            """
            INSERT INTO applications (
                application_id, agent_id, date, expires_at, owner_insured, phone,
                product, status, previous_status, term, coverage, premium,
                policy_number, current_ruw_status, is_archived
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                app_id,
                payload.agent_id,
                today_str,
                expires_at_str,
                payload.owner_insured.strip() if payload.owner_insured and payload.owner_insured.strip() else None,
                payload.phone.strip() if payload.phone and payload.phone.strip() else None,
                payload.product.strip(),
                "Quote Started",
                None,
                payload.term.strip() if payload.term and payload.term.strip() else None,
                payload.coverage.strip() if payload.coverage and payload.coverage.strip() else None,
                payload.premium.strip() if payload.premium and payload.premium.strip() else None,
                None,
                None,
                0,
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM applications WHERE application_id = ?", (app_id,)
        ).fetchone()
        return ApplicationItem(**serialize_application(row))
    finally:
        conn.close()


@app.post("/api/v1/applications/{application_id}/resume", response_model=ApplicationItem)
def resume_application(
    application_id: str,
    agent_id: str = Query(...),
):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM applications WHERE application_id = ? AND agent_id = ?",
            (application_id, agent_id),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Application '{application_id}' not found for agent '{agent_id}'")

        serialized = serialize_application(row)
        if not serialized["can_resume"]:
            raise HTTPException(status_code=400, detail="Application cannot be resumed (expired, archived, or finalized)")

        new_status = "In Progress" if row["status"] == "Quote Started" else row["status"]
        conn.execute(
            "UPDATE applications SET status = ? WHERE application_id = ?",
            (new_status, application_id),
        )
        conn.commit()
        updated = conn.execute(
            "SELECT * FROM applications WHERE application_id = ?", (application_id,)
        ).fetchone()
        return ApplicationItem(**serialize_application(updated))
    finally:
        conn.close()


@app.patch("/api/v1/applications/{application_id}/archive", response_model=ApplicationItem)
def archive_application(
    application_id: str,
    payload: ArchiveApplicationRequest,
    agent_id: str = Query(...),
):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM applications WHERE application_id = ? AND agent_id = ?",
            (application_id, agent_id),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Application '{application_id}' not found for agent '{agent_id}'")

        if payload.archived:
            prev_status = row["previous_status"] or (row["status"] if row["status"] != "Archived" else "Quote Started")
            conn.execute(
                "UPDATE applications SET is_archived = 1, previous_status = ?, status = 'Archived' WHERE application_id = ?",
                (prev_status, application_id),
            )
        else:
            restored = row["previous_status"] or "Quote Started"
            restored_expires_at = compute_expires_at(
                date.fromisoformat(row["date"]), status=restored, is_archived=False
            )
            conn.execute(
                "UPDATE applications SET is_archived = 0, status = ?, expires_at = ? WHERE application_id = ?",
                (restored, restored_expires_at, application_id),
            )
        conn.commit()
        updated = conn.execute(
            "SELECT * FROM applications WHERE application_id = ?", (application_id,)
        ).fetchone()
        return ApplicationItem(**serialize_application(updated))
    finally:
        conn.close()


@app.post(
    "/api/v1/applications/{application_id}/support-tickets",
    response_model=SupportTicketOut,
    status_code=201,
)
def create_support_ticket(application_id: str, payload: CreateSupportTicketRequest):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM applications WHERE application_id = ? AND agent_id = ?",
            (application_id, payload.agent_id),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Application '{application_id}' not found for agent '{payload.agent_id}'")

        count = conn.execute("SELECT COUNT(*) AS cnt FROM support_tickets").fetchone()["cnt"]
        ticket_id = f"TKT-{1001 + count}"
        created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        conn.execute(
            """
            INSERT INTO support_tickets (ticket_id, application_id, agent_id, subject, description, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'Open', ?)
            """,
            (
                ticket_id,
                application_id,
                payload.agent_id,
                payload.subject.strip(),
                payload.description.strip(),
                created_at,
            ),
        )
        conn.commit()
        return SupportTicketOut(
            ticket_id=ticket_id,
            application_id=application_id,
            agent_id=payload.agent_id,
            subject=payload.subject.strip(),
            description=payload.description.strip(),
            status="Open",
            created_at=created_at,
        )
    finally:
        conn.close()


# Serve built React frontend in deployed/production mode
FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        target = FRONTEND_DIST / full_path
        if full_path and target.is_file():
            return FileResponse(str(target))
        return FileResponse(str(FRONTEND_DIST / "index.html"))
