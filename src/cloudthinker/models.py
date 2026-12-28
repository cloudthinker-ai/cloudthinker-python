from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal
from uuid import UUID

from cloudthinker._model import Model
from pydantic import AwareDatetime, ConfigDict, Field, RootModel


class AffectedService(Model):
    name: str
    external_id: str | None = None


class ApiFieldError(Model):
    path: list[str | int]
    code: str
    message: str


class ApprovalAction(Model):
    tool: Annotated[str | None, Field(description="Agent tool, for chat and Agent CLI requests.")]
    summary: Annotated[str, Field(description="One line: what runs if approved.")]


class Reason(RootModel[str]):
    root: Annotated[str, Field(description="Why. Required to deny.", max_length=1000, min_length=1)]


class ApprovalDecisionCreate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    decision: Annotated[Literal["approve", "deny"] | str, Field(title="ApprovalDecision")]
    reason: Annotated[Reason | None, Field(description="Why. Required to deny.")] = None


class CausalGraphEdge(Model):
    source_node_id: str
    target_node_id: str
    relation: Literal["triggered", "exposed", "caused", "resulted_in", "recovered_by"] | str


class CausalGraphNode(Model):
    node_id: str
    kind: Literal["trigger", "contributing_factor", "root_cause", "impact", "recovery"] | str
    label: str


class Agent(RootModel[str]):
    root: Annotated[
        str,
        Field(
            description="Run a custom agent of this workspace, by its id or alias. Omit to use the default agent.",
            max_length=255,
            min_length=1,
        ),
    ]


class ChatRunCreate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    prompt: Annotated[
        str, Field(description="What to ask CloudThinker.", max_length=50000, min_length=1)
    ]
    conversation_id: Annotated[
        UUID | None, Field(description="Continue this conversation. Omit to start a new one.")
    ] = None
    when_busy: Annotated[
        Literal["steer", "fail"] | str | None,
        Field(
            description="What to do when a reply is already running in `conversation_id`. `steer` adds the prompt to that run and returns it. Omitting the field does the same. `fail` returns `conversation_busy`. If the run ends before it reads the prompt, a new run starts and is returned. A running reply that you did not start with the same token role always returns `conversation_busy`."
        ),
    ] = None
    agent: Annotated[
        Agent | None,
        Field(
            description="Run a custom agent of this workspace, by its id or alias. Omit to use the default agent."
        ),
    ] = None


class ChatRunSummary(Model):
    id: UUID
    conversation_id: UUID | None
    status: Annotated[
        Literal["pending", "running", "succeeded", "failed", "required_approval", "cancelled"]
        | str,
        Field(title="ChatRunStatus"),
    ]
    prompt_preview: str | None
    url: str | None
    created_at: AwareDatetime


class CodeAuditFindingSourceRef(Model):
    source: Annotated[
        Literal["sast", "security_review"] | str, Field(title="CodeAuditFindingSource")
    ]
    engine_id: str | None
    rule_id: str | None


class CodeAuditStatusCounts(Model):
    confirmed: int
    needs_verification: int
    false_positive: int
    fixed: int
    fixed_undetected: int
    dismissed: int
    total: int


class CodeAuditSummary(Model):
    id: UUID
    status: Annotated[
        Literal[
            "static_running",
            "static_complete",
            "verification_running",
            "complete",
            "failed",
            "partial",
            "verification_pending",
        ]
        | str,
        Field(title="CodeAuditStatus"),
    ]
    head_sha: str
    base_sha: str | None
    candidate_count: int
    confirmed_count: int | None
    failure_message: str | None
    started_at: AwareDatetime
    finished_at: AwareDatetime | None
    published_at: AwareDatetime | None


class ConnectionLocation(Model):
    key: str
    value: str


class GcpKeylessSetupInfo(Model):
    available: bool
    aws_account_id: str | None = None
    pool_id: str | None = None
    provider_id: str | None = None
    service_account_id: str | None = None
    session_arn: str | None = None
    subject: str | None = None
    attribute_mapping: str | None = None
    attribute_condition: str | None = None


class ConnectionTool(Model):
    name: str
    enabled: bool
    approval: Annotated[bool, Field(description="True when each call needs a person's approval.")]


class CostMonth(Model):
    spend: Annotated[str, Field(description="Spend so far.")]
    forecast: Annotated[str | None, Field(description="Decimal amount as a string, in `currency`.")]
    credits: Annotated[str, Field(description="Credits applied.")]
    billed: Annotated[str, Field(description="Net billed.")]


class CostServiceRow(Model):
    service: str
    spend_last_month: Annotated[
        str, Field(description="Decimal amount as a string, in `currency`.")
    ]
    percent_of_bill: float
    mom_delta_pct: float | None


class CostTopServices(Model):
    year_month: date
    total_last_month: Annotated[
        str, Field(description="Decimal amount as a string, in `currency`.")
    ]
    rows: list[CostServiceRow]


class OptimizeIssueStateFilter(RootModel[Literal["open", "closed", "all"] | str]):
    root: Annotated[Literal["open", "closed", "all"] | str, Field(title="OptimizeIssueStateFilter")]


class OptimizeKindTotal(Model):
    kind: Annotated[
        Literal["saving", "change", "limit", "setup"] | str,
        Field(
            description="`saving` cuts cost, `change` is spend that moved, `limit` is spend over a set limit, `setup` is a gap in cost setup.",
            title="OptimizeIssueKind",
        ),
    ]
    count: Annotated[int, Field(description="Open Issues of this kind.")]
    amount: Annotated[
        str, Field(description="Decimal amount as a string. Sum of their impact, in `unit`.")
    ]
    unit: Annotated[
        Literal["usd_month", "usd_extra", "usd_over", "usd_affected"] | str,
        Field(
            description="`usd_month` saved each month (Saving), `usd_extra` spent above normal (Change), `usd_over` above the limit (Limit), `usd_affected` spend the gap touches (Setup). Only `usd_month` adds up to savings.",
            title="OptimizeImpactUnit",
        ),
    ]
    impact: Annotated[str, Field(description="`amount` as readable text.")]


class CyberApiCapture(Model):
    caption: str
    request: str
    response: str
    request_truncated: bool
    response_truncated: bool


class CyberEvidence(Model):
    kind: str
    caption: str
    url: str | None


class CyberFixPullRequest(Model):
    url: str
    provider: str
    repository_name: str
    branch: str
    commit_sha: str | None


class CyberScope(Model):
    include: list[str]
    exclude: list[str]


class IncidentQueueState(Model):
    bucket: Annotated[
        Literal["ai_handling", "needs_decision", "not_started", "resolved", "dismissed", "triaged"]
        | str,
        Field(title="IncidentQueueBucket"),
    ]
    reason: Annotated[
        Literal[
            "no_action_needed",
            "issue",
            "inconclusive",
            "investigating",
            "verdict_ready",
            "human_input_required",
            "on_hold",
            "investigation_failed",
            "investigation_cancelled",
            "result_ready",
            "queued",
            "ready_to_investigate",
            "missing_run",
            "resolved",
            "auto_resolved",
            "false_alarm",
        ]
        | str,
        Field(title="IncidentQueueReason"),
    ]
    since_at: AwareDatetime


class IncidentRef(Model):
    id: UUID
    title: str
    status: str
    severity: str


class InvestigationStepProof(Model):
    tool_call_id: str
    tool: str
    ran_at: AwareDatetime


class ReleaseChangelogItem(Model):
    iid: str
    title: str
    url: str
    review_id: UUID | None


class ReleaseChangelogSection(Model):
    group: Annotated[
        Literal["breaking", "feature", "fix", "dependency", "infrastructure", "maintenance"] | str,
        Field(title="ReleaseChangelogGroup"),
    ]
    label: str
    count: int
    items: list[ReleaseChangelogItem]


class ReleaseNextAction(Model):
    action_key: str
    tier: Annotated[
        Literal["blocking", "recommended", "monitor"] | str, Field(title="ReleaseActionTiming")
    ]
    label: str
    action: str
    reason: str
    factor_key: (
        Literal[
            "security_and_access",
            "payment_and_entitlements",
            "data_and_migrations",
            "review_assurance",
            "rollback_safety",
            "blast_radius",
            "public_api_contract",
            "infrastructure_and_deployment",
            "dependency_change",
        ]
        | str
        | None
    )
    state: Annotated[Literal["open", "done", "dismissed"] | str, Field(title="ReleaseActionState")]


class ReleaseRiskFactor(Model):
    key: Annotated[
        Literal[
            "security_and_access",
            "payment_and_entitlements",
            "data_and_migrations",
            "review_assurance",
            "rollback_safety",
            "blast_radius",
            "public_api_contract",
            "infrastructure_and_deployment",
            "dependency_change",
        ]
        | str,
        Field(title="ReleaseFactorKey"),
    ]
    label: str
    level: Annotated[Literal["blocking", "watch"] | str, Field(title="ReleaseFactorLevel")]
    evidence: str
    mitigation: str
    settled: bool
    cited_merge_requests: list[str]


class ReleaseSummaryText(Model):
    headline: str
    details: list[str]


class RemediationSuggestion(Model):
    title: str
    description: str
    priority: Annotated[
        Literal["critical", "high", "medium", "low"] | str, Field(title="RemediationPriority")
    ]
    causal_relationship: Literal["mitigation", "addresses_root_cause", "follow_up"] | str


class ReviewFinding(Model):
    id: UUID
    review_id: UUID | None
    index: int
    severity: Annotated[str, Field(description="`critical`, `high`, `medium` or `low`.")]
    category: str | None
    specialist: str | None
    file_path: str | None
    line_number: int | None
    side: str | None
    title: str
    description: str
    suggested_fix: str | None
    resolved: bool
    resolved_at: AwareDatetime | None
    withdrawn: Annotated[
        bool, Field(description="The agent accepted a rebuttal and retracted this finding.")
    ]
    acknowledged: Annotated[
        bool, Field(description="The developer accepted the finding and kept the code as it is.")
    ]
    publication_status: Literal["pending", "posted", "failed", "unknown"] | str | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


class ReviewFindingPage(Model):
    items: list[ReviewFinding]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class ReviewIssueStateFilter(RootModel[Literal["open", "closed", "all"] | str]):
    root: Annotated[Literal["open", "closed", "all"] | str, Field(title="ReviewIssueStateFilter")]


class ReviewRun(Model):
    review_id: UUID
    conversation_id: UUID
    number: int
    message: str


class ReviewRunCreate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    depth: Annotated[Literal["standard", "ultra"] | str | None, Field(title="ReviewDepth")] = None


class ReviewSeverityCounts(Model):
    critical: int
    high: int
    medium: int
    low: int


class SeverityCounts(Model):
    critical: int
    high: int
    medium: int
    low: int
    info: int


class SignalClusterRef(Model):
    cluster_id: UUID
    technique: str
    confidence: float
    signal_count: int


class SignalResource(Model):
    provider: str | None
    service: str | None
    id: str | None
    name: str | None = None
    parent_id: str | None = None
    tags: dict[str, Any] | None = None


class Token(Model):
    token_id: Annotated[UUID | None, Field(description="Null for a browser session.")]
    user_id: UUID
    client: Literal["mcp", "cli", "sdk", "web", "machine"] | str
    role: Literal["VIEWER", "DEVELOPER", "ADMIN"] | str
    permissions: Annotated[
        list[str],
        Field(
            description="Workspace permissions this token can use now: its role's permissions that your workspace role also holds."
        ),
    ]
    scopes: Annotated[list[str], Field(deprecated=True, description="Same as permissions.")]
    workspace_ids: Annotated[
        list[UUID], Field(description="Workspaces this token may name in a path.")
    ]
    expires_at: AwareDatetime | None
    service_account_id: Annotated[
        UUID | None, Field(description="Machine account identity; null for a human token.")
    ] = None


class TranscriptSummary(Model):
    messages: int
    tool_calls: int
    failed_messages: int
    tokens: int | None
    credits: float | None


class TranscriptToolCall(Model):
    id: UUID
    tool_call_id: str | None
    position: int
    name: str
    runtime_seconds: float | None
    completed: bool
    approval_status: str | None


class SignalKeyField(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    label: Annotated[str, Field(description="Field name, such as `Source IP`.")]
    value: Annotated[str, Field(description="Field value taken from the signal.")]


class ReleaseScope(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    commits: Annotated[int, Field(description="Commits in the release range.")]
    merge_requests: Annotated[
        int | None,
        Field(description="Merged changes in the range; null when the code host did not say."),
    ]
    files: Annotated[int, Field(description="Files changed in the range.")]
    lines_added: Annotated[
        int | None, Field(description="Lines added; null when the code host did not say.")
    ]
    lines_deleted: Annotated[
        int | None, Field(description="Lines deleted; null when the code host did not say.")
    ]
    truncated: Annotated[
        bool, Field(description="True when the range was too large to read in full.")
    ]


class ReleasePipeline(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(description="CI pipeline id in CloudThinker.")]
    status: Annotated[str, Field(description="Pipeline status as the code host reports it.")]
    url: Annotated[str | None, Field(description="Link to the pipeline on the code host.")]
    duration_seconds: Annotated[
        int | None, Field(description="How long the pipeline ran, in seconds.")
    ]


class EventRef(Model):
    id: UUID
    path: Annotated[
        str,
        Field(
            description="API path of the resource, relative to the server URL. GET it for the details."
        ),
    ]


class Event(Model):
    id: Annotated[UUID, Field(description="Stable per event; use it to drop duplicate deliveries.")]
    type: Annotated[str, Field(description="One of `EventType`, or `ping` for a test.")]
    created_at: AwareDatetime
    workspace_id: UUID
    data: EventRef | None


class EventEndpoint(Model):
    id: UUID
    url: Annotated[str, Field(description="HTTPS address that receives events.")]
    description: str | None
    event_types: Annotated[
        list[
            Literal[
                "incident.opened",
                "incident.status_changed",
                "incident.resolved",
                "investigation.completed",
                "fix.proposed",
                "approval.requested",
                "run.finished",
            ]
            | str
        ],
        Field(description="Events sent to this endpoint."),
    ]
    enabled: bool
    created_at: AwareDatetime
    updated_at: AwareDatetime


class EventEndpointCreated(Model):
    id: UUID
    url: Annotated[str, Field(description="HTTPS address that receives events.")]
    description: str | None
    event_types: Annotated[
        list[
            Literal[
                "incident.opened",
                "incident.status_changed",
                "incident.resolved",
                "investigation.completed",
                "fix.proposed",
                "approval.requested",
                "run.finished",
            ]
            | str
        ],
        Field(description="Events sent to this endpoint."),
    ]
    enabled: bool
    created_at: AwareDatetime
    updated_at: AwareDatetime
    secret: Annotated[str, Field(description="Signing secret, starting `whsec_`. Shown only once.")]


class EventEndpointCreate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    url: Annotated[str, Field(description="Public HTTPS address.", max_length=2048, min_length=1)]
    description: Annotated[str | None, Field(max_length=500)] = None
    event_types: Annotated[
        list[
            Literal[
                "incident.opened",
                "incident.status_changed",
                "incident.resolved",
                "investigation.completed",
                "fix.proposed",
                "approval.requested",
                "run.finished",
            ]
            | str
        ],
        Field(min_length=1),
    ]
    enabled: bool = True


class EventEndpointUpdate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    url: Annotated[str | None, Field(max_length=2048, min_length=1)] = None
    description: Annotated[str | None, Field(max_length=500)] = None
    event_types: Annotated[
        list[
            Literal[
                "incident.opened",
                "incident.status_changed",
                "incident.resolved",
                "investigation.completed",
                "fix.proposed",
                "approval.requested",
                "run.finished",
            ]
            | str
        ]
        | None,
        Field(min_length=1),
    ] = None
    enabled: bool | None = None


class EventEndpointPage(Model):
    items: list[EventEndpoint]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class EventDelivery(Model):
    id: UUID
    event_id: UUID
    event_type: str
    status: Annotated[
        Literal["pending", "delivered", "failed"] | str, Field(title="EventDeliveryStatus")
    ]
    attempts: int
    next_attempt_at: Annotated[
        AwareDatetime | None, Field(description="Next try while the delivery is pending.")
    ]
    last_status_code: int | None
    last_error: str | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


class EventDeliveryPage(Model):
    items: list[EventDelivery]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class AuditEvent(Model):
    id: UUID
    workspace_id: Annotated[UUID | None, Field(description="Null for an organization-level event.")]
    actor_type: Annotated[
        Literal["USER", "AGENT", "SYSTEM", "SERVICE_ACCOUNT"] | str, Field(title="AuditActorType")
    ]
    actor_id: UUID | None
    actor_name: str
    action_category: Annotated[
        Literal[
            "AGENT",
            "AGENT_POLICY",
            "ALERT",
            "APPROVAL",
            "ARTIFACT",
            "APPSEC",
            "ASSESSMENT",
            "BILLING",
            "CHAT",
            "CLOUDKEEPERS",
            "CODE_REVIEW",
            "COMMAND",
            "CONNECTION",
            "COSTOPS",
            "INCIDENT",
            "KNOWLEDGE",
            "NOTIFICATION",
            "PLAN",
            "PULSE",
            "RECOMMENDATION",
            "RESOURCE",
            "SECURITY",
            "SKILL",
            "TASK",
            "TOPOLOGY",
            "USER_MANAGEMENT",
            "WEBHOOK",
            "WORKSPACE",
        ]
        | str,
        Field(title="AuditActionCategory"),
    ]
    action: str
    outcome: Annotated[Literal["SUCCESS", "FAILURE", "PENDING"] | str, Field(title="AuditOutcome")]
    severity: Annotated[
        Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] | str, Field(title="AuditSeverity")
    ]
    resource_type: str
    resource_id: str | None
    resource_name: str | None
    summary: str
    ip_address: str | None
    created_at: AwareDatetime


class AuditEventPage(Model):
    items: list[AuditEvent]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class UsageDay(Model):
    day: Annotated[date, Field(description="UTC day.")]
    workspace_id: UUID
    workspace_name: str
    feature: Annotated[
        str, Field(description="Feature that spent the credits, such as `Chat` or `CodeReview`.")
    ]
    credits_used: Annotated[float, Field(ge=0.0)]


class Usage(Model):
    since: date
    until: date
    items: list[UsageDay]


class InvestigationHypothesis(Model):
    id: Annotated[str, Field(description="Hypothesis id, stable within the investigation.")]
    statement: Annotated[str, Field(description="What the hypothesis claims.")]
    status: Annotated[
        Literal["supported", "ruled_out", "open"] | str, Field(title="HypothesisStatus")
    ]


class InvestigationVerdict(Model):
    root_cause: Annotated[str | None, Field(description="The root cause in one short sentence.")]
    confidence: Annotated[
        Literal["confirmed", "probable", "possible", "undetermined"] | str,
        Field(title="AssessmentEvidence"),
    ]
    confidence_basis: Annotated[
        str | None, Field(description="The evidence the confidence rests on.")
    ]
    hypotheses: list[InvestigationHypothesis]


class InvestigationRun(Model):
    id: UUID
    incident_id: UUID
    status: Annotated[
        Literal["queued", "running", "completed", "failed", "cancelled"] | str,
        Field(title="InvestigationRunStatus"),
    ]
    started_at: AwareDatetime | None
    ended_at: AwareDatetime | None
    url: Annotated[str, Field(description="Link to the investigation in CloudThinker.")]


class SignalCreateResource(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[
        str,
        Field(
            description="Provider id of the resource, such as an ARN.", max_length=500, min_length=1
        ),
    ]
    type: Annotated[
        str | None,
        Field(description="Kind of resource, such as `ec2` or `deployment`.", max_length=100),
    ] = None
    name: Annotated[str | None, Field(description="Readable resource name.", max_length=500)] = None


class SignalCreate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    source: Annotated[
        str,
        Field(
            description="System that raised the signal, such as `datadog` or `ci`.",
            max_length=100,
            min_length=1,
        ),
    ]
    type: Annotated[
        str,
        Field(
            description="Event type as the source names it, such as `alert` or `deploy`.",
            max_length=100,
            min_length=1,
        ),
    ]
    title: Annotated[str, Field(max_length=500, min_length=1)]
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str, Field(title="Severity")
    ]
    occurred_at: Annotated[
        AwareDatetime, Field(description="When the event happened at the source, with a time zone.")
    ]
    resource: Annotated[
        SignalCreateResource | None, Field(description="The resource the signal is about.")
    ] = None
    description: Annotated[str | None, Field(max_length=10000)] = None
    dedup_key: Annotated[
        str | None,
        Field(
            description="Signals from the same source with the same key are merged into one.",
            max_length=255,
            min_length=1,
        ),
    ] = None
    attributes: Annotated[
        dict[str, Any] | None, Field(description="Extra key-value details about the event.")
    ] = None


class SignalAccepted(Model):
    id: Annotated[
        UUID | None,
        Field(description="Id of the stored signal, or of the signal this one merged into."),
    ]
    deduplicated: Annotated[
        bool, Field(description="True when the signal merged into one CloudThinker already had.")
    ]


class Fix(Model):
    id: str
    source: Annotated[
        Literal["incident_remediation", "infra_change"] | str, Field(title="FixSource")
    ]
    title: str
    description: str
    status: Annotated[
        Literal[
            "proposed",
            "approved",
            "applying",
            "applied",
            "verified",
            "declined",
            "failed",
            "cancelled",
        ]
        | str,
        Field(title="FixStatus"),
    ]
    incident_id: Annotated[UUID | None, Field(description="Set for `incident_remediation` fixes.")]
    drift_id: Annotated[UUID | None, Field(description="Set for `infra_change` fixes.")]
    change_request_url: Annotated[
        str | None,
        Field(description="Merge or pull request that carries the change, when there is one."),
    ]
    created_at: AwareDatetime
    updated_at: AwareDatetime
    url: Annotated[str, Field(description="Link to the fix in CloudThinker.")]


class FixPage(Model):
    items: list[Fix]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class RunTypeModes(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    chat: Annotated[
        Literal[
            "manual",
            "auto_rules_ask_me",
            "auto_rules_refuse",
            "auto_rules_ai_ask_me",
            "auto_rules_ai_refuse",
        ]
        | str
        | None,
        Field(description="Mode for Chat runs. Null follows the default."),
    ] = None
    resolve: Annotated[
        Literal[
            "manual",
            "auto_rules_ask_me",
            "auto_rules_refuse",
            "auto_rules_ai_ask_me",
            "auto_rules_ai_refuse",
        ]
        | str
        | None,
        Field(description="Mode for Resolve runs. Null follows the default."),
    ] = None
    optimize: Annotated[
        Literal[
            "manual",
            "auto_rules_ask_me",
            "auto_rules_refuse",
            "auto_rules_ai_ask_me",
            "auto_rules_ai_refuse",
        ]
        | str
        | None,
        Field(description="Mode for Optimize runs. Null follows the default."),
    ] = None
    automations: Annotated[
        Literal[
            "manual",
            "auto_rules_ask_me",
            "auto_rules_refuse",
            "auto_rules_ai_ask_me",
            "auto_rules_ai_refuse",
        ]
        | str
        | None,
        Field(description="Mode for Automations. Null uses `auto_rules_ai_refuse`."),
    ] = None
    review: Annotated[
        Literal[
            "manual",
            "auto_rules_ask_me",
            "auto_rules_refuse",
            "auto_rules_ai_ask_me",
            "auto_rules_ai_refuse",
        ]
        | str
        | None,
        Field(description="Mode for Review runs. Null follows the default."),
    ] = None


class ApprovalModeSettings(Model):
    run_types: Annotated[RunTypeModes, Field(description="Approval mode set per run type.")]
    ai_judgment_in_conversations: Annotated[
        bool, Field(description="Whether a conversation may pick a mode that uses AI judgment.")
    ]


class ApprovalModeSettingsUpdate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    run_types: Annotated[
        RunTypeModes | None,
        Field(
            description="Run types to change. Omit a run type to keep it; send null to reset it."
        ),
    ] = None
    ai_judgment_in_conversations: Annotated[
        bool | None,
        Field(description="Whether a conversation may pick a mode that uses AI judgment."),
    ] = None


class PolicyRule(Model):
    id: UUID
    status: Annotated[
        Literal["proposed", "active", "dismissed", "withdrawn", "replaced"] | str,
        Field(title="PolicyRuleStatus"),
    ]
    effect: Annotated[
        Literal["allow", "require_approval", "deny"] | str, Field(title="PolicyRuleEffect")
    ]
    sentence: Annotated[str, Field(description="The Rule in one plain sentence.")]
    description: str
    connector: Annotated[str, Field(description="Connection prefix, or `*` for any.")]
    operations: list[str]
    access_classes: list[str]
    connection_aliases: list[str]
    applies_to: Annotated[
        list[Literal["chat", "resolve", "optimize", "automations", "review"] | str],
        Field(description="Run types this Rule covers. Empty covers all."),
    ]
    expires_at: AwareDatetime | None
    source: Annotated[
        Literal["human", "agent_proposal", "runbook", "legacy", "system", "grant", "template"]
        | str,
        Field(title="PolicyRuleSource"),
    ]
    proposal_reason: Annotated[
        str | None, Field(description="Why an agent proposed this Rule, if one did.")
    ]
    replaces: Annotated[UUID | None, Field(description="The Rule this one replaced, if any.")]
    accepted_by: UUID | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


class PolicyRulePage(Model):
    items: list[PolicyRule]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class PolicyRuleUpdate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    status: Annotated[
        Literal["active", "dismissed"] | str | None,
        Field(
            description="`active` accepts a proposed Rule or restores a dismissed one; `dismissed` dismisses or turns off."
        ),
    ] = None
    confirm_risky: Annotated[
        bool, Field(description="Confirm restoring a Rule that allows risky writes.")
    ] = False
    effect: Literal["allow", "require_approval", "deny"] | str | None = None
    connector: Annotated[str | None, Field(max_length=255, min_length=1)] = None
    operations: Annotated[list[str] | None, Field(min_length=1)] = None
    access_classes: list[str] | None = None
    connection_aliases: list[str] | None = None
    applies_to: (
        list[Literal["chat", "resolve", "optimize", "automations", "review"] | str] | None
    ) = None
    description: Annotated[str | None, Field(max_length=500)] = None
    expires_in_hours: Annotated[
        int | None,
        Field(description="New lifetime from now. Omit to keep the current window.", ge=1),
    ] = None


class GuardrailPattern(Model):
    id: str
    label: str
    kind: Annotated[
        str,
        Field(
            description="The category agents see in place of a matched value: lowercase words joined by single hyphens. Built-in kinds are refused."
        ),
    ]
    regex: str
    enabled: Annotated[bool, Field(description="Whether detection uses this pattern.")]
    created_by: UUID
    created_at: AwareDatetime


class GuardrailPatternPage(Model):
    items: list[GuardrailPattern]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class GuardrailPatternCreate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    label: Annotated[str, Field(max_length=200, min_length=1)]
    kind: Annotated[
        str,
        Field(
            description="The category agents see in place of a matched value: lowercase words joined by single hyphens. Built-in kinds are refused.",
            max_length=32,
            min_length=1,
        ),
    ]
    regex: Annotated[str, Field(max_length=512, min_length=1)]


class GuardrailPatternUpdate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    label: Annotated[str | None, Field(max_length=200, min_length=1)] = None
    regex: Annotated[str | None, Field(max_length=512, min_length=1)] = None
    enabled: Annotated[bool | None, Field(description="Turn the pattern off or back on.")] = None


class IncidentVerdict(Model):
    verdict: Annotated[
        InvestigationVerdict | None,
        Field(description="The typed verdict of the investigation; null until one is reached."),
    ]


class EventEndpointSecret(Model):
    id: UUID
    secret: Annotated[
        str, Field(description="New signing secret, starting `whsec_`. Shown only once.")
    ]
    previous_secret_expires_at: Annotated[
        AwareDatetime,
        Field(description="Until this time each event is also signed with the previous secret."),
    ]


class Agent1(Model):
    id: Annotated[UUID, Field(description="Agent id.")]
    alias: Annotated[str, Field(description="Short handle to pass in `chat.runs.create.agent`.")]
    title: Annotated[str, Field(description="Display name.")]
    role: Annotated[str, Field(description="What this agent specializes in.")]
    type: Annotated[
        Literal["default", "custom"] | str,
        Field(
            description="`default` for a built-in CloudThinker agent, `custom` for a workspace agent.",
            title="AgentType",
        ),
    ]
    is_manager: Annotated[bool, Field(description="True for the primary workspace manager agent.")]
    active: Annotated[bool, Field(description="True when the agent is enabled in this workspace.")]
    available: Annotated[
        bool, Field(description="True when the agent can currently run in this workspace.")
    ]
    unavailable_reason: Annotated[
        str | None, Field(description="Why the agent cannot run right now; null when available.")
    ]


class AgentPage(Model):
    items: list[Agent1]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class Tag(RootModel[str]):
    root: Annotated[
        str,
        Field(
            description="Tag to audit, such as `v0.2.0`. It must be the tag the CI job runs for. Provide exactly one of `tag`, `branch`, or `pull_request`.",
            max_length=255,
            min_length=1,
        ),
    ]


class Branch(RootModel[str]):
    root: Annotated[
        str,
        Field(
            description="Branch to audit, such as `main` or `feat/login`. It must be the branch the CI job runs for. Provide exactly one of `tag`, `branch`, or `pull_request`.",
            max_length=255,
            min_length=1,
        ),
    ]


class PullRequest(RootModel[int]):
    root: Annotated[
        int,
        Field(
            description="Pull request number (GitHub) or merge request IID (GitLab) to audit. It must match the PR or MR the CI job runs for. Provide exactly one of `tag`, `branch`, or `pull_request`.",
            ge=1,
            le=2147483647,
        ),
    ]


class CodeAuditStart(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    repository: Annotated[
        str,
        Field(
            description="Repository path as the provider shows it: `owner/name` on GitHub, `group/project` on GitLab. It must be the repository the CI job runs in.",
            max_length=512,
            min_length=1,
        ),
    ]
    tag: Annotated[
        Tag | None,
        Field(
            description="Tag to audit, such as `v0.2.0`. It must be the tag the CI job runs for. Provide exactly one of `tag`, `branch`, or `pull_request`."
        ),
    ] = None
    branch: Annotated[
        Branch | None,
        Field(
            description="Branch to audit, such as `main` or `feat/login`. It must be the branch the CI job runs for. Provide exactly one of `tag`, `branch`, or `pull_request`."
        ),
    ] = None
    pull_request: Annotated[
        PullRequest | None,
        Field(
            description="Pull request number (GitHub) or merge request IID (GitLab) to audit. It must match the PR or MR the CI job runs for. Provide exactly one of `tag`, `branch`, or `pull_request`."
        ),
    ] = None


class CodeAuditStarted(Model):
    id: Annotated[UUID, Field(description="Audit id. Poll `cyber.audits.get` with it.")]
    status: Annotated[
        Literal[
            "static_running",
            "static_complete",
            "verification_running",
            "complete",
            "failed",
            "partial",
            "verification_pending",
        ]
        | str,
        Field(title="CodeAuditStatus"),
    ]
    head_sha: Annotated[
        str, Field(description="Commit the ref resolved to; the audit reads only this commit.")
    ]


class ConnectionTarget(Model):
    connection_id: UUID
    prefix: str
    alias: str
    execution_method: str
    read_enabled: bool
    write_enabled: bool
    read_only: bool
    read_only_reason: str | None = None
    disabled_read_tool: str | None = None
    disabled_write_tool: str | None = None
    status: str


class ConnectionTargetList(Model):
    items: list[ConnectionTarget]


class ConnectionReadCreate(Model):
    targets: Annotated[
        list[str],
        Field(
            description="Explicit Connection prefixes to read from.", max_length=20, min_length=1
        ),
    ]
    script: Annotated[
        str,
        Field(
            description="Read-only command or script to run in the sandbox.",
            max_length=65536,
            min_length=1,
        ),
    ]
    timeout: Annotated[int, Field(ge=1, le=600)] = 120
    run_in_background: bool = False


class ConnectionWriteCreate(Model):
    targets: Annotated[
        list[str],
        Field(description="Explicit Connection prefixes to modify.", max_length=20, min_length=1),
    ]
    script: Annotated[
        str,
        Field(
            description="Write command or script to run in the sandbox.",
            max_length=65536,
            min_length=1,
        ),
    ]
    reasoning: Annotated[
        str,
        Field(
            description="Why this write is needed. Shown to workspace approvers.",
            max_length=4000,
            min_length=1,
        ),
    ]
    timeout: Annotated[int, Field(ge=1, le=600)] = 120
    run_in_background: bool = False


class ConnectionWriteResume(Model):
    payload_digest: Annotated[
        str | None,
        Field(
            description="Optional digest check matching the approved write payload.", max_length=128
        ),
    ] = None


class ConnectionExecution(Model):
    id: UUID
    workspace_id: UUID
    scope_id: UUID
    requested_by_user_id: UUID
    client_surface: str
    caller_channel: str
    mode: Literal["read", "write"] | str
    targets: list[str]
    payload_digest: str | None = None
    status: (
        Literal[
            "running",
            "awaiting_approval",
            "approved",
            "denied",
            "declined",
            "expired",
            "outcome_unknown",
            "succeeded",
            "failed",
            "cancelled",
        ]
        | str
    )
    timeout: int
    run_in_background: bool
    task_id: str | None = None
    return_code: int | None = None
    stdout: str | None = None
    stderr: str | None = None
    output: str | None = None
    next_cursor: int | None = None
    truncated: bool
    output_expired: bool
    connection_provenance: list[dict[str, str]]
    output_reference: str | None = None
    connection_failures: list[dict[str, Any]]
    termination_reason: str | None = None
    verdict: str | None = None
    verdict_reason: str | None = None
    access_class: str | None = None
    approval_request_id: UUID | None = None
    decided_by_user_id: UUID | None = None
    decided_at: AwareDatetime | None = None
    decline_reason: str | None = None
    executed_at: AwareDatetime | None = None
    expires_at: AwareDatetime
    created_at: AwareDatetime
    updated_at: AwareDatetime


class PublicEventSummary(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    title: Annotated[str, Field(title="Title")]
    severity: Annotated[str, Field(title="Severity")]
    status: Annotated[str, Field(title="Status")]
    url: Annotated[str, Field(title="Url")]


class LibraryItem(Model):
    id: UUID
    kind: Annotated[
        Literal["folder", "page", "file", "artifact"] | str,
        Field(
            description="What a Library item is. An `artifact` is an output an agent saved.",
            title="LibraryItemKind",
        ),
    ]
    name: str
    path: Annotated[str, Field(description="Folder names and the item name, joined by `/`.")]
    folder_id: Annotated[UUID | None, Field(description="Parent folder. Null at the top level.")]
    updated_at: AwareDatetime
    url: Annotated[str | None, Field(description="Page that opens the item in CloudThinker.")]
    snippet: Annotated[
        str | None, Field(description="Text around the first match. Null without `search`.")
    ]


class LibraryItemDetail(Model):
    id: UUID
    kind: Annotated[
        Literal["folder", "page", "file", "artifact"] | str,
        Field(
            description="What a Library item is. An `artifact` is an output an agent saved.",
            title="LibraryItemKind",
        ),
    ]
    name: str
    path: Annotated[str, Field(description="Folder names and the item name, joined by `/`.")]
    folder_id: Annotated[UUID | None, Field(description="Parent folder. Null at the top level.")]
    updated_at: AwareDatetime
    url: Annotated[str | None, Field(description="Page that opens the item in CloudThinker.")]
    snippet: Annotated[
        str | None, Field(description="Text around the first match. Null without `search`.")
    ]
    media_type: Annotated[str | None, Field(description="Null for a folder.")]
    text: Annotated[
        str | None, Field(description="Current text. Null for a folder or a binary file.")
    ]
    can_edit: Annotated[
        bool, Field(description="Whether `library.items.update` can replace the text.")
    ]


class LibraryItemPage(Model):
    items: list[LibraryItem]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class LibraryItemCreate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    kind: Annotated[
        Literal["folder", "page", "file"] | str,
        Field(
            description="`page` is a Markdown page people edit in Library. `file` keeps its own text type."
        ),
    ]
    name: Annotated[str, Field(max_length=255, min_length=1, pattern="\\S")]
    folder_id: Annotated[
        UUID | None,
        Field(
            description="Parent folder. Required for a page or file. A folder without it is top level."
        ),
    ] = None
    text: Annotated[
        str,
        Field(
            description="Text of the page or file, up to 2 MB. Leave empty for a folder.",
            max_length=2000000,
        ),
    ] = ""


class LibraryItemUpdate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    text: Annotated[
        str,
        Field(
            description="The whole new text. The part that changes may be up to 256 KB.",
            max_length=2000000,
        ),
    ]


class ApiErrorDetail(Model):
    code: (
        str
        | Literal[
            "validation_error",
            "unauthenticated",
            "forbidden",
            "not_found",
            "conflict",
            "rate_limited",
            "dependency_unavailable",
            "dependency_timeout",
            "internal_error",
        ]
    )
    category: Annotated[
        Literal[
            "invalid_input",
            "unauthenticated",
            "forbidden",
            "policy_blocked",
            "plan_limit",
            "not_found",
            "conflict",
            "reconnect_required",
            "rate_limited",
            "dependency_unavailable",
            "dependency_timeout",
            "internal",
        ]
        | str,
        Field(title="ApiErrorCategory"),
    ]
    message: str
    action: (
        Literal[
            "fix_input",
            "open_settings",
            "contact_admin",
            "upgrade",
            "buy_credits",
            "reconnect",
            "retry",
            "reload",
            "sign_in",
            "sso_login",
            "copy_error_id",
        ]
        | str
        | None
    ) = None
    action_target: str | None = None
    retryable: bool | None = None
    field_errors: list[ApiFieldError] | None = None
    owner: Literal["user", "admin", "agent", "platform", "provider"] | str | None = None
    recovery: (
        Literal[
            "none", "retry_after", "failover", "retire_target", "reconcile_first", "user_action"
        ]
        | str
        | None
    ) = None
    outcome: (
        Literal["not_started", "pending", "failed", "partial", "unknown", "cancelled", "skipped"]
        | str
        | None
    ) = None


class ApiErrorResponse(Model):
    error: ApiErrorDetail
    request_id: str


class ApprovalRequest(Model):
    id: UUID
    kind: Annotated[
        Literal[
            "agent_cli_write",
            "connection_exec_write",
            "chat_tool_call",
            "subagent",
            "runbook_execution",
        ]
        | str,
        Field(description="What asks for approval.", title="ApprovalRequestKind"),
    ]
    status: Annotated[
        Literal["pending", "approved", "denied", "expired", "stale", "executed", "failed"] | str,
        Field(title="ApprovalRequestStatus"),
    ]
    title: str
    action: ApprovalAction
    conversation_id: UUID | None
    incident_id: UUID | None
    requested_by_user_id: UUID
    requester: Annotated[str | None, Field(description="Display name.")]
    reason: Annotated[
        str | None, Field(description="Why the gate asked, for example the matching Rule.")
    ]
    two_person: bool
    decider: Annotated[str | None, Field(description="Display name.")]
    decided_at: AwareDatetime | None
    created_at: AwareDatetime
    expires_at: AwareDatetime
    url: Annotated[str, Field(description="Where a person answers it.")]


class ApprovalRequestPage(Model):
    items: list[ApprovalRequest]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class CausalGraph(Model):
    nodes: list[CausalGraphNode]
    edges: list[CausalGraphEdge]


class ChatRun(Model):
    id: UUID
    conversation_id: UUID | None
    status: Annotated[
        Literal["pending", "running", "succeeded", "failed", "required_approval", "cancelled"]
        | str,
        Field(title="ChatRunStatus"),
    ]
    answer: Annotated[
        str | None, Field(description="Final answer. Set only when `status` is `succeeded`.")
    ]
    message: Annotated[
        str | None, Field(description="Status message, for example why the run failed.")
    ]
    failure_kind: str | None
    url: Annotated[
        str | None,
        Field(
            description="The conversation in the browser. Open it when `status` is `required_approval`."
        ),
    ]
    created_at: AwareDatetime
    started_at: AwareDatetime | None
    ended_at: AwareDatetime | None
    delivered: Annotated[
        Literal["steer"] | str | None,
        Field(
            description="`steer` when the prompt joined this run while it was already working; null otherwise."
        ),
    ] = None


class ChatRunPage(Model):
    items: list[ChatRunSummary]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class CodeAuditBranch(Model):
    id: UUID
    provider: str
    repository: Annotated[str, Field(description="Repository path.")]
    branch: str
    ref_kind: Annotated[
        Literal["branch", "tag", "pull_request"] | str, Field(title="CodeAuditSourceRefKind")
    ]
    release: bool
    state: Literal["running", "complete", "failed", "partial", "verification_pending"] | str | None
    posture: Annotated[
        Literal[
            "confirmed", "incomplete", "needs_verification", "never_scanned", "stale", "no_findings"
        ]
        | str,
        Field(title="CodeAuditBranchPosture"),
    ]
    latest_audit_id: UUID | None
    latest_audit_at: AwareDatetime | None
    last_full_scan_at: AwareDatetime | None
    severity_counts: SeverityCounts
    confirmed_count: int
    needs_verification_count: int
    updated_at: AwareDatetime


class CodeAuditBranchDetail(Model):
    id: UUID
    provider: str
    repository: Annotated[str, Field(description="Repository path.")]
    branch: str
    ref_kind: Annotated[
        Literal["branch", "tag", "pull_request"] | str, Field(title="CodeAuditSourceRefKind")
    ]
    release: bool
    state: Literal["running", "complete", "failed", "partial", "verification_pending"] | str | None
    posture: Annotated[
        Literal[
            "confirmed", "incomplete", "needs_verification", "never_scanned", "stale", "no_findings"
        ]
        | str,
        Field(title="CodeAuditBranchPosture"),
    ]
    latest_audit_id: UUID | None
    latest_audit_at: AwareDatetime | None
    last_full_scan_at: AwareDatetime | None
    severity_counts: SeverityCounts
    confirmed_count: int
    needs_verification_count: int
    updated_at: AwareDatetime
    baseline_sha: str | None
    open_count: int
    on_push: bool
    active_audit: CodeAuditSummary | None
    latest_audit: CodeAuditSummary | None
    status_counts: CodeAuditStatusCounts


class CodeAuditBranchPage(Model):
    items: list[CodeAuditBranch]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class CodeAuditFinding(Model):
    id: UUID
    title: str
    description: str
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str, Field(title="Severity")
    ]
    category: str
    file_path: str
    start_line: int
    end_line: int
    status: Annotated[
        Literal[
            "needs_verification",
            "confirmed",
            "false_positive",
            "fixed_undetected",
            "fixed",
            "dismissed",
        ]
        | str,
        Field(title="CodeAuditFindingStatus"),
    ]
    detection: Annotated[
        Literal["detected", "not_detected"] | str, Field(title="CodeAuditDetectionState")
    ]
    triage: Annotated[
        Literal["none", "in_progress", "awaiting_retest"] | str, Field(title="CyberTriageState")
    ]
    dismiss_reason: Literal["false_positive", "acceptable_risk", "out_of_scope"] | str | None
    dismiss_note: str | None
    assessed_sha: str
    first_seen_at: AwareDatetime
    last_seen_at: AwareDatetime
    first_audit_id: UUID
    last_audit_id: UUID
    sources: list[CodeAuditFindingSourceRef]


class CodeAuditFindingPage(Model):
    items: list[CodeAuditFinding]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class CodeAuditOutcome(Model):
    confirmed: int
    needs_verification: int
    false_positive: int
    fixed: int
    fixed_undetected: int
    dismissed: int
    confirmed_severity: Annotated[
        SeverityCounts, Field(description="Confirmed findings by severity.")
    ]


class CodeAuditPriority(Model):
    finding_id: UUID
    title: str
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str, Field(title="Severity")
    ]
    recommended_change: str | None


class CodeAuditSource(Model):
    provider: str
    repository: Annotated[str, Field(description="Repository path.")]
    branch: str
    ref_kind: Annotated[
        Literal["branch", "tag", "pull_request"] | str, Field(title="CodeAuditSourceRefKind")
    ]
    head_sha: str


class Connection(Model):
    id: UUID
    kind: Annotated[Literal["builtin", "mcp"] | str, Field(title="ConnectionKind")]
    name: str
    prefix: str
    alias: str | None
    description: str | None
    category: (
        Literal[
            "cloud_platform",
            "infrastructure_automation",
            "container_platform",
            "app_platform",
            "database",
            "ai_engineering",
            "monitoring",
            "log_analytics",
            "incident_management",
            "software_delivery",
            "security_identity",
            "compliance",
            "soc",
            "work_management",
            "product_insight",
            "data_streaming",
        ]
        | str
        | None
    )
    environment: Literal["production", "staging", "development"] | str | None
    status: Annotated[
        Literal["connected", "testing", "disconnecting", "error"] | str,
        Field(title="ConnectionStatus"),
    ]
    status_message: str
    cost_capable: Annotated[
        bool, Field(description="True when Optimize can read cost data through it.")
    ]
    tools: list[ConnectionTool]
    locations: Annotated[
        list[ConnectionLocation],
        Field(description="Saved URL, host, region and tenant values. Never credentials."),
    ]
    updated_at: AwareDatetime | None


class ConnectionPage(Model):
    items: list[Connection]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class ConnectionTest(Model):
    connection_id: UUID
    phase: Annotated[
        Literal[
            "queued",
            "starting_sandbox",
            "running_script",
            "succeeded",
            "failed",
            "timeout",
            "cancelled",
        ]
        | str,
        Field(title="ConnectionTestPhase"),
    ]
    started_at: AwareDatetime | None
    elapsed_ms: int | None
    last_error: str | None
    failure_kind: (
        Literal["auth_failed", "host_key_mismatch", "unreachable", "remote_exit_code"] | str | None
    )


class ConversationMatch(Model):
    record_type: Annotated[
        Literal["conversation", "message", "tool", "attachment"] | str,
        Field(title="ConversationMatchRecord"),
    ]
    field: Annotated[
        Literal["title", "text", "name", "input", "output"] | str,
        Field(title="ConversationMatchField"),
    ]
    snippet: str
    snippet_truncated: bool
    role: str | None
    tool: str | None
    at: AwareDatetime | None


class CostOverview(Model):
    connection_id: UUID
    provider: Annotated[Literal["AWS", "GCP", "AZURE"] | str, Field(title="CloudProvider")]
    currency: Annotated[
        str, Field(description="ISO 4217 currency of the spend amounts in `month` and `services`.")
    ]
    ready: Annotated[bool, Field(description="True once cost data has arrived.")]
    month: CostMonth
    savings: Annotated[
        str, Field(description="Monthly amount, in US dollars, that open Saving Issues can cut.")
    ]
    actionable: Annotated[int, Field(description="Open Saving Issues.")]
    updated_at: AwareDatetime | None
    services: CostTopServices
    issues: Annotated[
        list[OptimizeKindTotal],
        Field(description="Open Optimize Issues on this Connection, one row per kind."),
    ]


class OptimizeIssue(Model):
    id: Annotated[UUID, Field(description="Issue id.")]
    ref: Annotated[str, Field(description="Issue reference, such as `ISS-42`.")]
    kind: Annotated[
        Literal["saving", "change", "limit", "setup"] | str | None,
        Field(description="Kind of Issue."),
    ]
    title: Annotated[str, Field(description="Short summary.")]
    state: Annotated[
        Literal["open", "in_progress", "resolved", "dismissed"] | str,
        Field(title="OptimizeIssueState"),
    ]
    close_reason: Annotated[
        Literal[
            "fixed",
            "gone",
            "duplicate",
            "not_a_problem",
            "accepted_risk",
            "expected",
            "wont_fix",
            "source_removed",
        ]
        | str
        | None,
        Field(description="Why the Issue was closed, once closed."),
    ]
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str | None,
        Field(description="How urgent the Issue is."),
    ]
    amount: Annotated[
        str | None, Field(description="Decimal amount as a string. Size of the impact, in `unit`.")
    ]
    unit: Annotated[
        Literal["usd_month", "usd_extra", "usd_over", "usd_affected"] | str | None,
        Field(description="Unit of `amount`."),
    ]
    impact: Annotated[str | None, Field(description="`amount` as readable text.")]
    connection_id: Annotated[UUID | None, Field(description="Cloud Connection the Issue is on.")]
    subject: Annotated[str | None, Field(description="Cloud resource or scope the Issue is about.")]
    url: Annotated[str, Field(description="Link to the Issue in CloudThinker.")]
    created_at: Annotated[AwareDatetime, Field(description="When the Issue was opened.")]
    updated_at: Annotated[AwareDatetime, Field(description="When the Issue last changed.")]
    closed_at: Annotated[AwareDatetime | None, Field(description="When the Issue was closed.")]


class OptimizeIssueDetail(Model):
    id: Annotated[UUID, Field(description="Issue id.")]
    ref: Annotated[str, Field(description="Issue reference, such as `ISS-42`.")]
    kind: Annotated[
        Literal["saving", "change", "limit", "setup"] | str | None,
        Field(description="Kind of Issue."),
    ]
    title: Annotated[str, Field(description="Short summary.")]
    state: Annotated[
        Literal["open", "in_progress", "resolved", "dismissed"] | str,
        Field(title="OptimizeIssueState"),
    ]
    close_reason: Annotated[
        Literal[
            "fixed",
            "gone",
            "duplicate",
            "not_a_problem",
            "accepted_risk",
            "expected",
            "wont_fix",
            "source_removed",
        ]
        | str
        | None,
        Field(description="Why the Issue was closed, once closed."),
    ]
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str | None,
        Field(description="How urgent the Issue is."),
    ]
    amount: Annotated[
        str | None, Field(description="Decimal amount as a string. Size of the impact, in `unit`.")
    ]
    unit: Annotated[
        Literal["usd_month", "usd_extra", "usd_over", "usd_affected"] | str | None,
        Field(description="Unit of `amount`."),
    ]
    impact: Annotated[str | None, Field(description="`amount` as readable text.")]
    connection_id: Annotated[UUID | None, Field(description="Cloud Connection the Issue is on.")]
    subject: Annotated[str | None, Field(description="Cloud resource or scope the Issue is about.")]
    url: Annotated[str, Field(description="Link to the Issue in CloudThinker.")]
    created_at: Annotated[AwareDatetime, Field(description="When the Issue was opened.")]
    updated_at: Annotated[AwareDatetime, Field(description="When the Issue last changed.")]
    closed_at: Annotated[AwareDatetime | None, Field(description="When the Issue was closed.")]
    body: Annotated[str, Field(description="Full write-up with evidence, in Markdown.")]


class OptimizeIssuePage(Model):
    items: list[OptimizeIssue]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class CyberAppTarget(Model):
    id: UUID
    target_type: Annotated[
        Literal["domain", "ip", "cidr", "connection"] | str, Field(title="CyberTargetType")
    ]
    target_ref: str
    verification_status: Annotated[
        Literal["not_required", "unclaimed", "pending", "verified", "failed"] | str,
        Field(title="CyberVerificationStatus"),
    ]


class CyberSurfaceItem(Model):
    id: UUID
    asset_type: str
    locator: str
    source: Annotated[Literal["documented", "shadow"] | str, Field(title="SurfaceSource")]
    surface_status: Annotated[
        Literal["findings", "tested_clean", "untested"] | str, Field(title="SurfaceStatus")
    ]


class Incident(Model):
    id: UUID
    title: str
    description: str | None
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str, Field(title="Severity")
    ]
    status: Annotated[
        Literal[
            "OPEN",
            "ACKNOWLEDGED",
            "INVESTIGATING",
            "IDENTIFIED",
            "ON_HOLD",
            "NOT_FOUND",
            "FALSE_ALARM",
            "RESOLVED",
            "AUTO_RESOLVED",
        ]
        | str,
        Field(title="IncidentStatus"),
    ]
    queue: IncidentQueueState | None
    investigation_phase: Annotated[
        Literal["quiet", "active_response", "retrospective"] | str,
        Field(title="InvestigationPhase"),
    ]
    triage_assessment: Annotated[
        Literal["pending", "no_action_needed", "issue", "incident_warranted", "inconclusive"] | str,
        Field(title="TriageAssessment"),
    ]
    triage_reason: str | None
    response_level: Literal["page_responders", "track_only"] | str | None
    declaration_mode: Annotated[
        Literal["active_response", "retrospective"] | str, Field(title="DeclarationMode")
    ]
    declared_at: AwareDatetime | None
    source: Annotated[Literal["webhook", "manual", "api"] | str, Field(title="IncidentSource")]
    platform_type: str | None
    conversation_id: UUID | None
    incident_room_id: UUID | None
    parent_incident_id: UUID | None
    child_count: int
    affected_services: list[AffectedService]
    correlated_alert_count: int
    first_alert_at: AwareDatetime | None
    last_alert_at: AwareDatetime | None
    occurred_at: AwareDatetime
    created_at: AwareDatetime
    updated_at: AwareDatetime
    resolved_at: AwareDatetime | None
    closed_at: AwareDatetime | None


class IncidentPage(Model):
    items: list[Incident]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class IncidentSignal(Model):
    id: UUID
    role: Annotated[
        Literal["origin", "correlated"] | str,
        Field(
            description="`origin` opened the incident; `correlated` joined it later.",
            title="IncidentSignalRole",
        ),
    ]
    source: str
    type: str
    title: str | None
    severity: str | None
    status: str
    occurred_at: AwareDatetime | None
    received_at: AwareDatetime


class IncidentSignalPage(Model):
    items: list[IncidentSignal]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class IncidentUpdate(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    status: Annotated[
        Literal[
            "OPEN",
            "ACKNOWLEDGED",
            "INVESTIGATING",
            "IDENTIFIED",
            "ON_HOLD",
            "NOT_FOUND",
            "FALSE_ALARM",
            "RESOLVED",
            "AUTO_RESOLVED",
        ]
        | str
        | None,
        Field(title="IncidentStatus"),
    ] = None
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str | None, Field(title="Severity")
    ] = None


class InvestigationStep(Model):
    source: str
    checked: str
    found: str
    label: Annotated[
        Literal["found", "suspect", "ruled_out", "no_data"] | str, Field(title="StepLabel")
    ]
    proof: list[InvestigationStepProof]


class PentestFinding(Model):
    id: UUID
    app_id: UUID
    display_id: Annotated[
        str | None,
        Field(description="Short label such as `APP-12`. Display only; the API takes `id`."),
    ]
    title: str
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str, Field(title="Severity")
    ]
    status: Annotated[
        Literal["confirmed", "fixed", "dismissed", "needs_verification"] | str,
        Field(title="PentestFindingStatus"),
    ]
    triage: Annotated[
        Literal["none", "in_progress", "awaiting_retest"] | str, Field(title="CyberTriageState")
    ]
    owasp: str | None
    created_at: AwareDatetime


class PentestFindingDetail(Model):
    id: UUID
    app_id: UUID
    display_id: Annotated[
        str | None,
        Field(description="Short label such as `APP-12`. Display only; the API takes `id`."),
    ]
    title: str
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str, Field(title="Severity")
    ]
    status: Annotated[
        Literal["confirmed", "fixed", "dismissed", "needs_verification"] | str,
        Field(title="PentestFindingStatus"),
    ]
    triage: Annotated[
        Literal["none", "in_progress", "awaiting_retest"] | str, Field(title="CyberTriageState")
    ]
    owasp: str | None
    created_at: AwareDatetime
    type: str
    description_md: str
    cwe: str | None
    cve: str | None
    agent_confidence_score: float | None
    manually_resolved: bool
    affected_surfaces: list[CyberSurfaceItem]
    evidence: list[CyberEvidence]
    api_captures: list[CyberApiCapture]
    fix_pr: CyberFixPullRequest | None
    first_seen_run: UUID
    last_confirmed_run: UUID


class PentestFindingPage(Model):
    items: list[PentestFinding]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class Release(Model):
    id: UUID
    provider: Annotated[
        Literal["gitlab", "github", "bitbucket", "azure_devops", "aws_codecommit"] | str,
        Field(title="ReviewProvider"),
    ]
    project: Annotated[str, Field(description="Repository path, for example `group/project`.")]
    track: str
    ref_kind: Annotated[
        Literal["tag", "branch", "commit", "environment"] | str, Field(title="ReleaseRefKind")
    ]
    head_ref: str
    base_ref: str | None
    status: Annotated[
        Literal["analyzing", "failed", "blocked", "clear", "shipped_anyway", "superseded"] | str,
        Field(title="ReleaseStatus"),
    ]
    status_label: str
    analysis_status: Annotated[
        Literal["pending", "analyzing", "ready", "failed"] | str,
        Field(title="ReleaseAnalysisStatus"),
    ]
    decision: Annotated[
        Literal["pending", "approved", "held"] | str, Field(title="ReleaseDecision")
    ]
    blocking_count: int
    open_blocking_count: int
    top_blocker: str | None
    watch_count: int
    quality: float | None
    merge_requests_total: int | None
    merge_requests_reviewed: int | None
    unresolved_high: int | None
    open_findings: int | None
    superseded: bool
    created_at: AwareDatetime


class ReleasePage(Model):
    items: list[Release]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class Review(Model):
    id: UUID
    number: Annotated[int, Field(description="Merge request or pull request number.")]
    title: str
    url: str | None
    repository_name: str
    project: Annotated[
        str | None, Field(description="Repository path, for example `group/project`.")
    ]
    provider: Annotated[
        Literal["gitlab", "github", "bitbucket", "azure_devops", "aws_codecommit"] | str,
        Field(title="ReviewProvider"),
    ]
    state: Annotated[
        Literal["open", "merged", "closed", "locked", "unknown"] | str, Field(title="MRState")
    ]
    status: Annotated[
        Literal["queued", "in_review", "review_complete", "filtered", "failed", "stopped"] | str,
        Field(title="ReviewStatus"),
    ]
    verdict: Annotated[
        Literal[
            "in_review",
            "approved",
            "review_suggested",
            "changes_requested",
            "failed",
            "filtered",
            "stopped",
        ]
        | str,
        Field(title="ReviewVerdict"),
    ]
    source_branch: str | None
    target_branch: str | None
    author: Annotated[str | None, Field(description="Author username.")]
    author_name: str | None
    conflicts: bool | None
    pipeline_failed: bool
    files_changed: int
    lines_added: int
    lines_deleted: int
    findings_count: int
    unresolved_findings_count: int
    created_at: AwareDatetime
    updated_at: AwareDatetime
    merged_at: AwareDatetime | None


class ReviewDetail(Model):
    id: UUID
    number: Annotated[int, Field(description="Merge request or pull request number.")]
    title: str
    url: str | None
    repository_name: str
    project: Annotated[
        str | None, Field(description="Repository path, for example `group/project`.")
    ]
    provider: Annotated[
        Literal["gitlab", "github", "bitbucket", "azure_devops", "aws_codecommit"] | str,
        Field(title="ReviewProvider"),
    ]
    state: Annotated[
        Literal["open", "merged", "closed", "locked", "unknown"] | str, Field(title="MRState")
    ]
    status: Annotated[
        Literal["queued", "in_review", "review_complete", "filtered", "failed", "stopped"] | str,
        Field(title="ReviewStatus"),
    ]
    verdict: Annotated[
        Literal[
            "in_review",
            "approved",
            "review_suggested",
            "changes_requested",
            "failed",
            "filtered",
            "stopped",
        ]
        | str,
        Field(title="ReviewVerdict"),
    ]
    source_branch: str | None
    target_branch: str | None
    author: Annotated[str | None, Field(description="Author username.")]
    author_name: str | None
    conflicts: bool | None
    files_changed: int
    lines_added: int
    lines_deleted: int
    findings_count: int
    unresolved_findings_count: int
    created_at: AwareDatetime
    updated_at: AwareDatetime
    merged_at: AwareDatetime | None
    description: str | None
    score: int | None
    summary: str | None
    effort: Literal["light", "moderate", "heavy"] | str | None
    ticket_key: str | None
    ticket_compliance: Literal["fully", "partially", "not_compliant"] | str | None
    ticket_compliance_notes: str | None
    commit_count: int | None
    severity_counts: ReviewSeverityCounts
    conversation_id: UUID | None
    closed_at: AwareDatetime | None
    opened_at: Annotated[
        AwareDatetime | None, Field(description="When the change was opened on the code host.")
    ]


class ReviewFindingDetail(Model):
    id: UUID
    review_id: UUID | None
    index: int
    severity: Annotated[str, Field(description="`critical`, `high`, `medium` or `low`.")]
    category: str | None
    file_path: str | None
    line_number: int | None
    side: str | None
    title: str
    description: str
    suggested_fix: str | None
    resolved: bool
    resolved_at: AwareDatetime | None
    withdrawn: Annotated[
        bool, Field(description="The agent accepted a rebuttal and retracted this finding.")
    ]
    acknowledged: Annotated[
        bool, Field(description="The developer accepted the finding and kept the code as it is.")
    ]
    created_at: AwareDatetime
    updated_at: AwareDatetime
    original_code: str | None
    original_start_line: int | None
    original_end_line: int | None
    context_before: str | None
    context_after: str | None
    file_change_type: Literal["added", "modified"] | str | None
    comment_posted_at: AwareDatetime | None
    omitted: Annotated[
        bool,
        Field(
            description="True when only the headline is listed. Get the finding to read it in full."
        ),
    ]
    reason: Annotated[
        str | None,
        Field(description="Why the finding was withdrawn or acknowledged; null otherwise."),
    ]


class ReviewIssue(Model):
    id: Annotated[UUID, Field(description="Issue id.")]
    ref: Annotated[str, Field(description="Issue reference, such as `ISS-42`.")]
    kind: Annotated[
        Literal["change", "pipeline", "pattern", "hotspot", "risk", "debt", "test_gap"]
        | str
        | None,
        Field(description="Kind of Issue."),
    ]
    title: Annotated[str, Field(description="Short summary.")]
    state: Annotated[
        Literal["open", "in_progress", "resolved", "dismissed"] | str,
        Field(title="ReviewIssueState"),
    ]
    close_reason: Annotated[
        Literal[
            "fixed",
            "gone",
            "duplicate",
            "not_a_problem",
            "accepted_risk",
            "expected",
            "wont_fix",
            "source_removed",
        ]
        | str
        | None,
        Field(description="Why the Issue was closed, once closed."),
    ]
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str | None,
        Field(description="How urgent the Issue is."),
    ]
    subject: Annotated[
        str | None, Field(description="File and line, or repository, the Issue is about.")
    ]
    url: Annotated[str, Field(description="Link to the Issue in CloudThinker.")]
    created_at: Annotated[AwareDatetime, Field(description="When the Issue was opened.")]
    updated_at: Annotated[AwareDatetime, Field(description="When the Issue last changed.")]
    closed_at: Annotated[AwareDatetime | None, Field(description="When the Issue was closed.")]


class ReviewIssueDetail(Model):
    id: Annotated[UUID, Field(description="Issue id.")]
    ref: Annotated[str, Field(description="Issue reference, such as `ISS-42`.")]
    kind: Annotated[
        Literal["change", "pipeline", "pattern", "hotspot", "risk", "debt", "test_gap"]
        | str
        | None,
        Field(description="Kind of Issue."),
    ]
    title: Annotated[str, Field(description="Short summary.")]
    state: Annotated[
        Literal["open", "in_progress", "resolved", "dismissed"] | str,
        Field(title="ReviewIssueState"),
    ]
    close_reason: Annotated[
        Literal[
            "fixed",
            "gone",
            "duplicate",
            "not_a_problem",
            "accepted_risk",
            "expected",
            "wont_fix",
            "source_removed",
        ]
        | str
        | None,
        Field(description="Why the Issue was closed, once closed."),
    ]
    severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str | None,
        Field(description="How urgent the Issue is."),
    ]
    subject: Annotated[
        str | None, Field(description="File and line, or repository, the Issue is about.")
    ]
    url: Annotated[str, Field(description="Link to the Issue in CloudThinker.")]
    created_at: Annotated[AwareDatetime, Field(description="When the Issue was opened.")]
    updated_at: Annotated[AwareDatetime, Field(description="When the Issue last changed.")]
    closed_at: Annotated[AwareDatetime | None, Field(description="When the Issue was closed.")]
    body: Annotated[str, Field(description="Full write-up, in Markdown.")]


class ReviewIssuePage(Model):
    items: list[ReviewIssue]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class ReviewPage(Model):
    items: list[Review]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class SeveritySuggestion(Model):
    suggested_severity: Annotated[
        Literal["critical", "high", "medium", "low", "info"] | str, Field(title="Severity")
    ]
    reason: str
    status: Annotated[
        Literal["pending", "accepted", "dismissed"] | str, Field(title="SeveritySuggestionStatus")
    ]


class TranscriptMessage(Model):
    id: UUID
    role: str
    created_at: AwareDatetime
    text: str
    text_truncated: bool
    finish_reason: str | None
    tokens: int | None
    credits: float | None
    tools: list[TranscriptToolCall]
    tools_omitted: int


class SignalAnalysis(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    summary: Annotated[
        str | None, Field(description="One or two sentences on what happened; null for noise.")
    ]
    actionable: Annotated[
        bool | None, Field(description="True when the signal is a real issue worth investigating.")
    ]
    fields: Annotated[
        list[SignalKeyField], Field(description="The few fields that matter most in the signal.")
    ]
    actions: Annotated[list[str], Field(description="Short next steps to investigate the signal.")]


class ReleaseChange(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    category: Annotated[
        Literal[
            "feature",
            "fix",
            "breaking_change",
            "data_change",
            "dependency_change",
            "infrastructure_change",
            "internal_change",
        ]
        | str,
        Field(description="Kind of change.", title="ReleaseChangeCategory"),
    ]
    title: Annotated[str, Field(description="What changed, in a few words.")]
    impact: Annotated[str, Field(description="Who or what the change affects.")]
    evidence: Annotated[str, Field(description="Where in the release this change shows.")]


class PublicEventRef(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    path: Annotated[str, Field(title="Path")]
    summary: Annotated[
        PublicEventSummary | None,
        Field(
            description="Incident title, severity, status and link when the event happened. Sent only when Include a summary is on for the endpoint."
        ),
    ] = None


class IncidentOpenedEvent(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[Literal["incident.opened"], Field(title="Type")]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class InvestigationCompletedEvent(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[Literal["investigation.completed"], Field(title="Type")]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class FixProposedEvent(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[Literal["fix.proposed"], Field(title="Type")]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class ApprovalRequestedEvent(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[Literal["approval.requested"], Field(title="Type")]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class RunFinishedEvent(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[Literal["run.finished"], Field(title="Type")]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class EventHistoryItem(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[
        Literal[
            "incident.opened",
            "incident.status_changed",
            "incident.resolved",
            "investigation.completed",
            "fix.proposed",
            "approval.requested",
            "run.finished",
        ]
        | str,
        Field(title="Type"),
    ]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class ReleaseReadyEvent(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[Literal["release.ready"], Field(title="Type")]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class IncidentStatusChangedEvent(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[Literal["incident.status_changed"], Field(title="Type")]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class IncidentResolvedEvent(Model):
    model_config = ConfigDict(
        extra="forbid",
    )
    id: Annotated[UUID, Field(title="Id")]
    type: Annotated[Literal["incident.resolved"], Field(title="Type")]
    created_at: Annotated[AwareDatetime, Field(title="Created At")]
    workspace_id: Annotated[UUID, Field(title="Workspace Id")]
    data: PublicEventRef


class ChatTranscript(Model):
    conversation_id: UUID
    captured_at: AwareDatetime
    messages: list[TranscriptMessage]
    summary: TranscriptSummary
    truncated: Annotated[
        bool, Field(description="True when messages, tools or text were cut to fit the response.")
    ]
    older: Annotated[bool, Field(description="True when older messages exist.")]


class CodeAudit(Model):
    id: UUID
    branch_id: UUID | None
    conversation_id: UUID | None
    source: CodeAuditSource
    head_sha: str
    base_sha: str | None
    status: Annotated[
        Literal[
            "static_running",
            "static_complete",
            "verification_running",
            "complete",
            "failed",
            "partial",
            "verification_pending",
        ]
        | str,
        Field(title="CodeAuditStatus"),
    ]
    sast: Annotated[
        Literal["pending", "running", "succeeded", "failed", "partial"] | str,
        Field(description="Static analysis status.", title="CodeAuditLaneStatus"),
    ]
    review: Annotated[
        Literal["pending", "running", "succeeded", "failed", "partial"] | str,
        Field(description="Security review status.", title="CodeAuditLaneStatus"),
    ]
    verification: Annotated[
        Literal["disabled", "pending", "running", "succeeded", "failed"] | str,
        Field(description="Exploit verification status.", title="CodeAuditJevStatus"),
    ]
    candidate_count: int
    outcome: CodeAuditOutcome | None
    priorities: list[CodeAuditPriority]
    failure_message: str | None
    published_at: AwareDatetime | None
    started_at: AwareDatetime
    finished_at: AwareDatetime | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


class ConnectionDetail(Model):
    id: UUID
    kind: Annotated[Literal["builtin", "mcp"] | str, Field(title="ConnectionKind")]
    name: str
    prefix: str
    alias: str | None
    description: str | None
    category: (
        Literal[
            "cloud_platform",
            "infrastructure_automation",
            "container_platform",
            "app_platform",
            "database",
            "ai_engineering",
            "monitoring",
            "log_analytics",
            "incident_management",
            "software_delivery",
            "security_identity",
            "compliance",
            "soc",
            "work_management",
            "product_insight",
            "data_streaming",
        ]
        | str
        | None
    )
    environment: Literal["production", "staging", "development"] | str | None
    status: Annotated[
        Literal["connected", "testing", "disconnecting", "error"] | str,
        Field(title="ConnectionStatus"),
    ]
    status_message: str
    cost_capable: Annotated[
        bool, Field(description="True when Optimize can read cost data through it.")
    ]
    tools: list[ConnectionTool]
    locations: Annotated[
        list[ConnectionLocation],
        Field(description="Saved URL, host, region and tenant values. Never credentials."),
    ]
    updated_at: AwareDatetime | None
    test: Annotated[
        ConnectionTest | None, Field(description="Latest test. Null when never tested.")
    ]
    demo: Annotated[
        bool, Field(description="True when it runs on CloudThinker's shared demo environment.")
    ]


class Conversation(Model):
    id: UUID
    title: str | None
    type: Annotated[str | None, Field(description="For example `chat`, `rca` or `headless`.")]
    created_at: AwareDatetime | None
    updated_at: AwareDatetime | None
    match: Annotated[
        ConversationMatch | None, Field(description="Set only when the request has `query`.")
    ]


class ConversationPage(Model):
    items: list[Conversation]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class CyberApp(Model):
    id: UUID
    name: str
    target_type: Annotated[
        Literal["domain", "ip", "cidr", "connection"] | str, Field(title="CyberTargetType")
    ]
    target_ref: str
    targets: list[CyberAppTarget]
    scope: CyberScope
    frameworks: list[Literal["owasp_web", "owasp_api", "network", "owasp_llm"] | str]
    coverage_score: float
    setup_status: Annotated[Literal["draft", "complete"] | str, Field(title="CyberAppSetupStatus")]
    surface_mapped: bool
    run_in_flight: bool
    auth_configured: bool
    severity_counts: SeverityCounts
    open_findings_count: int
    last_completed_run_at: AwareDatetime | None
    created_at: AwareDatetime


class CyberAppPage(Model):
    items: list[CyberApp]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class Investigation(Model):
    id: UUID
    incident_id: UUID
    summary_md: str | None
    evidence_status: Literal["confirmed", "probable", "possible"] | str | None
    analysis_md: str | None
    causal_graph: CausalGraph | None
    steps: list[InvestigationStep]
    remediation_suggestions: list[RemediationSuggestion]
    affected_services: list[AffectedService]
    severity_suggestion: SeveritySuggestion | None
    root_cause_identified_at: AwareDatetime | None
    report_status: Annotated[
        Literal["not_started", "generating", "completed", "failed"] | str,
        Field(title="ReportStatus"),
    ]
    report_generated_at: AwareDatetime | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


class ReleaseDetail(Model):
    id: UUID
    provider: Annotated[
        Literal["gitlab", "github", "bitbucket", "azure_devops", "aws_codecommit"] | str,
        Field(title="ReviewProvider"),
    ]
    project: Annotated[str, Field(description="Repository path, for example `group/project`.")]
    track: str
    ref_kind: Annotated[
        Literal["tag", "branch", "commit", "environment"] | str, Field(title="ReleaseRefKind")
    ]
    head_ref: str
    base_ref: str | None
    status: Annotated[
        Literal["analyzing", "failed", "blocked", "clear", "shipped_anyway", "superseded"] | str,
        Field(title="ReleaseStatus"),
    ]
    analysis_status: Annotated[
        Literal["pending", "analyzing", "ready", "failed"] | str,
        Field(title="ReleaseAnalysisStatus"),
    ]
    decision: Annotated[
        Literal["pending", "approved", "held"] | str, Field(title="ReleaseDecision")
    ]
    blocking_count: int
    open_blocking_count: int
    top_blocker: str | None
    watch_count: int
    quality: float | None
    merge_requests_total: int | None
    merge_requests_reviewed: int | None
    unresolved_high: int | None
    open_findings: int | None
    superseded: bool
    created_at: AwareDatetime
    base_sha: str | None
    head_sha: str
    summary: ReleaseSummaryText | None
    factors: list[ReleaseRiskFactor]
    next_actions: list[ReleaseNextAction]
    changelog: list[ReleaseChangelogSection]
    gate: (
        Literal["pending", "success", "failed", "error", "unavailable", "unsupported"] | str | None
    )
    gate_detail: str | None
    limitations: list[str]
    failure_reason: str | None
    conversation_id: UUID | None
    decision_at: AwareDatetime | None
    decision_note: str | None
    truncated: Annotated[
        bool, Field(description="True when the range was too large to analyze in full.")
    ]
    scope: Annotated[
        ReleaseScope | None,
        Field(description="Size of the release range; null until it is measured."),
    ]
    pipeline: Annotated[
        ReleasePipeline | None, Field(description="Latest CI pipeline on the released ref.")
    ]
    successor_id: Annotated[
        UUID | None, Field(description="The newer release analysis that replaced this one.")
    ]
    changes: Annotated[
        list[ReleaseChange] | None,
        Field(description="Notable changes; null until the analysis publishes."),
    ]
    coverage: Annotated[
        Literal["complete", "partial"] | str | None,
        Field(description="Whether the analysis read the whole range."),
    ]


class Signal(Model):
    id: UUID
    source: Annotated[
        str,
        Field(
            description="Where the event came from, for example `cloudtrail.<account>` or a webhook name."
        ),
    ]
    type: str
    category: Annotated[str, Field(description="For example `deploy`, `alert`, `security`.")]
    severity: str | None
    timestamp: AwareDatetime
    title: str
    resource: SignalResource | None
    clusters: list[SignalClusterRef]
    routed_incident_ids: list[UUID]
    incident: Annotated[
        IncidentRef | None, Field(description="The incident this signal routed to, if any.")
    ]
    dedup_count: int
    suppressed: bool
    suppressed_reason: str | None
    created_at: AwareDatetime
    analysis: Annotated[
        SignalAnalysis | None,
        Field(description="CloudThinker's reading of the signal; null until it is classified."),
    ]


class SignalPage(Model):
    items: list[Signal]
    next_cursor: Annotated[
        str | None,
        Field(description="Pass back as `cursor` for the next page. Null on the last page."),
    ]


class EventHistoryPage(Model):
    items: list[EventHistoryItem]
    next_cursor: str | None


class IncidentInvestigation(Model):
    investigation: Annotated[
        Investigation | None,
        Field(description="Null when no investigation has run yet. A GET never starts one."),
    ]
