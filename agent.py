from __future__ import annotations
import json
from typing import Any, Dict, List
from llm_client import LLMClient
from tools import fee_calculator, policy_lookup
from schemas import Quote, quote_json_schema

TOOLS_SPEC = [
    {
        "type": "function",
        "function": {
            "name": "fee_calculator",
            "description": "Calculate transfer fee, total debit, and ETA for a bank transfer.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number", "minimum": 0},
                    "transfer_type": {"type": "string", "enum": ["local", "international", "sepa"]},
                    "plan": {"type": "string", "enum": ["standard", "premium"]},
                },
                "required": ["amount", "transfer_type", "plan"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "policy_lookup",
            "description": "Return short policy text for a transfer type.",
            "parameters": {
                "type": "object",
                "properties": {
                    "transfer_type": {"type": "string", "enum": ["local", "international", "sepa"]},
                },
                "required": ["transfer_type"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
]

def _execute_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name == "fee_calculator":
        return fee_calculator(**args)
    if name == "policy_lookup":
        return policy_lookup(**args)
    return {"error": f"Unknown tool: {name}"}

SYSTEM = """You are a bank fee quote assistant.
Use tools when needed.
At the end, return a strict Quote JSON that matches the schema.
If details are missing, choose defaults:
transfer_type=local, currency=GEL, plan=standard, amount=0
Keep customer_message short.
"""

def run_quote_agent(user_text: str, temperature: float = 0.3, top_p: float = 1.0) -> Quote:
    llm = LLMClient()
    messages: List[Dict[str, Any]] = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user_text},
    ]

    # tool loop
    for _ in range(4):
        resp = llm.chat({
            "model": llm.model,
            "messages": messages,
            "tools": TOOLS_SPEC,
            "temperature": temperature,
            "top_p": top_p,
        })
        msg = resp.choices[0].message
        messages.append(msg)

        tool_calls = getattr(msg, "tool_calls", None) or []
        if not tool_calls:
            break

        for tc in tool_calls:
            tool_name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            result = _execute_tool(tool_name, args)
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result),
            })

    # final strict JSON
    final = llm.chat({
        "model": llm.model,
        "messages": messages + [{"role": "user", "content": "Return the final Quote as JSON only."}],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "quote",
                "strict": True,
                "schema": quote_json_schema(),
            },
        },
        "temperature": 0,
        "top_p": 1,
    })

    data = json.loads(final.choices[0].message.content)
    return Quote.model_validate(data)