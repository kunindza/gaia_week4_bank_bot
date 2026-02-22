from __future__ import annotations
from typing import Literal, List
from pydantic import BaseModel, Field

TransferType = Literal["local", "international", "sepa"]
Plan = Literal["standard", "premium"]
Currency = Literal["GEL", "USD", "EUR"]


class Quote(BaseModel):
    transfer_type: TransferType
    amount: float = Field(ge=0)
    currency: Currency
    plan: Plan

    fee_amount: float = Field(ge=0)
    total_debit: float = Field(ge=0)
    eta: str
    notes: List[str] = Field(default_factory=list)

    customer_message: str


def quote_json_schema() -> dict:
    """
    OpenAI strict json_schema requires:
    - required must include EVERY key in properties
    - additionalProperties should be False
    """
    schema = Quote.model_json_schema()

    props = schema.get("properties", {})
    schema["required"] = list(props.keys())  # make all fields required for strict mode
    schema["additionalProperties"] = False

    return schema