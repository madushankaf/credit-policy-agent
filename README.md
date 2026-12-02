# Credit Policy Assistant

A small chat agent that answers loan officers' questions about the bank's credit policy, for example
*"What DTI needs underwriter sign-off?"*. Built from this repository and run by **Agent Manager** as a
platform-hosted (internal) agent.

| | |
|---|---|
| Interface | chat API: `POST /chat {"message": "..."}` → `{"response": "..."}` (port 8000) |
| Tools | one MCP tool, `get_credit_policy`, from the Credit Policy MCP server (through the AI Gateway) |
| Model | its LLM configuration (through the AI Gateway) |

**No credentials live in this repository.** At deploy time Agent Manager injects the MCP server URL and key
(`CREDIT_POLICY_MCP_URL`, `CREDIT_POLICY_MCP_API_KEY`) and the LLM URL and key (`LLM_PROVIDER_URL`,
`LLM_PROVIDER_KEY`), plus tracing settings.

How it works, per question: read the policy with the MCP tool, then answer from it with the LLM.
