"""Credit Policy Assistant: a small chat agent that answers loan officers' questions about the bank's credit policy.

Built and run by Agent Manager (platform-hosted). It holds no credentials: at deploy time Agent Manager injects
  CREDIT_POLICY_MCP_URL / CREDIT_POLICY_MCP_API_KEY   the Credit Policy MCP server, through the AI Gateway
  LLM_PROVIDER_URL / LLM_PROVIDER_KEY                 its LLM configuration, through the AI Gateway

Each question: 1) read the policy with the MCP tool get_credit_policy, 2) answer from it with the LLM.
"""
import os

import httpx
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
http = httpx.Client(timeout=60)
app = FastAPI(title="Credit Policy Assistant")


def credit_policy() -> str:
    """MCP tools/call get_credit_policy (JSON-RPC over streamable HTTP)."""
    r = http.post(os.environ["CREDIT_POLICY_MCP_URL"],
                  headers={"X-API-Key": os.environ["CREDIT_POLICY_MCP_API_KEY"],
                           "accept": "application/json, text/event-stream"},
                  json={"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                        "params": {"name": "get_credit_policy", "arguments": {}}})
    r.raise_for_status()
    return r.json()["result"]["content"][0]["text"]


def ask_llm(question: str, policy: str) -> str:
    r = http.post(os.environ["LLM_PROVIDER_URL"].rstrip("/") + "/chat/completions",
                  headers={os.getenv("LLM_KEY_HEADER", "api-key"): os.environ["LLM_PROVIDER_KEY"]},
                  json={"model": MODEL, "temperature": 0, "messages": [
                      {"role": "system", "content": "You answer loan officers' questions using only this credit "
                                                   f"policy. Be brief and quote the thresholds.\n\nPolicy:\n{policy}"},
                      {"role": "user", "content": question}]})
    if r.status_code != 200:  # e.g. a gateway guardrail refused the prompt
        return f"The AI Gateway refused this request (HTTP {r.status_code})."
    return r.json()["choices"][0]["message"]["content"]


class ChatIn(BaseModel):
    message: str
    session_id: str = ""


@app.post("/chat")
def chat(body: ChatIn):
    return {"response": ask_llm(body.message, credit_policy()), "session_id": body.session_id}


@app.get("/healthz")
def healthz():
    return {"ok": True}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
