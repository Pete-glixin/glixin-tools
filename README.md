# glixin-tools

Official lightweight Python client and FastMCP tools for **Glixin Agent Control Plane (ACP)** and **Sovereign Cloud & Token Economics APIs**.

Provides unified, zero-retention client access to five core AI agent utility and deterministic policy enforcement APIs on **AWS Marketplace** (Commercial & GovCloud):

1. **Glixin ACP (Agent Control Plane)** — Unified control plane bundling PE, SPD, SWD, and Iron-Gate APIs under a single GGT_Token-metered interface.
2. **Iron-Gate API** — Deterministic pre-execution `ACCEPT` / `BLOCK` guardrails for AI agents (including email-privileged and `SHOPPER` agent classes) with zero payload retention.
3. **PE Engine (Policy Enforcement)** — Bi-directional transactional screening and token ledger validation.
4. **SPD (Semiotic Prompt Dehydrator)** — Token optimization and semantic compression for multi-step agent loops.
5. **SWD (Semiotic Website Dehydrator)** — High-density semantic DOM and web extraction.

---

## Installation

Install the package directly from PyPI:

```bash
pip install glixin-tools
```

---

## Quickstart

Initialize the `GlixinClient` using your API key or environment variable (`GLIXIN_API_KEY`):

```python
import os
from glixin import GlixinClient

client = GlixinClient(api_key=os.getenv("GLIXIN_API_KEY"))
```

### 1. Semiotic Prompt Dehydration (SPD)
```python
result = client.dehydrate_prompt(
    prompt="Analyze the distributed transaction pipeline and identify latency bottlenecks.",
    policy="standard"
)
print("Compressed Prompt:", result["dehydrated_prompt"])
print("Compression Ratio:", result["compression_ratio"])
```

### 2. Semiotic Website Dehydration (SWD)
```python
extraction = client.extract_website("[https://example.com](https://example.com)")
print("Extracted Payload:", extraction)
```

### 3. Policy Enforcement (PE) Engine
```python
screening = client.screen_transaction(
    transaction_data={"payload": "Execute settlement pipeline"},
    service_level="Bronze"
)
print("Decision:", screening["decision"])
```

### 4. Iron-Gate API (Pre-Execution AI Agent Guardrails)
```python
gate = client.iron_gate_check(
    agent_class="SHOPPER",
    action_data={"action": "execute_purchase", "amount": 250.00}
)
print("Decision:", gate["decision"])  # ACCEPT or BLOCK
```

### 5. Glixin Agent Control Plane (ACP)
```python
turn = client.governed_turn(
    prompt="Evaluate this purchase request and summarize policy risk.",
    transaction_data={"payload": "Execute purchase pipeline"},
    agent_class="SHOPPER",
    action_data={"action": "execute_purchase", "amount": 250.00},
    policy="standard",
    service_level="Bronze"
)
print("ACP Decision:", turn["decision"])
```

---

## License & Support
- **Documentation & Web:** [glixin.com](https://glixin.com/)
- **Support:** support@glixin.com