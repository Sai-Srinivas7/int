from typing import List, Optional
from pydantic import BaseModel, Field


class AgentSummary(BaseModel):
    agent_id: str
    name: str
    agency: str
    total_applications: int


class AgentListResponse(BaseModel):
    agents: List[AgentSummary]


class AgentInfo(BaseModel):
    agent_id: str
    name: str
    agency: str


class ActiveFilters(BaseModel):
    product: str
    date_range: str
    status: str
    search: str
    sort_by: str
    sort_dir: str


class SupportTicketOut(BaseModel):
    ticket_id: str
    application_id: str
    agent_id: str
    subject: str
    description: str
    status: str
    created_at: str


class ApplicationItem(BaseModel):
    application_id: str
    agent_id: str
    date: str  # YYYY-MM-DD
    expires_at: Optional[str] = None  # YYYY-MM-DD
    expires_in_days: Optional[int] = None
    expires_in_label: str
    is_expired: bool
    owner_insured: Optional[str] = None
    phone: Optional[str] = None
    product: str
    status: str
    term: Optional[str] = None
    coverage: Optional[str] = None
    premium: Optional[str] = None
    policy_number: Optional[str] = None
    current_ruw_status: Optional[str] = None
    can_resume: bool
    is_archived: bool


class ApplicationDetailResponse(ApplicationItem):
    support_tickets: List[SupportTicketOut] = Field(default_factory=list)


class ApplicationListResponse(BaseModel):
    agent: AgentInfo
    filters: ActiveFilters
    available_products: List[str]
    available_statuses: List[str]
    total_count: int
    filtered_count: int
    applications: List[ApplicationItem]


class CreateApplicationRequest(BaseModel):
    agent_id: str = Field(..., min_length=1)
    owner_insured: Optional[str] = None
    phone: Optional[str] = None
    product: str = Field(..., min_length=1)
    term: Optional[str] = None
    coverage: Optional[str] = None
    premium: Optional[str] = None
    validity_days: int = Field(default=30, ge=1, le=365)


class ArchiveApplicationRequest(BaseModel):
    archived: bool = True


class CreateSupportTicketRequest(BaseModel):
    agent_id: str = Field(..., min_length=1)
    subject: str = Field(..., min_length=2, max_length=200)
    description: str = Field(..., min_length=2, max_length=2000)
