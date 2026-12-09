import os
import sqlite3
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

DB_PATH = Path(os.getenv("DB_PATH", str(Path(__file__).resolve().parent / "applications.db")))

# Reference date anchored to 2026-12-09 when system date is before Dec 2026
# so the seeded Q4 2026 mock dataset stays consistent; on/after 2026-12-09 uses real today().
MOCK_ANCHOR_DATE = date(2026, 12, 9)

# Flat expiration window (days from application date) for all open quotes
FLAT_EXPIRY_DAYS = 30
OPEN_QUOTE_STATUSES = ("Quote Started", "In Progress")

# Bump to re-seed cleanly when mock schema/rules change
SCHEMA_VERSION = 2


def get_reference_date() -> date:
    today = date.today()
    if today < MOCK_ANCHOR_DATE:
        return MOCK_ANCHOR_DATE
    return today


def compute_expires_at(created_on: date, status: str = "Quote Started", is_archived: bool = False) -> Optional[str]:
    if is_archived or status not in OPEN_QUOTE_STATUSES:
        return None
    return (created_on + timedelta(days=FLAT_EXPIRY_DAYS)).isoformat()


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


SEED_AGENTS: List[Tuple[str, str, str]] = [
    ("AGT-1001", "Jordan Blake", "NewBridge Financial Group"),
    ("AGT-1002", "Elena Rostova", "Apex Mutual Advisors"),
    ("AGT-1003", "Devon Brooks", "Meridian Shield Partners"),
]

# Base seed tuples without hardcoded expires_at; expires_at is derived consistently as date + 30 days
# for open quotes (Quote Started / In Progress) and NULL for Submitted / Issued / Archived.
# (application_id, agent_id, date, owner_insured, phone, product,
#  status, previous_status, term, coverage, premium, policy_number, current_ruw_status, is_archived)
_RAW_SEED_APPLICATIONS: List[Tuple] = [
    # --- Agent AGT-1001 (Jordan Blake) ---
    ("ARCF26338g233", "AGT-1001", "2026-12-04", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26328F479", "AGT-1001", "2026-11-24", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26328F487", "AGT-1001", "2026-11-24", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26321w881", "AGT-1001", "2026-11-17", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCJ26316e103", "AGT-1001", "2026-11-17", "Stanley Steamer", "555-014-8821", "NewBridge Term", "Quote Started", None, "20 Year", None, None, None, None, 0),
    ("ARCF26319m679", "AGT-1001", "2026-11-16", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26303x127", "AGT-1001", "2026-10-30", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26303x129", "AGT-1001", "2026-10-30", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26303x131", "AGT-1001", "2026-10-30", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26303x133", "AGT-1001", "2026-10-30", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCJ26241k904", "AGT-1001", "2026-08-29", "Martha Alvarez", "555-019-4410", "NewBridge Term", "Submitted", None, "20 Year", "$250,000", "$48/mo", "NB-740219", "Underwriting Review", 0),
    ("ARCF26188p312", "AGT-1001", "2026-07-06", "Arthur Pendelton", "555-012-7732", "NewBridge Final Expense", "Issued", None, "Whole Life", "$20,000", "$62/mo", "NB-718904", "Approved Standard", 0),

    # --- Agent AGT-1002 (Elena Rostova) ---
    ("ARCJ26341m510", "AGT-1002", "2026-12-07", "Marcus Vance", "555-018-3201", "NewBridge Term", "Quote Started", None, "30 Year", "$500,000", "$64/mo", None, "Pending Disclosures", 0),
    ("ARCF26336t822", "AGT-1002", "2026-12-02", "Priya Nair", "555-016-9045", "NewBridge Final Expense", "In Progress", None, "Whole Life", "$25,000", "$51/mo", None, "Rx Check Clear", 0),
    ("ARCJ26329b118", "AGT-1002", "2026-11-25", "Derek Holloway", "555-011-5520", "NewBridge Term", "Submitted", None, "20 Year", "$350,000", "$46/mo", "NB-884120", "MIB / MVR Review", 0),
    ("ARCW26320d409", "AGT-1002", "2026-11-16", "Hannah Kim", "555-017-6612", "NewBridge Whole Life", "Issued", None, "Whole Life", "$100,000", "$118/mo", "NB-884215", "Approved Preferred", 0),
    ("ARCF26311c205", "AGT-1002", "2026-11-07", "Gerald Finch", "555-013-8890", "NewBridge Final Expense", "Quote Started", None, None, "$15,000", "$44/mo", None, None, 0),
    ("ARCJ26305n774", "AGT-1002", "2026-11-01", "Sofia Delgado", "555-015-2104", "NewBridge Term", "In Progress", None, "15 Year", "$200,000", "$34/mo", None, "Awaiting E-Sign", 0),
    ("ARCF26260r301", "AGT-1002", "2026-09-17", "Bernard Shaw", "555-014-0092", "NewBridge Final Expense", "Issued", None, "Whole Life", "$30,000", "$79/mo", "NB-861044", "Approved Standard", 0),
    ("ARCJ26212v618", "AGT-1002", "2026-07-31", "Lydia Chen", "555-019-7823", "NewBridge Term", "Archived", "Quote Started", "20 Year", "$400,000", "$55/mo", None, None, 1),

    # --- Agent AGT-1003 (Devon Brooks) ---
    ("ARCI26342z901", "AGT-1003", "2026-12-08", "Evelyn Carter", "555-010-4411", "NewBridge IUL", "Quote Started", None, "Indexed UL", "$300,000", "$185/mo", None, "Illustration Ready", 0),
    ("ARCJ26334q112", "AGT-1003", "2026-11-30", "Omar Farooq", "555-012-3319", "NewBridge Term", "In Progress", None, "20 Year", "$750,000", "$88/mo", None, "APS Requested", 0),
    ("ARCF26325h640", "AGT-1003", "2026-11-21", "Grace Lin", "555-018-9940", "NewBridge Final Expense", "Issued", None, "Whole Life", "$20,000", "$49/mo", "NB-902311", "Approved Standard", 0),
    ("ARCF26314k508", "AGT-1003", "2026-11-10", None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCJ26308w219", "AGT-1003", "2026-11-04", "Victor Morales", "555-016-1277", "NewBridge Term", "Submitted", None, "10 Year", "$250,000", "$31/mo", "NB-901874", "Instant Decision", 0),
    ("ARCI26245a788", "AGT-1003", "2026-09-02", "Nadia Okafor", "555-017-8432", "NewBridge IUL", "Issued", None, "Indexed UL", "$500,000", "$240/mo", "NB-893005", "Approved Preferred", 0),
]


def _build_seed_applications() -> List[Tuple]:
    rows = []
    for item in _RAW_SEED_APPLICATIONS:
        (
            app_id, agent_id, app_date, owner, phone, product,
            status, prev_status, term, coverage, premium,
            policy_num, ruw_status, is_archived,
        ) = item
        expires_at = compute_expires_at(
            date.fromisoformat(app_date),
            status=status,
            is_archived=bool(is_archived),
        )
        rows.append(
            (
                app_id, agent_id, app_date, expires_at, owner, phone, product,
                status, prev_status, term, coverage, premium,
                policy_num, ruw_status, is_archived,
            )
        )
    return rows


def init_db() -> None:
    conn = get_connection()
    try:
        current_version = conn.execute("PRAGMA user_version").fetchone()[0]
        if current_version < SCHEMA_VERSION:
            conn.executescript(
                """
                DROP TABLE IF EXISTS support_tickets;
                DROP TABLE IF EXISTS applications;
                DROP TABLE IF EXISTS agents;
                """
            )

        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS agents (
                agent_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                agency TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS applications (
                application_id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                date TEXT NOT NULL,
                expires_at TEXT,
                owner_insured TEXT,
                phone TEXT,
                product TEXT NOT NULL,
                status TEXT NOT NULL,
                previous_status TEXT,
                term TEXT,
                coverage TEXT,
                premium TEXT,
                policy_number TEXT,
                current_ruw_status TEXT,
                is_archived INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (agent_id) REFERENCES agents(agent_id)
            );

            CREATE INDEX IF NOT EXISTS idx_applications_agent_id ON applications(agent_id);
            CREATE INDEX IF NOT EXISTS idx_applications_date ON applications(date);

            CREATE TABLE IF NOT EXISTS support_tickets (
                ticket_id TEXT PRIMARY KEY,
                application_id TEXT NOT NULL,
                agent_id TEXT NOT NULL,
                subject TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open',
                created_at TEXT NOT NULL,
                FOREIGN KEY (application_id) REFERENCES applications(application_id),
                FOREIGN KEY (agent_id) REFERENCES agents(agent_id)
            );
            """
        )

        existing = conn.execute("SELECT COUNT(*) AS cnt FROM agents").fetchone()["cnt"]
        if existing == 0:
            conn.executemany(
                "INSERT INTO agents (agent_id, name, agency) VALUES (?, ?, ?)",
                SEED_AGENTS,
            )
            conn.executemany(
                """
                INSERT INTO applications (
                    application_id, agent_id, date, expires_at, owner_insured, phone,
                    product, status, previous_status, term, coverage, premium,
                    policy_number, current_ruw_status, is_archived
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                _build_seed_applications(),
            )

        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
        conn.commit()
    finally:
        conn.close()


def serialize_application(row: sqlite3.Row) -> Dict:
    is_archived = bool(row["is_archived"])
    status = row["status"]
    expires_at_str = row["expires_at"] if (not is_archived and status in OPEN_QUOTE_STATUSES) else None

    if not expires_at_str:
        expires_in_days = None
        is_expired = False
        expires_in_label = "—"
    else:
        exp_date = date.fromisoformat(expires_at_str)
        delta_days = (exp_date - get_reference_date()).days
        if delta_days <= 0:
            expires_in_days = 0
            is_expired = True
            expires_in_label = "Expired"
        else:
            expires_in_days = delta_days
            is_expired = False
            unit = "day" if delta_days == 1 else "days"
            expires_in_label = f"{delta_days} {unit}"

    can_resume = (
        not is_archived
        and not is_expired
        and expires_in_days is not None
        and expires_in_days > 0
        and status in OPEN_QUOTE_STATUSES
    )

    return {
        "application_id": row["application_id"],
        "agent_id": row["agent_id"],
        "date": row["date"],
        "expires_at": expires_at_str,
        "expires_in_days": expires_in_days,
        "expires_in_label": expires_in_label,
        "is_expired": is_expired,
        "owner_insured": row["owner_insured"],
        "phone": row["phone"],
        "product": row["product"],
        "status": status,
        "term": row["term"],
        "coverage": row["coverage"],
        "premium": row["premium"],
        "policy_number": row["policy_number"],
        "current_ruw_status": row["current_ruw_status"],
        "can_resume": can_resume,
        "is_archived": is_archived,
    }
