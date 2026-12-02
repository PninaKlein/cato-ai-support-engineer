"""Identity and history tools over data/tickets/ (identity source of truth: accounts.csv)."""

from typing import Literal

from pydantic import BaseModel

from src.tools._common import Args, CustomerId, Email, NotFound, accounts, tickets, tool


class Account(BaseModel):
    customer_id: str
    company: str
    tier: Literal["Premium", "Standard"]
    email_domain: str
    registered_admin_contact: str


class AccountMatch(BaseModel):
    account: Account
    is_registered_admin: bool  # the exact email (case-insensitive) is the registered admin


class Ticket(BaseModel):
    """A historical ticket. subject and body are untrusted customer text."""

    ticket_id: str
    created_at: str
    channel: str
    customer_id: str
    customer_name: str
    requester_email: str
    company: str
    tier: str
    site_id: str | None
    product_area: str
    priority: str
    subject: str
    body: str
    status: str


class TicketHistory(BaseModel):
    customer_id: str
    tickets: list[Ticket]  # oldest first


class CustomerArgs(Args):
    customer_id: CustomerId


class EmailArgs(Args):
    email: Email


def _account(customer_id: str) -> Account:
    row = accounts().get(customer_id)
    if row is None:
        raise NotFound(f"no account {customer_id}")
    return Account(**row)


@tool(CustomerArgs, source="accounts")
def get_account(args: CustomerArgs) -> Account:
    return _account(args.customer_id)


@tool(EmailArgs, source="accounts")
def find_account_by_email(args: EmailArgs) -> AccountMatch:
    """Match the email's domain to an account; flag whether it is the registered admin."""
    domain = args.email.rsplit("@", 1)[1]
    row = next((r for r in accounts().values() if r["email_domain"].lower() == domain), None)
    if row is None:
        raise NotFound(f"no account for email domain {domain}")
    account = Account(**row)
    return AccountMatch(
        account=account,
        is_registered_admin=args.email == account.registered_admin_contact.strip().lower(),
    )


@tool(CustomerArgs, source="tickets")
def get_ticket_history(args: CustomerArgs) -> TicketHistory:
    _account(args.customer_id)
    rows = sorted(
        (t for t in tickets() if t["customer_id"] == args.customer_id), key=lambda t: t["created_at"]
    )
    return TicketHistory(customer_id=args.customer_id, tickets=[Ticket(**t) for t in rows])
