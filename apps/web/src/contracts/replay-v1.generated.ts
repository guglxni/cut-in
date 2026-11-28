// Generated from replay-v1.schema.json. Edit the Python records instead.

export type Arm = "baseline" | "full" | "selected" | "clean";
export type AttemptId = string;
export type MaxActions = number;
export type TimeoutSeconds = number;
export type CheckpointId = string | null;
export type ModelConfigId = string;
export type ObservedModel = string | null;
export type Result = ActiveAttempt | TerminalAttempt;
export type Status = "queued" | "running";
export type Grade = "resolved" | "unresolved" | "invalid" | "unavailable";
export type NetPatchDigest = string | null;
export type Status1 = "terminal";
export type RunId = string;
export type SchemaVersion = 1;
export type StartingVariantDigest = string | null;
export type TaskDigest = string;
export type TraceRefs = string[];
export type AttemptId1 = string;
export type Period = "baseline" | "prefix" | "continuation";
export type Price = SettledPrice | UnsettledPrice;
export type Amount = string;
export type Currency = string;
export type InvocationId = string;
export type LedgerRowId = string;
export type SettledAt = string;
export type Status2 = "settled";
export type TraceId = string;
export type Reason = string;
export type Status3 = "pending" | "unavailable" | "inconsistent";
export type SchemaVersion1 = 1;
export type ArtifactRef = string;
export type BaseDigest = string;
export type BoundsVersion = string;
export type CheapAttemptId = string;
export type CheckpointId1 = string;
export type DraftDigest = string;
export type GroupingVersion = string;
export type ImageDigest = string;
export type ObservedModel1 = string;
export type ProbeSuiteDigest = string;
export type SchemaVersion2 = 1;
export type SourceId = string;
export type TaskDigest1 = string;
export type ArtifactRef1 = string | null;
export type CheckoutDigest = string | null;
export type ElapsedMs = number | null;
export type BaseDigest1 = string;
export type CheckpointId2 = string;
/**
 * @maxItems 3
 */
export type GroupIds = [] | [string] | [string, string] | [string, string, string];
export type PatchDigest = string;
export type SchemaVersion3 = 1;
export type ProbeId = string;
export type Result1 = "pass" | "fail" | "invalid" | "flaky" | "unavailable";
export type Probes = ProbeResult[];
export type SchemaVersion4 = 1;
export type State = "measured" | "untested" | "invalid" | "unavailable";
export type VariantDigest = string;
export type ImageDigest1 = string;
export type ProbePolicyRef = string;
export type ProbeSuiteDigest1 = string;
export type ProbeSuiteId = string;
/**
 * @minItems 1
 */
export type Probes1 = [Probe, ...Probe[]];
export type BaseOutcome = "pass" | "fail";
export type DefinitionDigest = string;
export type Kind = "reproduction" | "preservation";
export type ProbeId1 = string;
export type RunnerVersion = string;
export type SchemaVersion5 = 1;
export type AdapterVersion = string;
export type BaseDigest2 = string;
export type ImageDigest2 = string;
export type Language = string;
export type ProbeSuiteId1 = string;
export type RunnerVersion1 = string;
export type SchemaVersion6 = 1;
export type SourceId1 = string;
export type TaskDigest2 = string;
export type TaskId = string;
export type VisiblePrompt = string;
export type AttemptRefs = string[];
export type CompleteCases = number;
export type CorpusDigest = string;
export type EligibleCases = number;
export type EvidenceRefs = string[];
export type PolicyDigest = string | null;
export type PriceRefs = string[];
export type ReportDigest = string;
export type RunnerVersion2 = string;
export type ScheduledCases = number;
export type SchemaVersion7 = 1;
export type CheckpointId3 = string;
export type ProbeMatrixDigest = string;
export type Result2 = SelectedVariant | Abstention;
export type ChangedLines = number;
export type RestoredProbes = number;
export type Status4 = "selected";
export type VariantDigest1 = string;
export type Reason1 = "no_improvement" | "ineligible" | "incomplete" | "full_only" | "equivalent";
export type Status5 = "abstained";
export type RuleDigest = string;
export type ScheduledVariants = number;
export type SchemaVersion8 = 1;
export type TestedVariants = number;
export type AgentVersion = string | null;
export type BaseCommit = string | null;
export type ClusterId = string;
export type Disposition = "qualified" | "ineligible" | "unavailable";
export type FixCommit = string | null;
export type Kind1 = "public_commit" | "consented_session" | "deployed_text" | "synthetic";
export type Rights = "approved" | "restricted" | "unverified";
export type SchemaVersion9 = 1;
export type SourceDigest = string;
export type SourceId2 = string;
export type SourceRef = string | null;
export type ActivePolicyDigest = string;
export type Decision = "applied" | "blocked" | "insufficient_evidence" | "uninitialized";
export type EvidenceDigest = string | null;
export type ReceiptRef = string | null;
export type ReferencePolicyDigest = string;
export type Revision = number;
export type RuleDigest1 = string | null;
export type SchemaVersion10 = 1;
export type Target = string;

export interface ReplayRecords {
  Attempt: Attempt;
  CostEvidence: CostEvidence;
  DraftCheckpoint: DraftCheckpoint;
  PatchVariant: PatchVariant;
  ProbeSuite: ProbeSuite;
  PublicTask: PublicTask;
  Report: Report;
  Selection: Selection;
  Source: Source;
  StagingPointer: StagingPointer;
  VariantIdentity: VariantIdentity;
}
export interface Attempt {
  arm: Arm;
  attempt_id: AttemptId;
  bounds: AttemptBounds;
  checkpoint_id: CheckpointId;
  model_config_id: ModelConfigId;
  observed_model: ObservedModel;
  result: Result;
  run_id: RunId;
  schema_version: SchemaVersion;
  starting_variant_digest: StartingVariantDigest;
  task_digest: TaskDigest;
  trace_refs: TraceRefs;
}
export interface AttemptBounds {
  max_actions: MaxActions;
  timeout_seconds: TimeoutSeconds;
}
export interface ActiveAttempt {
  status: Status;
}
export interface TerminalAttempt {
  grade: Grade;
  net_patch_digest: NetPatchDigest;
  status: Status1;
}
export interface CostEvidence {
  attempt_id: AttemptId1;
  period: Period;
  price: Price;
  schema_version: SchemaVersion1;
}
export interface SettledPrice {
  amount: Amount;
  currency: Currency;
  invocation_id: InvocationId;
  ledger_row_id: LedgerRowId;
  settled_at: SettledAt;
  status: Status2;
  trace_id: TraceId;
}
export interface UnsettledPrice {
  reason: Reason;
  status: Status3;
}
export interface DraftCheckpoint {
  artifact_ref: ArtifactRef;
  base_digest: BaseDigest;
  bounds_version: BoundsVersion;
  cheap_attempt_id: CheapAttemptId;
  checkpoint_id: CheckpointId1;
  draft_digest: DraftDigest;
  grouping_version: GroupingVersion;
  image_digest: ImageDigest;
  observed_model: ObservedModel1;
  probe_suite_digest: ProbeSuiteDigest;
  schema_version: SchemaVersion2;
  source_id: SourceId;
  task_digest: TaskDigest1;
}
export interface PatchVariant {
  artifact_ref: ArtifactRef1;
  checkout_digest: CheckoutDigest;
  elapsed_ms: ElapsedMs;
  identity: VariantIdentity;
  probes: Probes;
  schema_version: SchemaVersion4;
  state: State;
  variant_digest: VariantDigest;
}
export interface VariantIdentity {
  base_digest: BaseDigest1;
  checkpoint_id: CheckpointId2;
  group_ids: GroupIds;
  patch_digest: PatchDigest;
  schema_version: SchemaVersion3;
}
export interface ProbeResult {
  probe_id: ProbeId;
  result: Result1;
}
export interface ProbeSuite {
  image_digest: ImageDigest1;
  probe_policy_ref: ProbePolicyRef;
  probe_suite_digest: ProbeSuiteDigest1;
  probe_suite_id: ProbeSuiteId;
  probes: Probes1;
  runner_version: RunnerVersion;
  schema_version: SchemaVersion5;
}
export interface Probe {
  base_outcome: BaseOutcome;
  definition_digest: DefinitionDigest;
  kind: Kind;
  probe_id: ProbeId1;
}
export interface PublicTask {
  adapter_version: AdapterVersion;
  base_digest: BaseDigest2;
  bounds: AttemptBounds;
  image_digest: ImageDigest2;
  language: Language;
  probe_suite_id: ProbeSuiteId1;
  runner_version: RunnerVersion1;
  schema_version: SchemaVersion6;
  source_id: SourceId1;
  task_digest: TaskDigest2;
  task_id: TaskId;
  visible_prompt: VisiblePrompt;
}
export interface Report {
  attempt_refs: AttemptRefs;
  complete_cases: CompleteCases;
  corpus_digest: CorpusDigest;
  eligible_cases: EligibleCases;
  evidence_refs: EvidenceRefs;
  policy_digest: PolicyDigest;
  price_refs: PriceRefs;
  report_digest: ReportDigest;
  runner_version: RunnerVersion2;
  scheduled_cases: ScheduledCases;
  schema_version: SchemaVersion7;
}
export interface Selection {
  checkpoint_id: CheckpointId3;
  probe_matrix_digest: ProbeMatrixDigest;
  result: Result2;
  rule_digest: RuleDigest;
  scheduled_variants: ScheduledVariants;
  schema_version: SchemaVersion8;
  tested_variants: TestedVariants;
}
export interface SelectedVariant {
  changed_lines: ChangedLines;
  restored_probes: RestoredProbes;
  status: Status4;
  variant_digest: VariantDigest1;
}
export interface Abstention {
  reason: Reason1;
  status: Status5;
}
export interface Source {
  agent_version: AgentVersion;
  base_commit: BaseCommit;
  cluster_id: ClusterId;
  disposition: Disposition;
  fix_commit: FixCommit;
  kind: Kind1;
  rights: Rights;
  schema_version: SchemaVersion9;
  source_digest: SourceDigest;
  source_id: SourceId2;
  source_ref: SourceRef;
}
export interface StagingPointer {
  active_policy_digest: ActivePolicyDigest;
  decision: Decision;
  evidence_digest: EvidenceDigest;
  receipt_ref: ReceiptRef;
  reference_policy_digest: ReferencePolicyDigest;
  revision: Revision;
  rule_digest: RuleDigest1;
  schema_version: SchemaVersion10;
  target: Target;
}
