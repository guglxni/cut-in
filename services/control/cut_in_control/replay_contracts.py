"""Version 1 wire records. Only PUBLIC_RECORDS is exported to the browser."""

from hashlib import sha256
from typing import Annotated, Literal, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, model_validator

from .canonical import canonical_digest


Ref = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}(?![\s\S])")]
Digest = Annotated[str, StringConstraints(pattern=r"^sha256:[a-f0-9]{64}(?![\s\S])")]
ExactAmount = Annotated[
    str, StringConstraints(pattern=r"^(0|[1-9][0-9]*)(\.[0-9]+)?(?![\s\S])", max_length=80)
]
Currency = Annotated[str, StringConstraints(pattern=r"^[A-Z]{3}(?![\s\S])")]
SafeCount = Annotated[int, Field(ge=0, le=9_007_199_254_740_991)]
PositiveCount = Annotated[int, Field(ge=1, le=9_007_199_254_740_991)]
Text = Annotated[str, StringConstraints(min_length=1)]
UtcTimestamp = Annotated[
    str,
    StringConstraints(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?Z(?![\s\S])"),
]
Arm = Literal["baseline", "full", "selected", "clean"]
GradeStatus = Literal["resolved", "unresolved", "invalid", "unavailable"]
EMPTY_PATCH_DIGEST = f"sha256:{sha256(b'').hexdigest()}"


class ClosedRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, regex_engine="python-re")


class VersionedRecord(ClosedRecord):
    schema_version: Literal[1]


class Source(VersionedRecord):
    source_id: Ref
    cluster_id: Ref
    kind: Literal["public_commit", "consented_session", "deployed_text", "synthetic"]
    rights: Literal["approved", "restricted", "unverified"]
    disposition: Literal["qualified", "ineligible", "unavailable"]
    source_ref: Ref | None
    base_commit: Ref | None
    fix_commit: Ref | None
    agent_version: Ref | None
    source_digest: Digest


class AttemptBounds(ClosedRecord):
    timeout_seconds: PositiveCount
    max_actions: PositiveCount


class PublicTask(VersionedRecord):
    task_id: Ref
    task_digest: Digest
    source_id: Ref
    visible_prompt: Text
    base_digest: Digest
    language: Ref
    adapter_version: Ref
    image_digest: Digest
    runner_version: Ref
    bounds: AttemptBounds
    probe_suite_id: Ref


class PrivateGraderManifest(VersionedRecord):
    task_digest: Digest
    base_digest: Digest
    overlay_digest: Digest
    reference_fix_digest: Digest
    assertion_ids: Annotated[list[Ref], Field(min_length=1)]
    stability_policy_ref: Ref
    qualification_refs: Annotated[list[Ref], Field(min_length=1)]


class Probe(ClosedRecord):
    probe_id: Ref
    kind: Literal["reproduction", "preservation"]
    definition_digest: Digest
    base_outcome: Literal["pass", "fail"]


class ProbeSuite(VersionedRecord):
    probe_suite_id: Ref
    probe_suite_digest: Digest
    image_digest: Digest
    runner_version: Ref
    probe_policy_ref: Ref
    probes: Annotated[list[Probe], Field(min_length=1)]

    @model_validator(mode="after")
    def unique_probe_ids(self) -> Self:
        if len({probe.probe_id for probe in self.probes}) != len(self.probes):
            raise ValueError("Probe IDs must be unique within a suite")
        return self


class DraftCheckpoint(VersionedRecord):
    checkpoint_id: Ref
    task_digest: Digest
    source_id: Ref
    cheap_attempt_id: Ref
    base_digest: Digest
    image_digest: Digest
    probe_suite_digest: Digest
    draft_digest: Digest
    grouping_version: Ref
    bounds_version: Ref
    observed_model: Ref
    artifact_ref: Ref


def _ordered_group_ids(values: list[str]) -> list[str]:
    if any(left >= right for left, right in zip(values, values[1:])):
        raise ValueError("Group IDs must be unique and in ascending ASCII order")
    return values


GroupIds = Annotated[
    list[Ref],
    Field(max_length=3, json_schema_extra={"uniqueItems": True}),
    AfterValidator(_ordered_group_ids),
]


class VariantIdentity(VersionedRecord):
    model_config = ConfigDict(json_schema_extra={
        "if": {"properties": {"group_ids": {"type": "array", "maxItems": 0}}},
        "then": {"properties": {"patch_digest": {"const": EMPTY_PATCH_DIGEST}}},
    })

    checkpoint_id: Ref
    base_digest: Digest
    group_ids: GroupIds
    patch_digest: Digest

    @model_validator(mode="after")
    def empty_groups_match_empty_patch(self) -> Self:
        if not self.group_ids and self.patch_digest != EMPTY_PATCH_DIGEST:
            raise ValueError("The empty variant requires the SHA-256 of an empty patch")
        return self


class ProbeResult(ClosedRecord):
    probe_id: Ref
    result: Literal["pass", "fail", "invalid", "flaky", "unavailable"]


class PatchVariant(VersionedRecord):
    identity: VariantIdentity
    variant_digest: Digest
    checkout_digest: Digest | None
    state: Literal["measured", "untested", "invalid", "unavailable"]
    probes: list[ProbeResult]
    artifact_ref: Ref | None
    elapsed_ms: SafeCount | None

    @model_validator(mode="after")
    def verify_evidence_binding(self) -> Self:
        if canonical_digest(self.identity.model_dump(mode="json")) != self.variant_digest:
            raise ValueError("Variant digest does not match its canonical identity")
        if len({probe.probe_id for probe in self.probes}) != len(self.probes):
            raise ValueError("Probe IDs must be unique within a variant")
        return self


class SelectedVariant(ClosedRecord):
    status: Literal["selected"]
    variant_digest: Digest
    restored_probes: PositiveCount
    changed_lines: PositiveCount


class Abstention(ClosedRecord):
    status: Literal["abstained"]
    reason: Literal["no_improvement", "ineligible", "incomplete", "full_only", "equivalent"]


class Selection(VersionedRecord):
    checkpoint_id: Ref
    probe_matrix_digest: Digest
    rule_digest: Digest
    tested_variants: SafeCount
    scheduled_variants: PositiveCount
    result: SelectedVariant | Abstention

    @model_validator(mode="after")
    def validate_counts(self) -> Self:
        if self.tested_variants > self.scheduled_variants:
            raise ValueError("Tested variants cannot exceed scheduled variants")
        if self.result.status == "selected" and self.tested_variants == 0:
            raise ValueError("Selecting a variant requires a measured trial")
        return self


class ActiveAttempt(ClosedRecord):
    status: Literal["queued", "running"]


class TerminalAttempt(ClosedRecord):
    status: Literal["terminal"]
    grade: GradeStatus
    net_patch_digest: Digest | None


class Attempt(VersionedRecord):
    attempt_id: Ref
    run_id: Ref
    task_digest: Digest
    arm: Arm
    checkpoint_id: Ref | None
    starting_variant_digest: Digest | None
    bounds: AttemptBounds
    model_config_id: Ref
    observed_model: Ref | None
    trace_refs: list[Ref]
    result: ActiveAttempt | TerminalAttempt

    @model_validator(mode="after")
    def validate_start(self) -> Self:
        if self.arm == "baseline":
            if self.checkpoint_id is not None or self.starting_variant_digest is not None:
                raise ValueError("Baseline attempts use an independent start")
        elif self.checkpoint_id is None or self.starting_variant_digest is None:
            raise ValueError("A continuation requires a checkpoint and starting variant")
        return self


class SettledPrice(ClosedRecord):
    status: Literal["settled"]
    invocation_id: Ref
    trace_id: Ref
    ledger_row_id: Ref
    amount: ExactAmount
    currency: Currency
    settled_at: UtcTimestamp


class UnsettledPrice(ClosedRecord):
    status: Literal["pending", "unavailable", "inconsistent"]
    reason: Ref


class CostEvidence(VersionedRecord):
    attempt_id: Ref
    period: Literal["baseline", "prefix", "continuation"]
    price: SettledPrice | UnsettledPrice


class Report(VersionedRecord):
    report_digest: Digest
    corpus_digest: Digest
    runner_version: Ref
    policy_digest: Digest | None
    scheduled_cases: SafeCount
    eligible_cases: SafeCount
    complete_cases: SafeCount
    attempt_refs: list[Ref]
    price_refs: list[Ref]
    evidence_refs: list[Ref]

    @model_validator(mode="after")
    def validate_coverage(self) -> Self:
        if not self.complete_cases <= self.eligible_cases <= self.scheduled_cases:
            raise ValueError("Report coverage must satisfy complete <= eligible <= scheduled")
        return self


class StagingPointer(VersionedRecord):
    target: Ref
    revision: SafeCount
    active_policy_digest: Digest
    reference_policy_digest: Digest
    evidence_digest: Digest | None
    rule_digest: Digest | None
    decision: Literal["applied", "blocked", "insufficient_evidence", "uninitialized"]
    receipt_ref: Ref | None


PUBLIC_RECORDS = {
    record.__name__: record for record in (
        Source, PublicTask, ProbeSuite, DraftCheckpoint, VariantIdentity, PatchVariant,
        Selection, Attempt, CostEvidence, Report, StagingPointer,
    )
}
