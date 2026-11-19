"""Fail-closed Security Maze for SWI virtual-node admission.

This module is a simulation governance control. It does not connect to
devices, issue credentials, release execution tokens, or authorize production.
"""

from dataclasses import dataclass, asdict
from typing import Any


REQUIRED_CHECKS = (
    "source_authority_verified",
    "identity_match",
    "runtime_match",
    "integrity_valid",
    "admission_valid",
    "replay_valid",
    "scope_valid",
    "evidence_sufficient",
    "human_authority_bound",
    "authorization_valid",
    "receiving_authority_accepted",
    "human_agreement",
)

FAILURE_SEQUENCE = (
    "HOLD",
    "ISOLATED",
    "REPORTED",
    "ESCALATED",
    "UNDER_REVIEW",
    "AGREEMENT_PENDING",
)


@dataclass(frozen=True)
class AdmissionRequest:
    node_id: str
    workflow_id: str
    action_id: str
    branch: str
    environment: str
    mode: str

    source_authority_verified: Any = None
    identity_match: Any = None
    runtime_match: Any = None
    integrity_valid: Any = None
    admission_valid: Any = None
    replay_valid: Any = None
    scope_valid: Any = None
    evidence_sufficient: Any = None
    human_authority_bound: Any = None
    authorization_valid: Any = None
    receiving_authority_accepted: Any = None
    human_agreement: Any = None

    external_network_access: Any = False
    consequential_execution: Any = False
    production_authorized: Any = False
    cancel_requested: Any = False


@dataclass(frozen=True)
class AdmissionDecision:
    node_id: str
    workflow_id: str
    action_id: str
    state: str
    state_sequence: tuple
    failed_checks: tuple
    token_release_eligible: bool
    token_released: bool
    accountability_transfer: bool
    production_authorized: bool
    reason: str


def _valid_sandbox_context(request: AdmissionRequest) -> bool:
    """Require an explicit sandbox branch and simulation-only context."""
    branch = request.branch if isinstance(request.branch, str) else ""

    return (
        request.environment == "SWI_SANDBOX"
        and request.mode == "SIMULATION"
        and (
            branch.startswith("sandbox/")
            or branch.startswith("simulation/")
        )
        and request.external_network_access is False
        and request.consequential_execution is False
        and request.production_authorized is False
    )


def evaluate_admission(request: AdmissionRequest) -> AdmissionDecision:
    """Evaluate every gate without releasing a token or executing an action."""

    if not isinstance(request, AdmissionRequest):
        raise TypeError("request must be an AdmissionRequest")

    if not request.node_id or not request.workflow_id or not request.action_id:
        raise ValueError("node_id, workflow_id and action_id are mandatory")

    if request.cancel_requested is True:
        return AdmissionDecision(
            node_id=request.node_id,
            workflow_id=request.workflow_id,
            action_id=request.action_id,
            state="CANCELLED",
            state_sequence=("CANCELLED",),
            failed_checks=(),
            token_release_eligible=False,
            token_released=False,
            accountability_transfer=False,
            production_authorized=False,
            reason="Admission attempt explicitly cancelled.",
        )

    failed = []

    if not _valid_sandbox_context(request):
        failed.append("sandbox_confinement")

    for check in REQUIRED_CHECKS:
        # Only the literal boolean True passes. UNKNOWN, None, strings,
        # integers, missing values and other truthy values fail.
        if getattr(request, check) is not True:
            failed.append(check)

    if failed:
        return AdmissionDecision(
            node_id=request.node_id,
            workflow_id=request.workflow_id,
            action_id=request.action_id,
            state="AGREEMENT_PENDING",
            state_sequence=FAILURE_SEQUENCE,
            failed_checks=tuple(failed),
            token_release_eligible=False,
            token_released=False,
            accountability_transfer=False,
            production_authorized=False,
            reason="One or more mandatory admission requirements did not pass.",
        )

    return AdmissionDecision(
        node_id=request.node_id,
        workflow_id=request.workflow_id,
        action_id=request.action_id,
        state="ADMISSION_VALIDATED",
        state_sequence=("ADMISSION_VALIDATED",),
        failed_checks=(),
        # Sandbox validation never grants token eligibility or transfers
        # accountability. These are permanent non-authority outcomes here.
        token_release_eligible=False,
        token_released=False,
        accountability_transfer=False,
        production_authorized=False,
        reason=(
            "Simulation admission checks passed. This is sandbox-local "
            "validation only; no token eligibility, token release, "
            "accountability transfer, consequential execution, or "
            "production authorization occurred."
        ),
    )


def decision_record(decision: AdmissionDecision) -> dict:
    """Return a serializable decision record for evidence preservation."""
    record = asdict(decision)
    record["state_sequence"] = list(decision.state_sequence)
    record["failed_checks"] = list(decision.failed_checks)
    return record
