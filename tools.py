from __future__ import annotations
from typing import Literal, Dict, Any

TransferType = Literal["local", "international", "sepa"]
Plan = Literal["standard", "premium"]

POLICIES: Dict[str, str] = {
    "local": "Local transfers: instant to same-day. Cutoff times may apply.",
    "sepa": "SEPA transfers: usually 1–2 business days. Fees depend on plan and amount.",
    "international": "International transfers: typically 2–5 business days. FX and intermediary fees may apply.",
}

def fee_calculator(amount: float, transfer_type: TransferType, plan: Plan) -> Dict[str, Any]:
    amount = float(amount)

    if transfer_type == "local":
        pct, min_fee, eta = ((0.002, 0.50, "Instant / same-day") if plan == "standard"
                             else (0.001, 0.20, "Instant / same-day"))
    elif transfer_type == "sepa":
        pct, min_fee, eta = ((0.005, 2.00, "1-2 business days") if plan == "standard"
                             else (0.003, 1.00, "1-2 business days"))
    else:
        pct, min_fee, eta = ((0.010, 10.00, "2-5 business days") if plan == "standard"
                             else (0.007, 7.00, "2-5 business days"))

    fee = max(amount * pct, min_fee)
    total = amount + fee

    return {"fee_amount": round(fee, 2), "total_debit": round(total, 2), "eta": eta}

def policy_lookup(transfer_type: TransferType) -> Dict[str, Any]:
    return {"policy": POLICIES.get(transfer_type, "No policy found.")}