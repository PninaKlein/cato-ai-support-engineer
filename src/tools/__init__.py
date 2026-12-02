"""Read-only typed data tools. Each returns a ToolResult and writes one trace row."""

from src.tools._common import ToolError, ToolResult, trace_context
from src.tools.accounts import find_account_by_email, get_account, get_ticket_history
from src.tools.telemetry import (
    get_bgp_status,
    get_client_diagnostics,
    get_events,
    get_ipsec_status,
    get_link_quality,
    get_site_status,
    list_sites,
)

__all__ = [
    "ToolError", "ToolResult", "trace_context",
    "get_account", "find_account_by_email", "get_ticket_history",
    "list_sites", "get_site_status", "get_link_quality", "get_events",
    "get_bgp_status", "get_ipsec_status", "get_client_diagnostics",
]
