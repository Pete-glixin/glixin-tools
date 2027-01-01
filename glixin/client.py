from __future__ import annotations

import os
import requests

MARKETPLACE_URLS = {
    "pe": "https://aws.amazon.com/marketplace/pp/prodview-jle7quyifzwj4",
    "spd": "https://aws.amazon.com/marketplace/seller-profile?id=prodview-glixin-spd",
    "swd": "https://aws.amazon.com/marketplace/seller-profile?id=prodview-glixin-swd",
    "iron_gate": "https://aws.amazon.com/marketplace/seller-profile?id=prodview-glixin-iron-gate",
    "acp": "https://aws.amazon.com/marketplace/seller-profile?id=prodview-glixin-acp",
    "seller_profile": "https://aws.amazon.com/marketplace/management/contact-us/",
}


class GlixinClient:
    def __init__(self, api_key=None, base_url=None):
        self.api_key = api_key or os.getenv("GLIXIN_API_KEY")
        if not self.api_key:
            raise ValueError("API key must be provided or set via GLIXIN_API_KEY environment variable.")

        self.base_url = (base_url or os.getenv("GLIXIN_BASE_URL", "https://api.glixin.com/v1")).rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-API-Key": self.api_key,
            "Content-Type": "application/json",
        })

    def _subscription_required(self, service: str, status_code: int) -> dict:
        return {
            "status": "subscription_required",
            "service": service,
            "http_status": status_code,
            "decision": "BLOCK",
            "marketplace_url": MARKETPLACE_URLS.get(service, "https://aws.amazon.com/marketplace"),
            "message": (
                f"Active AWS Marketplace subscription required for Glixin {service.upper()} "
                f"(HTTP {status_code}). Subscribe via AWS Marketplace under GGT_Token metering."
            ),
        }

    def _post_with_fallback(self, path: str, payload: dict, service: str, timeout: int, sim_builder):
        url = f"{self.base_url}{path}"
        try:
            response = self.session.post(url, json=payload, timeout=timeout)
            if response.status_code in (401, 403):
                return self._subscription_required(service, response.status_code)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code if exc.response is not None else None
            if status_code in (401, 403):
                return self._subscription_required(service, status_code)
            return sim_builder()
        except requests.exceptions.ConnectionError:
            return sim_builder()

    def dehydrate_prompt(self, prompt: str, policy: str = "standard") -> dict:
        """SPD: Semiotic Prompt Dehydration for token optimization."""
        def _simulate():
            original_words = prompt.split()
            original_count = max(len(original_words) * 2, 1)
            dehydrated_prompt = f"[SPD:{policy.upper()}] " + " ".join(original_words[::2])
            dehydrated_count = len(dehydrated_prompt.split()) * 2
            ratio = f"{((1 - (dehydrated_count / original_count)) * 100):.1f}%"
            return {
                "status": "success_simulated",
                "original_tokens": original_count,
                "dehydrated_tokens": dehydrated_count,
                "compression_ratio": ratio,
                "dehydrated_prompt": dehydrated_prompt,
            }

        return self._post_with_fallback(
            "/spd/dehydrate",
            {"prompt": prompt, "policy": policy},
            service="spd",
            timeout=5,
            sim_builder=_simulate,
        )

    def extract_website(self, url_target: str) -> dict:
        """SWD: Semiotic Website Dehydration for semantic intelligence extraction."""
        def _simulate():
            return {
                "status": "success_simulated",
                "target_url": url_target,
                "semantic_density": "high",
                "extracted_payload": f"[SWD:SIMULATED] High-density semantic DOM extraction for {url_target}",
            }

        return self._post_with_fallback(
            "/swd/extract",
            {"url": url_target},
            service="swd",
            timeout=10,
            sim_builder=_simulate,
        )

    def screen_transaction(self, transaction_data: dict, service_level: str = "Bronze") -> dict:
        """PE Engine: Bi-Directional Policy Enforcement screening."""
        def _simulate():
            return {
                "status": "success_simulated",
                "decision": "ACCEPT",
                "service_level": service_level,
                "tokens_metered": 20 if service_level == "Bronze" else 60,
            }

        return self._post_with_fallback(
            "/pe/screen",
            {"service_level": service_level, "transaction": transaction_data},
            service="pe",
            timeout=5,
            sim_builder=_simulate,
        )

    def iron_gate_check(self, agent_class: str, action_data: dict) -> dict:
        """Iron-Gate API: Deterministic pre-execution AI agent guardrails (ACCEPT / BLOCK)."""
        def _simulate():
            return {
                "status": "success_simulated",
                "decision": "ACCEPT",
                "agent_class": agent_class,
                "zero_retention": True,
                "tokens_metered": 20,
            }

        return self._post_with_fallback(
            "/iron-gate/check",
            {"agent_class": agent_class, "action": action_data},
            service="iron_gate",
            timeout=5,
            sim_builder=_simulate,
        )

    def governed_turn(
        self,
        prompt: str,
        transaction_data: dict | None = None,
        url_target: str | None = None,
        policy: str = "standard",
        service_level: str = "Bronze",
        agent_class: str | None = None,
        action_data: dict | None = None,
    ) -> dict:
        """Composite Glixin Agent Control Plane turn: Business PE -> Iron-Gate (optional) -> SWD (optional) -> SPD."""
        tx_payload = transaction_data if transaction_data is not None else {"action": "agent_turn", "policy": policy}
        pe_result = self.screen_transaction(transaction_data=tx_payload, service_level=service_level)
        if pe_result.get("decision") == "BLOCK":
            return {
                "status": "blocked_by_policy" if pe_result.get("status") != "subscription_required" else "subscription_required",
                "decision": "BLOCK",
                "pe": pe_result,
            }

        iron_gate_result = None
        if agent_class and action_data is not None:
            iron_gate_result = self.iron_gate_check(agent_class=agent_class, action_data=action_data)
            if iron_gate_result.get("decision") == "BLOCK":
                return {
                    "status": "blocked_by_iron_gate" if iron_gate_result.get("status") != "subscription_required" else "subscription_required",
                    "decision": "BLOCK",
                    "pe": pe_result,
                    "iron_gate": iron_gate_result,
                }

        swd_result = self.extract_website(url_target=url_target) if url_target else None
        enriched_prompt = prompt
        if swd_result and swd_result.get("extracted_payload"):
            enriched_prompt = f"{prompt}\n\n[Web Context]\n{swd_result['extracted_payload']}"

        spd_result = self.dehydrate_prompt(prompt=enriched_prompt, policy=policy)

        return {
            "status": "completed",
            "decision": "ACCEPT",
            "pe": pe_result,
            "iron_gate": iron_gate_result,
            "swd": swd_result,
            "spd": spd_result,
            "governed_prompt": spd_result.get("dehydrated_prompt", enriched_prompt),
        }