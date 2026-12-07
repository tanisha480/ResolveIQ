
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


# Supported ticket submission channels
class TicketChannel(str, Enum):
    WEBSITE = "website"
    EMAIL = "email"
    MOBILE_APP = "mobile_app"


# Information received from the customer
class TicketCreate(BaseModel):

    customer_message: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="Customer's support request"
    )

    customer_id: str | None = Field(
        default=None,
        max_length=100
    )

    channel: TicketChannel = TicketChannel.WEBSITE


# Ticket information returned by ResolveIQ
class TicketResponse(BaseModel):

    ticket_id: UUID = Field(default_factory=uuid4)

    customer_message: str

    customer_id: str | None = None

    channel: TicketChannel

    status: str = "received"

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    # AI-generated predictions
    category: str = "unclassified"

    sentiment: str = "unknown"

    priority: str = "unknown"

    confidence: dict[str, float] = Field(
        default_factory=dict
    )
