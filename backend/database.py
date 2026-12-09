import os
import sqlite3
from pathlib import Path
from typing import Dict, List, Tuple

DB_PATH = Path(os.getenv("DB_PATH", str(Path(__file__).resolve().parent / "applications.db")))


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

# Columns:
# (application_id, agent_id, date, expires_in_days, owner_insured, phone, product,
#  status, previous_status, term, coverage, premium, policy_number, current_ruw_status, is_archived)
SEED_APPLICATIONS: List[Tuple] = [
    # --- Agent AGT-1001 (matches reference screenshots in QTD view) ---
    ("ARCF26338g233", "AGT-1001", "2026-12-04", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26328F479", "AGT-1001", "2026-11-24", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26328F487", "AGT-1001", "2026-11-24", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26321w881", "AGT-1001", "2026-11-17", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCJ26316e103", "AGT-1001", "2026-11-17", 9, "Stanley Steamer", "555-014-8821", "NewBridge Term", "Quote Started", None, "20 Year", None, None, None, None, 0),
    ("ARCF26319m679", "AGT-1001", "2026-11-16", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26303x127", "AGT-1001", "2026-10-30", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26303x129", "AGT-1001", "2026-10-30", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26303x131", "AGT-1001", "2026-10-30", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCF26303x133", "AGT-1001", "2026-10-30", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    # Earlier 2026 rows for AGT-1001 (visible under YTD / All Dates)
    ("ARCJ26241k904", "AGT-1001", "2026-08-29", 18, "Martha Alvarez", "555-019-4410", "NewBridge Term", "Submitted", None, "20 Year", "$250,000", "$48/mo", "NB-740219", "Underwriting Review", 0),
    ("ARCF26188p312", "AGT-1001", "2026-07-06", None, "Arthur Pendelton", "555-012-7732", "NewBridge Final Expense", "Issued", None, "Whole Life", "$20,000", "$62/mo", "NB-718904", "Approved Standard", 0),

    # --- Agent AGT-1002 (Elena Rostova - distinct book of business) ---
    ("ARCJ26341m510", "AGT-1002", "2026-12-07", 24, "Marcus Vance", "555-018-3201", "NewBridge Term", "Quote Started", None, "30 Year", "$500,000", "$64/mo", None, "Pending Disclosures", 0),
    ("ARCF26336t822", "AGT-1002", "2026-12-02", 14, "Priya Nair", "555-016-9045", "NewBridge Final Expense", "In Progress", None, "Whole Life", "$25,000", "$51/mo", None, "Rx Check Clear", 0),
    ("ARCJ26329b118", "AGT-1002", "2026-11-25", None, "Derek Holloway", "555-011-5520", "NewBridge Term", "Submitted", None, "20 Year", "$350,000", "$46/mo", "NB-884120", "MIB / MVR Review", 0),
    ("ARCW26320d409", "AGT-1002", "2026-11-16", None, "Hannah Kim", "555-017-6612", "NewBridge Whole Life", "Issued", None, "Whole Life", "$100,000", "$118/mo", "NB-884215", "Approved Preferred", 0),
    ("ARCF26311c205", "AGT-1002", "2026-11-07", 0, "Gerald Finch", "555-013-8890", "NewBridge Final Expense", "Quote Started", None, None, "$15,000", "$44/mo", None, None, 0),
    ("ARCJ26305n774", "AGT-1002", "2026-11-01", 6, "Sofia Delgado", "555-015-2104", "NewBridge Term", "In Progress", None, "15 Year", "$200,000", "$34/mo", None, "Awaiting E-Sign", 0),
    ("ARCF26260r301", "AGT-1002", "2026-09-17", None, "Bernard Shaw", "555-014-0092", "NewBridge Final Expense", "Issued", None, "Whole Life", "$30,000", "$79/mo", "NB-861044", "Approved Standard", 0),
    ("ARCJ26212v618", "AGT-1002", "2026-07-31", 0, "Lydia Chen", "555-019-7823", "NewBridge Term", "Archived", "Quote Started", "20 Year", "$400,000", "$55/mo", None, None, 1),

    # --- Agent AGT-1003 (Devon Brooks - distinct book of business) ---
    ("ARCI26342z901", "AGT-1003", "2026-12-08", 27, "Evelyn Carter", "555-010-4411", "NewBridge IUL", "Quote Started", None, "Indexed UL", "$300,000", "$185/mo", None, "Illustration Ready", 0),
    ("ARCJ26334q112", "AGT-1003", "2026-11-30", 12, "Omar Farooq", "555-012-3319", "NewBridge Term", "In Progress", None, "20 Year", "$750,000", "$88/mo", None, "APS Requested", 0),
    ("ARCF26325h640", "AGT-1003", "2026-11-21", None, "Grace Lin", "555-018-9940", "NewBridge Final Expense", "Issued", None, "Whole Life", "$20,000", "$49/mo", "NB-902311", "Approved Standard", 0),
    ("ARCF26314k508", "AGT-1003", "2026-11-10", 0, None, None, "NewBridge Final Expense", "Quote Started", None, None, None, None, None, None, 0),
    ("ARCJ26308w219", "AGT-1003", "2026-11-04", None, "Victor Morales", "555-016-1277", "NewBridge Term", "Submitted", None, "10 Year", "$250,000", "$31/mo", "NB-901874", "Instant Decision", 0),
    ("ARCI26245a788", "AGT-1003", "2026-09-02", None, "Nadia Okafor", "555-017-8432", "NewBridge IUL", "Issued", None, "Indexed UL", "$500,000", "$240/mo", "NB-893005", "Approved Preferred", 0),
]


def init_db() -> None:
    conn = get_connection()
    try:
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
                expires_in_days INTEGER,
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

        # Seed only if agents table is empty
        existing = conn.execute("SELECT COUNT(*) AS cnt FROM agents").fetchone()["cnt"]
        if existing == 0:
            conn.executemany(
                "INSERT INTO agents (agent_id, name, agency) VALUES (?, ?, ?)",
                SEED_AGENTS,
            )
            conn.executemany(
                """
                INSERT INTO applications (
                    application_id, agent_id, date, expires_in_days, owner_insured, phone,
                    product, status, previous_status, term, coverage, premium,
                    policy_number, current_ruw_status, is_archived
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                SEED_APPLICATIONS,
            )
        conn.commit()
    finally:
        conn.close()


def serialize_application(row: sqlite3.Row) -> Dict:
    expires_in_days = row["expires_in_days"]
    is_archived = bool(row["is_archived"])
    status = row["status"]

    if expires_in_days is None:
        is_expired = False
        expires_in_label = "—"
    elif expires_in_days <= 0:
        is_expired = True
        expires_in_label = "Expired"
    else:
        is_expired = False
        unit = "day" if expires_in_days == 1 else "days"
        expires_in_label = f"{expires_in_days} {unit}"

    can_resume = (
        not is_archived
        and not is_expired
        and expires_in_days is not None
        and expires_in_days > 0
        and status in ("Quote Started", "In Progress")
    )

    return {
        "application_id": row["application_id"],
        "agent_id": row["agent_id"],
        "date": row["date"],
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
