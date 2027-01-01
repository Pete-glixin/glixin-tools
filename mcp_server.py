import json
from mcp.server.fastmcp import FastMCP
from glixin import GlixinClient

mcp = FastMCP("Glixin Agent Control Plane")
client = GlixinClient()


@mcp.tool()
def dehydrate_prompt(prompt: str, policy: str = "standard") -> str:
    """Dehydrate and compress LLM prompts to reduce token overhead and latency."""
    response = client.dehydrate_prompt(prompt=prompt, policy=policy)
    if response.get("status") == "subscription_required":
        return json.dumps(response, indent=2)
    return (
        f"Status: {response.get('status')}\n"
        f"Original Tokens: {response.get('original_tokens')}\n"
        f"Dehydrated Tokens: {response.get('dehydrated_tokens')}\n"
        f"Compression Ratio: {response.get('compression_ratio')}\n"
        f"Dehydrated Prompt:\n{response.get('dehydrated_prompt')}"
    )


@mcp.tool()
def screen_transaction(transaction_json: str, service_level: str = "Bronze") -> str:
    """Run deterministic policy screening (ACCEPT / BLOCK) via Business PE."""
    tx_data = json.loads(transaction_json)
    response = client.screen_transaction(transaction_data=tx_data, service_level=service_level)
    return json.dumps(response, indent=2)


@mcp.tool()
def extract_website(url_target: str) -> str:
    """Extract and dehydrate web page content via SWD."""
    response = client.extract_website(url_target=url_target)
    return json.dumps(response, indent=2)


@mcp.tool()
def iron_gate_check(agent_class: str, action_json: str) -> str:
    """Run deterministic pre-execution AI agent guardrails (ACCEPT / BLOCK) via Iron-Gate."""
    action_data = json.loads(action_json)
    response = client.iron_gate_check(agent_class=agent_class, action_data=action_data)
    return json.dumps(response, indent=2)


@mcp.tool()
def glixin_governed_turn(
    prompt: str,
    policy: str = "standard",
    service_level: str = "Bronze",
    url_target: str | None = None,
    transaction_json: str | None = None,
) -> str:
    """Run the composite Glixin Agent Control Plane turn (Business PE -> SWD -> SPD)."""
    tx_data = json.loads(transaction_json) if transaction_json else None
    result = client.governed_turn(
        prompt=prompt,
        transaction_data=tx_data,
        url_target=url_target,
        policy=policy,
        service_level=service_level,
    )
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    mcp.run()