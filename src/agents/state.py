"""Graph state and the typed output of each ADR-003 agent."""

import operator
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from src.ingestion.chunk import Chunk
from src.retrieval import Hit

ProductArea = Literal[
    "connectivity", "cloud", "routing", "performance", "security", "egress",
    "remote_access", "identity", "billing", "incident", "design", "other",
]
Action = Literal["auto_resolve", "needs_info", "human_approval", "escalate_sev1", "escalate_human"]


class Message(BaseModel):
    role: Literal["customer", "agent"]
    text: str


class Identity(BaseModel):
    """Who is chatting, from accounts.csv. Deliberately has no registered admin contact (ADR-010)."""

    customer_id: str
    company: str
    tier: str
    is_registered_admin: bool


class Triage(BaseModel):
    product_area: ProductArea
    priority: Literal["P1", "P2", "P3", "P4"]
    site_id: str | None = Field(description="One of the customer's site ids, or null if unclear")
    needs_scoping: bool = Field(description="True if more details are needed before diagnosing")
    summary: str = Field(description="One sentence: what the customer needs")


class Evidence(BaseModel):
    tool: str
    source: str
    ok: bool
    data: dict | None = None
    error: str | None = None


class Diagnostics(BaseModel):
    evidence: list[Evidence] = []
    findings: list[str] = []  # rule-based facts from the telemetry; each one is also a KB search
    history: list[str] = []  # rule-based facts from the ticket history; not searched
    note: str | None = None  # why nothing was checked, if so


class Knowledge(BaseModel):
    status: Literal["ok", "below_threshold", "unavailable"]
    hits: list[Hit] = []
    excerpts: list[Chunk] = []  # hits plus nearby text, sent to resolution
    trimmed: int = 0  # excerpts dropped to fit the resolution prompt cap
    error: str | None = None


class ApprovalRequest(BaseModel):
    kind: Literal["credit", "mfa_reset", "verdict_override"]
    details: str = Field(description="What the reviewer needs: incident ids, event ids, scope")


class Resolution(BaseModel):
    reply: str = Field(description="The reply to the customer")
    action: Action
    citations: list[str] = Field(description="Source ids used, exactly as given in the context")
    approval: ApprovalRequest | None = Field(None, description="Only with action human_approval")


class Told(BaseModel):
    """What the customer has already been told in this conversation (ADR-013), kept across turns."""

    findings: list[str] = []
    tickets: list[str] = []  # earlier ticket ids already acknowledged
    root_cause: str | None = None
    citations: list[str] = []
    notices: list[str] = []  # fixed guardrail notices already sent in full (mfa_refusal, credit, security)
    internal_tickets: list[str] = []  # tickets opened because of a guardrail flag: never mentioned to the customer


class TurnState(BaseModel):
    conversation_id: str
    requester_email: str
    message: str
    turn: int = 0
    history: Annotated[list[Message], operator.add] = []
    errors: list[str] = []  # this turn only
    flags: list[str] = []  # guardrail_in findings, this turn only
    approval_id: str | None = None
    ticket_id: str | None = None
    site_id: str | None = None  # resolved site; kept across turns
    site_source: Literal["message", "previous_turn", "only_site"] | None = None
    product_area: str | None = None  # resolved area; kept across turns
    area_source: Literal["message", "previous_turn"] | None = None
    sites: list[dict] = []  # the account's sites (id, name, type), this turn
    told: Told = Told()  # kept across turns (ADR-013)
    identity: Identity | None = None
    triage: Triage | None = None
    diagnostics: Diagnostics | None = None
    knowledge: Knowledge | None = None
    resolution: Resolution | None = None


class SourceRef(BaseModel):
    """A source the agent was given this turn, for display (citations stay as ids in `citations`)."""

    url: str  # KB url, or the policy file path
    title: str
    sections: list[str]  # most relevant first


class TurnResult(BaseModel):
    conversation_id: str
    turn: int
    reply: str
    action: Action
    citations: list[str]
    customer_id: str | None
    tier: str | None
    errors: list[str]
    flags: list[str]
    approval_id: str | None
    ticket_id: str | None = None
    sources: dict[str, str] = {}  # cited id -> KB url or policy file, for this turn's excerpts
    refs: dict[str, SourceRef] = {}  # the same sources with title and sections, for the UI
    diagnostics: Diagnostics | None = None
