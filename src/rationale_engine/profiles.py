"""Domain profiles and 5-layer General-to-Specific definitions for rationale_engine."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class LayerSpec:
    """Definition of one ordered layer in the 5-Layer First-Principles spine."""

    layer_id: str
    order: int
    title: str
    prompt: str
    aliases: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "layer_id": self.layer_id,
            "order": self.order,
            "title": self.title,
            "prompt": self.prompt,
            "aliases": list(self.aliases),
        }


@dataclass(frozen=True, slots=True)
class DomainProfile:
    """Domain-specific specialization of the 5-layer First-Principles Rationale."""

    slug: str
    name: str
    description: str
    layers: tuple[LayerSpec, LayerSpec, LayerSpec, LayerSpec, LayerSpec]
    default_door_type: str = "two_way"
    evidence_markers: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "slug": self.slug,
            "name": self.name,
            "description": self.description,
            "default_door_type": self.default_door_type,
            "evidence_markers": list(self.evidence_markers),
            "layers": [layer.to_dict() for layer in self.layers],
        }


_UNIVERSAL_ALIASES: tuple[tuple[str, ...], ...] = (
    (
        "first-principles laws",
        "domain axioms",
        "axioms & constraints",
        "fundamental constraints",
        "cs / os / protocol",
        "cs/os/protocol",
        "cs / os fundamentals",
        "computer science",
        "os / protocol",
        "kernel fundamentals",
        "protocol fundamentals",
        "runtime fundamentals",
        "systems fundamentals",
        "economic / physical axioms",
        "scientific axioms",
        "першопринципи",
        "фундаментальні закони",
        "аксіоми",
    ),
    (
        "pre-mortem failure",
        "failure model",
        "failure modes",
        "threat model / failure mode",
        "threat model",
        "failure mode",
        "risks & asymmetry",
        "attack vector",
        "race window",
        "silent degradation",
        "пре-мортем",
        "модель відмов",
        "модель загроз",
        "ризики",
    ),
    (
        "alternatives matrix",
        "via negativa",
        "reversibility door",
        "engineering trade-off",
        "engineering tradeoff",
        "trade-off",
        "trade-offs",
        "tradeoff",
        "design choice",
        "rejected alternative",
        "major-version compatibility",
        "альтернативи",
        "компроміси",
        "інженерний вибір",
    ),
    (
        "operational mechanism",
        "ownership bindings",
        "concrete mechanism",
        "language runtime & stdlib",
        "runtime & stdlib",
        "cpython & stdlib",
        "stdlib implementation",
        "implementation details",
        "implementation mechanics",
        "механізм реалізації",
        "операційний механізм",
        "реалізація",
    ),
    (
        "stress edge cases",
        "kill criteria",
        "kill/rollback",
        "falsifiable kill",
        "sdk / package use cases",
        "package use cases",
        "use cases & edge cases",
        "production use cases",
        "edge cases",
        "граничні випадки",
        "критерії зупинки",
        "кейси використання",
    ),
)


def _make_layers(
    specs: tuple[tuple[str, str, tuple[str, ...]], ...],
) -> tuple[LayerSpec, LayerSpec, LayerSpec, LayerSpec, LayerSpec]:
    layer_ids = (
        "layer_1_axioms",
        "layer_2_failure_model",
        "layer_3_tradeoffs_door",
        "layer_4_mechanism",
        "layer_5_verification_kill",
    )
    built = [
        LayerSpec(
            layer_id=layer_ids[i],
            order=i + 1,
            title=specs[i][0],
            prompt=specs[i][1],
            aliases=tuple(dict.fromkeys((*specs[i][2], *_UNIVERSAL_ALIASES[i]))),
        )
        for i in range(5)
    ]
    return (built[0], built[1], built[2], built[3], built[4])


_BUILTIN_PROFILES: dict[str, DomainProfile] = {
    "generic": DomainProfile(
        slug="generic",
        name="Generic First-Principles Decision",
        description="Domain-agnostic 5-layer rationale for executive strategy, policy, operations, product, and cross-functional decisions.",
        default_door_type="two_way",
        evidence_markers=("unit economics", "second-order", "one-way door", "two-way door", "kill criteria", "owner"),
        layers=_make_layers(
            (
                (
                    "First-Principles Laws & Domain Axioms",
                    "State the non-negotiable physical, economic, legal, or human constraints governing the problem.",
                    ("first-principles laws & domain axioms", "domain axioms", "first-principles laws"),
                ),
                (
                    "Pre-Mortem Failure Modes, Risks & Asymmetry",
                    "Assume the initiative failed 12 months later: trace the exact failure cascade, tail risk, and downside asymmetry.",
                    ("pre-mortem failure modes", "risks & asymmetry", "pre-mortem"),
                ),
                (
                    "Alternatives Matrix, Via Negativa & Reversibility Door",
                    "Compare >= 2 concrete alternatives (including doing nothing / subtracting complexity) and classify as One-Way or Two-Way Door.",
                    ("alternatives matrix", "via negativa & reversibility door", "reversibility door"),
                ),
                (
                    "Concrete Operational Mechanism & Ownership Bindings",
                    "Specify exact workflows, incentives, budget caps, SLAs, and named single-threaded owners.",
                    ("concrete operational mechanism", "ownership bindings", "operational mechanism"),
                ),
                (
                    "Stress Edge Cases, Metrics & Falsifiable Kill Criteria",
                    "Define boundary scenarios, leading metrics, and explicit numeric abort/rollback triggers.",
                    ("stress edge cases", "falsifiable kill criteria", "metrics & falsifiable kill criteria"),
                ),
            )
        ),
    ),
    "software-engineering": DomainProfile(
        slug="software-engineering",
        name="Software Engineering & Systems Architecture",
        description="Technical 5-layer rationale for RFCs, ADRs, migrations, refactorings, security hardening, and coding blueprints.",
        default_door_type="two_way",
        evidence_markers=("cwe-", "toctou", "o(n)", "semver", "stdlib", "rollback"),
        layers=_make_layers(
            (
                (
                    "CS / OS / Protocol Fundamentals",
                    "State the invariant kernel, memory, type-system, cryptography, or wire-protocol law behind the problem.",
                    ("cs / os / protocol fundamentals",),
                ),
                (
                    "Threat Model / Failure Mode",
                    "Identify exact CWE-* vectors, race windows (TOCTOU), OOM/descriptor math, or silent data/diagnostic loss.",
                    ("threat model / failure mode",),
                ),
                (
                    "Engineering Trade-off & Design Choice",
                    "Contrast >= 2 alternatives across safety, latency, and complexity; state Via Negativa cuts and SemVer N.x compatibility.",
                    ("engineering trade-off & design choice",),
                ),
                (
                    "Language Runtime & Stdlib Implementation",
                    "Map the choice to exact syscalls, POSIX flags, stdlib primitives, memory layout, and package/SDK symbol names.",
                    ("language runtime & stdlib implementation",),
                ),
                (
                    "SDK / Package Use Cases & Edge Cases",
                    "Specify production topologies, concurrency conditions, invalid-input guards, TDD/fuzz gates, and rollback triggers.",
                    ("sdk / package use cases & edge cases",),
                ),
            )
        ),
    ),
    "product-business": DomainProfile(
        slug="product-business",
        name="Product Strategy & Business Ventures",
        description="5-layer rationale for pricing, market entry, unit economics, build-vs-buy, and venture bets.",
        default_door_type="two_way",
        evidence_markers=("cac", "ltv", "margin", "churn", "one-way door", "kill criteria"),
        layers=_make_layers(
            (
                (
                    "Market & Unit-Economics Axioms",
                    "State customer job-to-be-done, willingness-to-pay constraints, distribution physics, and margin floor.",
                    ("market & unit-economics axioms", "unit-economics axioms"),
                ),
                (
                    "Pre-Mortem & Competitive Failure Mode",
                    "Detail how churn, distribution bottlenecks, or incumbent retaliation can break unit economics.",
                    ("pre-mortem & competitive failure mode", "competitive failure mode"),
                ),
                (
                    "Strategic Alternatives, Via Negativa & Door Type",
                    "Compare build vs buy vs partner vs defer, prune low-leverage scope, and tag One-Way vs Two-Way Door.",
                    ("strategic alternatives", "via negativa & door type"),
                ),
                (
                    "Go-To-Market Mechanism & Pricing Cadence",
                    "Specify pricing tiers, onboarding funnel, SLA, and accountable owner.",
                    ("go-to-market mechanism", "pricing cadence"),
                ),
                (
                    "Edge Scenarios, Telemetry & Kill Criteria",
                    "Define cohort stop-loss thresholds, payback window limits, and exit/pivot triggers.",
                    ("edge scenarios", "telemetry & kill criteria"),
                ),
            )
        ),
    ),
    "ai-ml-systems": DomainProfile(
        slug="ai-ml-systems",
        name="AI / ML Systems & Agentic Workflows",
        description="5-layer rationale for model routing, context budgets, RAG pipelines, eval harnesses, and safety boundaries.",
        default_door_type="two_way",
        evidence_markers=("latency", "token", "eval", "hallucination", "fallback", "guardrail"),
        layers=_make_layers(
            (
                (
                    "Information-Theoretic & Compute Fundamentals",
                    "State context-window attention cost, retrieval precision/recall bounds, or determinism vs stochasticity invariants.",
                    ("information-theoretic & compute fundamentals", "compute fundamentals"),
                ),
                (
                    "Hallucination, Prompt-Injection & Cost Failure Mode",
                    "Quantify retry loops, silent truncation, CWE-20 prompt injection, or latency/cost blowup.",
                    ("hallucination, prompt-injection & cost failure mode", "prompt-injection"),
                ),
                (
                    "Model/Deterministic Trade-off & Compatibility",
                    "Compare deterministic rules/Rust/AST vs small/large LLMs, latency/cost curves, and API schema stability.",
                    ("model/deterministic trade-off",),
                ),
                (
                    "Runtime Pipeline, Guardrails & Tool Bindings",
                    "Specify exact MCP/SDK hooks, token ceilings, fallback chains, and structured output schemas.",
                    ("runtime pipeline, guardrails & tool bindings",),
                ),
                (
                    "Adversarial Edge Cases, Evals & Kill Criteria",
                    "Define multilingual/empty/adversarial inputs, paired eval gates, and automatic circuit-breaker fallback.",
                    ("adversarial edge cases, evals & kill criteria",),
                ),
            )
        ),
    ),
    "security-governance": DomainProfile(
        slug="security-governance",
        name="Security, Compliance & Governance",
        description="5-layer rationale for threat controls, IAM, cryptography, incident response, and regulatory policy.",
        default_door_type="one_way",
        evidence_markers=("cwe-", "least privilege", "audit", "rotation", "blast radius", "rollback"),
        layers=_make_layers(
            (
                (
                    "Cryptographic & Trust-Boundary Fundamentals",
                    "State trust boundaries, zero-trust invariants, key lifecycle, or statutory compliance mandates.",
                    ("cryptographic & trust-boundary fundamentals", "trust-boundary fundamentals"),
                ),
                (
                    "Adversarial Threat Model & Blast Radius",
                    "Map exact CWE/ATT&CK vectors, credential exfiltration paths, and worst-case blast radius.",
                    ("adversarial threat model & blast radius",),
                ),
                (
                    "Control Trade-off, Friction & Door Classification",
                    "Contrast security controls across developer friction, operational overhead, and One-Way Door irreversibility.",
                    ("control trade-off", "friction & door classification"),
                ),
                (
                    "Enforcement Mechanism & Policy-as-Code Bindings",
                    "Name exact CSP/SRI headers, IAM roles, CI gates, audit logs, and rotation schedules.",
                    ("enforcement mechanism", "policy-as-code bindings"),
                ),
                (
                    "Break-Glass Edge Cases & Incident Kill Criteria",
                    "Define key-compromise revocation, false-positive bypass limits, and emergency rollback procedures.",
                    ("break-glass edge cases", "incident kill criteria"),
                ),
            )
        ),
    ),
    "scientific-research": DomainProfile(
        slug="scientific-research",
        name="Scientific Research & Experimental Design",
        description="5-layer rationale for study protocols, statistical power, causal inference, and falsifiable hypotheses.",
        default_door_type="two_way",
        evidence_markers=("null hypothesis", "p-value", "confounder", "sample", "falsifiable"),
        layers=_make_layers(
            (
                (
                    "Theoretical & Causal Fundamentals",
                    "State the physical/biological/mathematical law, causal DAG assumptions, and null hypothesis.",
                    ("theoretical & causal fundamentals", "causal fundamentals"),
                ),
                (
                    "Confounders, Bias & Statistical Failure Mode",
                    "Identify selection bias, p-hacking, underpowered sample size, or measurement drift.",
                    ("confounders, bias & statistical failure mode", "statistical failure mode"),
                ),
                (
                    "Experimental Design Trade-off & Controls",
                    "Contrast randomized, quasi-experimental, or ablation designs across cost, ethics, and internal validity.",
                    ("experimental design trade-off",),
                ),
                (
                    "Measurement Protocol & Reproducible Instruments",
                    "Specify exact instruments, blinding, pre-registered analysis scripts, and seed/data provenance.",
                    ("measurement protocol & reproducible instruments",),
                ),
                (
                    "Outlier Edge Cases, Replication & Falsification Criteria",
                    "State pre-registered stopping rules, sensitivity checks, and exact conditions that falsify the hypothesis.",
                    ("outlier edge cases, replication & falsification criteria", "falsification criteria"),
                ),
            )
        ),
    ),
}

MAX_CUSTOM_PROFILES = 256
_CUSTOM_PROFILES: OrderedDict[str, DomainProfile] = OrderedDict()

_PROFILE_ALIASES: dict[str, str] = {
    "general": "generic",
    "strategy": "generic",
    "executive": "generic",
    "se": "software-engineering",
    "software": "software-engineering",
    "engineering": "software-engineering",
    "refactoring": "software-engineering",
    "migration": "software-engineering",
    "architecture": "software-engineering",
    "coding": "software-engineering",
    "update": "software-engineering",
    "improvement": "software-engineering",
    "product": "product-business",
    "business": "product-business",
    "ai": "ai-ml-systems",
    "ml": "ai-ml-systems",
    "security": "security-governance",
    "governance": "security-governance",
    "science": "scientific-research",
    "research": "scientific-research",
}


def register_domain_profile(
    slug: str,
    *,
    name: str,
    description: str,
    layer_titles: tuple[str, str, str, str, str],
    layer_prompts: tuple[str, str, str, str, str] | None = None,
    default_door_type: str = "two_way",
    evidence_markers: tuple[str, ...] = (),
) -> DomainProfile:
    """Register or override a custom 5-layer domain profile at runtime."""
    clean_slug = slug.strip().lower().replace("_", "-")
    if not clean_slug or len(clean_slug) > 64:
        raise ValueError("Profile slug must be 1..64 non-empty characters.")
    if default_door_type not in {"one_way", "two_way"}:
        raise ValueError("default_door_type must be 'one_way' or 'two_way'.")
    prompts = layer_prompts or (
        "State the first-principles axioms governing this domain.",
        "Identify pre-mortem failure modes and downside asymmetry.",
        "Compare >= 2 alternatives, Via Negativa cuts, and reversibility door.",
        "Bind the choice to concrete operational mechanisms and owners.",
        "Define stress edge cases and falsifiable kill/rollback criteria.",
    )
    specs = tuple(
        (layer_titles[i].strip(), prompts[i].strip(), (layer_titles[i].strip().lower(),))
        for i in range(5)
    )
    profile = DomainProfile(
        slug=clean_slug,
        name=name.strip() or clean_slug,
        description=description.strip() or f"Custom domain profile '{clean_slug}'.",
        layers=_make_layers(specs),
        default_door_type=default_door_type,
        evidence_markers=tuple(m.strip().lower() for m in evidence_markers if m.strip()),
    )
    if clean_slug in _CUSTOM_PROFILES:
        _CUSTOM_PROFILES[clean_slug] = profile
        _CUSTOM_PROFILES.move_to_end(clean_slug)
    else:
        while len(_CUSTOM_PROFILES) >= MAX_CUSTOM_PROFILES:
            _CUSTOM_PROFILES.popitem(last=False)
        _CUSTOM_PROFILES[clean_slug] = profile
    return profile


def get_domain_profile(slug: str) -> DomainProfile:
    """Resolve a built-in or custom DomainProfile by slug or alias."""
    norm = slug.strip().lower().replace("_", "-")
    norm = _PROFILE_ALIASES.get(norm, norm)
    if norm in _CUSTOM_PROFILES:
        _CUSTOM_PROFILES.move_to_end(norm)
        return _CUSTOM_PROFILES[norm]
    if norm in _BUILTIN_PROFILES:
        return _BUILTIN_PROFILES[norm]
    raise KeyError(f"Unknown domain profile: '{slug}'")


def list_domain_profiles() -> list[dict[str, Any]]:
    """Return metadata for all built-in and custom domain profiles."""
    merged: dict[str, DomainProfile] = {**_BUILTIN_PROFILES, **_CUSTOM_PROFILES}
    return [p.to_dict() for p in merged.values()]


def infer_domain_profile(text: str, requested: str = "auto") -> DomainProfile:
    """Infer 'software-engineering' vs 'generic' (or explicit profile) from document text."""
    if requested and requested.strip().lower() not in {"", "auto"}:
        return get_domain_profile(requested)
    lowered = text.lower()
    se_signals = (
        "cs / os / protocol",
        "threat model",
        "cwe-",
        "stdlib",
        "cpython",
        "syscall",
        "semver",
        "toctou",
        "sdk / package",
        "os.open",
    )
    hits = sum(1 for sig in se_signals if sig in lowered)
    if hits >= 2:
        return _BUILTIN_PROFILES["software-engineering"]
    return _BUILTIN_PROFILES["generic"]
