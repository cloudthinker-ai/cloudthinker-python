from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Literal

import httpx

from . import models
from ._core import AsyncCore, Page, Pager, SyncCore, build_call
from ._transport import RetryPolicy

__all__ = ["AsyncOperations", "SyncOperations"]


class _SyncApprovalsRequests:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def decide(
        self,
        request_id: str,
        body: models.ApprovalDecisionCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ApprovalRequest:
        """Answer an approval request: approve or deny it as yourself."""
        return self._core.request(
            models.ApprovalRequest,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/approvals/requests/{request_id}/decision",
                {"request_id": request_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="approvals.requests.decide",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        request_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ApprovalRequest:
        """Get one approval request: the exact action, requester and expiry."""
        return self._core.request(
            models.ApprovalRequest,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/approvals/requests/{request_id}",
                {"request_id": request_id},
                None,
                None,
                operation_id="approvals.requests.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        kind: Sequence[
            Literal[
                "agent_cli_write",
                "connection_exec_write",
                "chat_tool_call",
                "subagent",
                "runbook_execution",
            ]
        ]
        | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.ApprovalRequest]:
        """List pending approval requests I can answer."""
        return self._core.page(
            models.ApprovalRequestPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/approvals/requests",
                {},
                {"kind": kind, "limit": limit, "cursor": cursor},
                None,
                operation_id="approvals.requests.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncApprovals:
    def __init__(self, core: SyncCore) -> None:
        self.requests = _SyncApprovalsRequests(core)


class _SyncChatConversations:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        match: Literal["literal", "regex", "fuzzy"] | None = None,
        query: str | None = None,
        since: str | None = None,
        type: Sequence[str] | None = None,
        until: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.Conversation]:
        """List or search past conversations."""
        return self._core.page(
            models.ConversationPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/chat/conversations",
                {},
                {
                    "query": query,
                    "match": match,
                    "since": since,
                    "until": until,
                    "type": type,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="chat.conversations.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncChatRuns:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def cancel(
        self,
        run_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ChatRun:
        """Cancel an agent run that is still active."""
        return self._core.request(
            models.ChatRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/chat/runs/{run_id}/cancel",
                {"run_id": run_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="chat.runs.cancel",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def create(
        self,
        body: models.ChatRunCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ChatRun:
        """Ask CloudThinker: start an agent run, or continue a conversation."""
        return self._core.request(
            models.ChatRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/chat/runs",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="chat.runs.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        run_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ChatRun:
        """Get a run's status and, when finished, its answer."""
        return self._core.request(
            models.ChatRun,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/chat/runs/{run_id}",
                {"run_id": run_id},
                None,
                None,
                operation_id="chat.runs.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        conversation_id: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        status: Sequence[
            Literal["pending", "running", "succeeded", "failed", "required_approval", "cancelled"]
        ]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.ChatRunSummary]:
        """List my recent API runs, newest first."""
        return self._core.page(
            models.ChatRunPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/chat/runs",
                {},
                {
                    "conversation_id": conversation_id,
                    "status": status,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="chat.runs.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncChatTranscripts:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        conversation_id: str,
        *,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ChatTranscript:
        """Read a past conversation: messages, tool calls and totals."""
        return self._core.request(
            models.ChatTranscript,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/chat/transcripts/{conversation_id}",
                {"conversation_id": conversation_id},
                {"limit": limit},
                None,
                operation_id="chat.transcripts.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncChat:
    def __init__(self, core: SyncCore) -> None:
        self.conversations = _SyncChatConversations(core)
        self.runs = _SyncChatRuns(core)
        self.transcripts = _SyncChatTranscripts(core)


class _SyncConnectionsExecutions:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def cancel(
        self,
        execution_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Cancel a running background direct Connection execution."""
        return self._core.request(
            models.ConnectionExecution,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/executions/{execution_id}/cancel",
                {"execution_id": execution_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="connections.executions.cancel",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        execution_id: str,
        *,
        since: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Get a direct Connection execution and poll background output."""
        return self._core.request(
            models.ConnectionExecution,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/connections/executions/{execution_id}",
                {"execution_id": execution_id},
                {"since": since},
                None,
                operation_id="connections.executions.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncConnectionsReads:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def create(
        self,
        body: models.ConnectionReadCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Run a direct read-only script against explicit workspace Connections."""
        return self._core.request(
            models.ConnectionExecution,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/reads",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="connections.reads.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncConnectionsTargets:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionTargetList:
        """List Connections eligible for direct execution and their read/write capabilities."""
        return self._core.request(
            models.ConnectionTargetList,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/connections/targets",
                {},
                None,
                None,
                operation_id="connections.targets.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncConnectionsWrites:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def create(
        self,
        body: models.ConnectionWriteCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.NO_AUTO_RETRY_UNKNOWN,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Request a direct write script against explicit workspace Connections."""
        return self._core.request(
            models.ConnectionExecution,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/writes",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="connections.writes.create",
                confirm=True,
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def resume(
        self,
        execution_id: str,
        body: models.ConnectionWriteResume | None = None,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.NO_AUTO_RETRY_UNKNOWN,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Resume an approved direct Connection write once as its requester."""
        return self._core.request(
            models.ConnectionExecution,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/writes/{execution_id}/resume",
                {"execution_id": execution_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="connections.writes.resume",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncConnections:
    def __init__(self, core: SyncCore) -> None:
        self.executions = _SyncConnectionsExecutions(core)
        self.reads = _SyncConnectionsReads(core)
        self.targets = _SyncConnectionsTargets(core)
        self.writes = _SyncConnectionsWrites(core)


class _SyncCyberApps:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        app_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CyberApp:
        """Get one pentest app."""
        return self._core.request(
            models.CyberApp,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/apps/{app_id}",
                {"app_id": app_id},
                None,
                None,
                operation_id="cyber.apps.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.CyberApp]:
        """List pentest apps with severity counts and coverage."""
        return self._core.page(
            models.CyberAppPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/apps",
                {},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="cyber.apps.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncCyberAudits:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def create(
        self,
        body: models.CodeAuditStart,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CodeAuditStarted:
        """Start a static code audit from CI."""
        return self._core.request(
            models.CodeAuditStarted,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/cyber/audits",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="cyber.audits.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        audit_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CodeAudit:
        """Get one code audit run: status, outcome, top priorities."""
        return self._core.request(
            models.CodeAudit,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/audits/{audit_id}",
                {"audit_id": audit_id},
                None,
                None,
                operation_id="cyber.audits.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncCyberBranches:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def findings(
        self,
        branch_id: str,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        search: str | None = None,
        severity: Literal["critical", "high", "medium", "low", "info"] | None = None,
        source: Literal["sast", "security_review"] | None = None,
        status: Sequence[
            Literal[
                "needs_verification",
                "confirmed",
                "false_positive",
                "fixed_undetected",
                "fixed",
                "dismissed",
            ]
        ]
        | None = None,
        triage: Literal["none", "in_progress", "awaiting_retest"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.CodeAuditFinding]:
        """List code audit findings on a branch."""
        return self._core.page(
            models.CodeAuditFindingPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/branches/{branch_id}/findings",
                {"branch_id": branch_id},
                {
                    "status": status,
                    "severity": severity,
                    "source": source,
                    "triage": triage,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="cyber.branches.findings",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        branch_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CodeAuditBranchDetail:
        """Get one audited branch: latest audit and finding counts."""
        return self._core.request(
            models.CodeAuditBranchDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/branches/{branch_id}",
                {"branch_id": branch_id},
                None,
                None,
                operation_id="cyber.branches.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        posture: Literal[
            "confirmed", "incomplete", "needs_verification", "never_scanned", "stale", "no_findings"
        ]
        | None = None,
        search: str | None = None,
        state: Literal["running", "complete", "failed", "partial", "verification_pending"]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.CodeAuditBranch]:
        """List audited branches and their security posture."""
        return self._core.page(
            models.CodeAuditBranchPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/branches",
                {},
                {
                    "search": search,
                    "state": state,
                    "posture": posture,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="cyber.branches.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncCyberFindings:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        finding_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.PentestFindingDetail:
        """Get one pentest finding with evidence."""
        return self._core.request(
            models.PentestFindingDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/findings/{finding_id}",
                {"finding_id": finding_id},
                None,
                None,
                operation_id="cyber.findings.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        app_id: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        owasp: str | None = None,
        search: str | None = None,
        severity: Literal["critical", "high", "medium", "low", "info"] | None = None,
        status: Literal["confirmed", "fixed", "dismissed", "needs_verification"] | None = None,
        triage: Literal["none", "in_progress", "awaiting_retest"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.PentestFinding]:
        """List pentest findings."""
        return self._core.page(
            models.PentestFindingPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/findings",
                {},
                {
                    "app_id": app_id,
                    "severity": severity,
                    "status": status,
                    "owasp": owasp,
                    "triage": triage,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="cyber.findings.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncCyber:
    def __init__(self, core: SyncCore) -> None:
        self.apps = _SyncCyberApps(core)
        self.audits = _SyncCyberAudits(core)
        self.branches = _SyncCyberBranches(core)
        self.findings = _SyncCyberFindings(core)


class _SyncEventsEndpoints:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def create(
        self,
        body: models.EventEndpointCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpointCreated:
        """Create an event endpoint: subscribe an HTTPS address to signed events."""
        return self._core.request(
            models.EventEndpointCreated,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/events/endpoints",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def delete(
        self,
        endpoint_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpoint:
        """Delete an event endpoint: stop deliveries and remove their history."""
        return self._core.request(
            models.EventEndpoint,
            build_call(
                "DELETE",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}",
                {"endpoint_id": endpoint_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.delete",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def deliveries(
        self,
        endpoint_id: str,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.EventDelivery]:
        """List deliveries: recent events sent to an endpoint and their outcome."""
        return self._core.page(
            models.EventDeliveryPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}/deliveries",
                {"endpoint_id": endpoint_id},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="events.endpoints.deliveries",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        endpoint_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpoint:
        """Get an event endpoint: its address, events and state."""
        return self._core.request(
            models.EventEndpoint,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}",
                {"endpoint_id": endpoint_id},
                None,
                None,
                operation_id="events.endpoints.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.EventEndpoint]:
        """List event endpoints: every subscription in the workspace."""
        return self._core.page(
            models.EventEndpointPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/events/endpoints",
                {},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="events.endpoints.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def retry_delivery(
        self,
        endpoint_id: str,
        delivery_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventDelivery:
        """
        Send a delivery again: queue a delivered or failed delivery for a fresh round of
        attempts.
        """
        return self._core.request(
            models.EventDelivery,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}/deliveries/{delivery_id}/retries",
                {"endpoint_id": endpoint_id, "delivery_id": delivery_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.retry_delivery",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def rotate_secret(
        self,
        endpoint_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpointSecret:
        """Rotate the signing secret: issue a new one and keep the old one valid for 24 hours."""
        return self._core.request(
            models.EventEndpointSecret,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}/secret-rotations",
                {"endpoint_id": endpoint_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.rotate_secret",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def test(
        self,
        endpoint_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventDelivery:
        """Send a test event: deliver a signed `ping` to the endpoint."""
        return self._core.request(
            models.EventDelivery,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}/tests",
                {"endpoint_id": endpoint_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.test",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def update(
        self,
        endpoint_id: str,
        body: models.EventEndpointUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpoint:
        """Update an event endpoint: change its address, events, description or state."""
        return self._core.request(
            models.EventEndpoint,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}",
                {"endpoint_id": endpoint_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncEventsEvents:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        created_after: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        type: Literal[
            "incident.opened",
            "incident.status_changed",
            "incident.resolved",
            "investigation.completed",
            "fix.proposed",
            "approval.requested",
            "run.finished",
        ]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.EventHistoryItem]:
        """List retained workspace events"""
        return self._core.page(
            models.EventHistoryPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/events",
                {},
                {"limit": limit, "cursor": cursor, "type": type, "created_after": created_after},
                None,
                operation_id="events.events.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncEvents:
    def __init__(self, core: SyncCore) -> None:
        self.endpoints = _SyncEventsEndpoints(core)
        self.events = _SyncEventsEvents(core)


class _SyncGuardrailsPatterns:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def create(
        self,
        body: models.GuardrailPatternCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GuardrailPattern:
        """Add a custom pattern: mask matching values before agents see them."""
        return self._core.request(
            models.GuardrailPattern,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/guardrails/patterns",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="guardrails.patterns.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def delete(
        self,
        pattern_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GuardrailPattern:
        """Delete a custom pattern: stop masking its matches."""
        return self._core.request(
            models.GuardrailPattern,
            build_call(
                "DELETE",
                "/v1/workspaces/{workspace_id}/guardrails/patterns/{pattern_id}",
                {"pattern_id": pattern_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="guardrails.patterns.delete",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        pattern_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GuardrailPattern:
        """Get one custom pattern."""
        return self._core.request(
            models.GuardrailPattern,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/guardrails/patterns/{pattern_id}",
                {"pattern_id": pattern_id},
                None,
                None,
                operation_id="guardrails.patterns.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.GuardrailPattern]:
        """List custom patterns Guardrails masks."""
        return self._core.page(
            models.GuardrailPatternPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/guardrails/patterns",
                {},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="guardrails.patterns.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def update(
        self,
        pattern_id: str,
        body: models.GuardrailPatternUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GuardrailPattern:
        """Update a custom pattern: rename, change, or turn it off."""
        return self._core.request(
            models.GuardrailPattern,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/guardrails/patterns/{pattern_id}",
                {"pattern_id": pattern_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="guardrails.patterns.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncGuardrails:
    def __init__(self, core: SyncCore) -> None:
        self.patterns = _SyncGuardrailsPatterns(core)


class _SyncLibraryItems:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def create(
        self,
        body: models.LibraryItemCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.LibraryItem:
        """Create a Library folder, page or file."""
        return self._core.request(
            models.LibraryItem,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/library/items",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="library.items.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        item_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.LibraryItemDetail:
        """Read a Library item and its current text."""
        return self._core.request(
            models.LibraryItemDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/library/items/{item_id}",
                {"item_id": item_id},
                None,
                None,
                operation_id="library.items.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        folder_id: str | None = None,
        kind: Literal["folder", "page", "file", "artifact"] | None = None,
        limit: int | None = None,
        search: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.LibraryItem]:
        """List or search Library items: folders, pages, files and Artifacts."""
        return self._core.page(
            models.LibraryItemPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/library/items",
                {},
                {
                    "search": search,
                    "folder_id": folder_id,
                    "kind": kind,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="library.items.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def update(
        self,
        item_id: str,
        body: models.LibraryItemUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.LibraryItem:
        """Replace the text of a page or file. History is kept."""
        return self._core.request(
            models.LibraryItem,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/library/items/{item_id}",
                {"item_id": item_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="library.items.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncLibrary:
    def __init__(self, core: SyncCore) -> None:
        self.items = _SyncLibraryItems(core)


class _SyncOptimizeIssues:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        issue_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.OptimizeIssueDetail:
        """Get one Optimize Issue with its write-up."""
        return self._core.request(
            models.OptimizeIssueDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/optimize/issues/{issue_id}",
                {"issue_id": issue_id},
                None,
                None,
                operation_id="optimize.issues.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        connection_id: str | None = None,
        cursor: str | None = None,
        kind: Literal["saving", "change", "limit", "setup"] | None = None,
        limit: int | None = None,
        search: str | None = None,
        severity: Literal["critical", "high", "medium", "low", "info"] | None = None,
        state: Literal["open", "closed", "all"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.OptimizeIssue]:
        """List Optimize Issues: savings, cost changes, limits and setup gaps."""
        return self._core.page(
            models.OptimizeIssuePage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/optimize/issues",
                {},
                {
                    "connection_id": connection_id,
                    "kind": kind,
                    "state": state,
                    "severity": severity,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="optimize.issues.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncOptimizeOverview:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        *,
        connection_id: str,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CostOverview:
        """
        Get month spend, forecast, top services and open Optimize Issues for a cloud Connection.
        """
        return self._core.request(
            models.CostOverview,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/optimize/overview",
                {},
                {"connection_id": connection_id},
                None,
                operation_id="optimize.overview.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncOptimize:
    def __init__(self, core: SyncCore) -> None:
        self.issues = _SyncOptimizeIssues(core)
        self.overview = _SyncOptimizeOverview(core)


class _SyncOrgAudit:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        action: str | None = None,
        actor_id: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        since: str | None = None,
        until: str | None = None,
        workspace_id: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.AuditEvent]:
        """List audit events: who did what across the organization."""
        return self._core.page(
            models.AuditEventPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/org/audit/events",
                {},
                {
                    "since": since,
                    "until": until,
                    "workspace_id": workspace_id,
                    "actor_id": actor_id,
                    "action": action,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="org.audit.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncOrgUsage:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        *,
        since: str,
        until: str,
        workspace_id: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Usage:
        """Get credit usage: credits per day, workspace and feature."""
        return self._core.request(
            models.Usage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/org/usage",
                {},
                {"since": since, "until": until, "workspace_id": workspace_id},
                None,
                operation_id="org.usage.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncOrg:
    def __init__(self, core: SyncCore) -> None:
        self.audit = _SyncOrgAudit(core)
        self.usage = _SyncOrgUsage(core)


class _SyncPolicyApprovalMode:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ApprovalModeSettings:
        """Get the approval mode: how agent actions get approved, per run type."""
        return self._core.request(
            models.ApprovalModeSettings,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/policy/approval-mode",
                {},
                None,
                None,
                operation_id="policy.approval_mode.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def update(
        self,
        body: models.ApprovalModeSettingsUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ApprovalModeSettings:
        """Update the approval mode for one or more run types."""
        return self._core.request(
            models.ApprovalModeSettings,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/policy/approval-mode",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="policy.approval_mode.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncPolicyRules:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        rule_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.PolicyRule:
        """Get one Rule."""
        return self._core.request(
            models.PolicyRule,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/policy/rules/{rule_id}",
                {"rule_id": rule_id},
                None,
                None,
                operation_id="policy.rules.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        effect: Sequence[Literal["allow", "require_approval", "deny"]] | None = None,
        limit: int | None = None,
        search: str | None = None,
        source: Sequence[
            Literal["human", "agent_proposal", "runbook", "legacy", "system", "grant", "template"]
        ]
        | None = None,
        status: Sequence[Literal["proposed", "active", "dismissed", "withdrawn", "replaced"]]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.PolicyRule]:
        """List Rules: what agents may do, must ask for, or may not do."""
        return self._core.page(
            models.PolicyRulePage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/policy/rules",
                {},
                {
                    "status": status,
                    "effect": effect,
                    "source": source,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="policy.rules.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def update(
        self,
        rule_id: str,
        body: models.PolicyRuleUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.PolicyRule:
        """Accept, dismiss, turn off, restore or edit a Rule."""
        return self._core.request(
            models.PolicyRule,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/policy/rules/{rule_id}",
                {"rule_id": rule_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="policy.rules.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncPolicy:
    def __init__(self, core: SyncCore) -> None:
        self.approval_mode = _SyncPolicyApprovalMode(core)
        self.rules = _SyncPolicyRules(core)


class _SyncResolveFixes:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def dismiss(
        self,
        fix_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Fix:
        """Dismiss a fix: record that the remediation will not be carried out."""
        return self._core.request(
            models.Fix,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/fixes/{fix_id}/dismiss",
                {"fix_id": fix_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.fixes.dismiss",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def done(
        self,
        fix_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Fix:
        """Mark a fix as applied: record that the remediation was carried out."""
        return self._core.request(
            models.Fix,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/fixes/{fix_id}/done",
                {"fix_id": fix_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.fixes.done",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        fix_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Fix:
        """Get a fix."""
        return self._core.request(
            models.Fix,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/fixes/{fix_id}",
                {"fix_id": fix_id},
                None,
                None,
                operation_id="resolve.fixes.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        source: Sequence[Literal["incident_remediation", "infra_change"]] | None = None,
        status: Sequence[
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
        ]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.Fix]:
        """List fixes: remediations from incidents and infrastructure changes."""
        return self._core.page(
            models.FixPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/fixes",
                {},
                {"status": status, "source": source, "limit": limit, "cursor": cursor},
                None,
                operation_id="resolve.fixes.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncResolveIncidents:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def cancel_investigation(
        self,
        incident_id: str,
        run_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.InvestigationRun:
        """Cancel an investigation run that is still active."""
        return self._core.request(
            models.InvestigationRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/investigations/{run_id}/cancel",
                {"incident_id": incident_id, "run_id": run_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.incidents.cancel_investigation",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        incident_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Incident:
        """Get one incident."""
        return self._core.request(
            models.Incident,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}",
                {"incident_id": incident_id},
                None,
                None,
                operation_id="resolve.incidents.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get_investigation(
        self,
        incident_id: str,
        run_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.InvestigationRun:
        """Get an investigation run: its status and timing."""
        return self._core.request(
            models.InvestigationRun,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/investigations/{run_id}",
                {"incident_id": incident_id, "run_id": run_id},
                None,
                None,
                operation_id="resolve.incidents.get_investigation",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def investigate(
        self,
        incident_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.InvestigationRun:
        """Start an investigation: run root cause analysis on an incident."""
        return self._core.request(
            models.InvestigationRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/investigations",
                {"incident_id": incident_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.incidents.investigate",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def investigation(
        self,
        incident_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.IncidentInvestigation:
        """Get an incident's root cause analysis: summary, causal graph, remediation."""
        return self._core.request(
            models.IncidentInvestigation,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/investigation",
                {"incident_id": incident_id},
                None,
                None,
                operation_id="resolve.incidents.investigation",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        awaiting: bool | None = None,
        bucket: Sequence[
            Literal[
                "ai_handling", "needs_decision", "not_started", "resolved", "dismissed", "triaged"
            ]
        ]
        | None = None,
        children: bool | None = None,
        cursor: str | None = None,
        from_: str | None = None,
        limit: int | None = None,
        search: str | None = None,
        severity: Sequence[Literal["critical", "high", "medium", "low", "info"]] | None = None,
        status: Sequence[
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
        ]
        | None = None,
        to: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.Incident]:
        """List incidents, newest first."""
        return self._core.page(
            models.IncidentPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents",
                {},
                {
                    "status": status,
                    "bucket": bucket,
                    "severity": severity,
                    "search": search,
                    "from": from_,
                    "to": to,
                    "awaiting": awaiting,
                    "children": children,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="resolve.incidents.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def signals(
        self,
        incident_id: str,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.IncidentSignal]:
        """List the source alerts behind an incident."""
        return self._core.page(
            models.IncidentSignalPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/signals",
                {"incident_id": incident_id},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="resolve.incidents.signals",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def update(
        self,
        incident_id: str,
        body: models.IncidentUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Incident:
        """Change an incident's status or severity."""
        return self._core.request(
            models.Incident,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}",
                {"incident_id": incident_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.incidents.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def verdict(
        self,
        incident_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.IncidentVerdict:
        """
        Get the verdict of an incident investigation: root cause, confidence and the hypotheses
        weighed.
        """
        return self._core.request(
            models.IncidentVerdict,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/verdict",
                {"incident_id": incident_id},
                None,
                None,
                operation_id="resolve.incidents.verdict",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncResolveSignals:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def create(
        self,
        body: models.SignalCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.SignalAccepted:
        """Send a signal: push an alert, deploy or change from your own systems."""
        return self._core.request(
            models.SignalAccepted,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/signals",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.signals.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        signal_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Signal:
        """Get one production event."""
        return self._core.request(
            models.Signal,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/signals/{signal_id}",
                {"signal_id": signal_id},
                None,
                None,
                operation_id="resolve.signals.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        category: Sequence[str] | None = None,
        change: bool | None = None,
        cursor: str | None = None,
        from_: str | None = None,
        limit: int | None = None,
        resource_id: str | None = None,
        search: str | None = None,
        severity: Sequence[str] | None = None,
        source: Sequence[str] | None = None,
        to: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.Signal]:
        """List production events (deploys, changes, alerts) in a time window."""
        return self._core.page(
            models.SignalPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/signals",
                {},
                {
                    "from": from_,
                    "to": to,
                    "category": category,
                    "source": source,
                    "severity": severity,
                    "resource_id": resource_id,
                    "change": change,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="resolve.signals.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncResolve:
    def __init__(self, core: SyncCore) -> None:
        self.fixes = _SyncResolveFixes(core)
        self.incidents = _SyncResolveIncidents(core)
        self.signals = _SyncResolveSignals(core)


class _SyncReviewFindings:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        finding_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReviewFindingDetail:
        """Deprecated: Get one review finding with code context and suggested fix."""
        return self._core.request(
            models.ReviewFindingDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/findings/{finding_id}",
                {"finding_id": finding_id},
                None,
                None,
                operation_id="review.findings.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncReviewIssues:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        issue_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReviewIssueDetail:
        """Get one Review Issue with its write-up."""
        return self._core.request(
            models.ReviewIssueDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/issues/{issue_id}",
                {"issue_id": issue_id},
                None,
                None,
                operation_id="review.issues.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        kind: Literal["change", "pipeline", "pattern", "hotspot", "risk", "debt", "test_gap"]
        | None = None,
        limit: int | None = None,
        search: str | None = None,
        severity: Literal["critical", "high", "medium", "low", "info"] | None = None,
        state: Literal["open", "closed", "all"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.ReviewIssue]:
        """List Review Issues: problems Review found in changes, pipelines and repositories."""
        return self._core.page(
            models.ReviewIssuePage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/issues",
                {},
                {
                    "kind": kind,
                    "state": state,
                    "severity": severity,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="review.issues.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncReviewReleases:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        release_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReleaseDetail:
        """Get one release: blockers, risk factors, next actions, decision."""
        return self._core.request(
            models.ReleaseDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/releases/{release_id}",
                {"release_id": release_id},
                None,
                None,
                operation_id="review.releases.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        project: str | None = None,
        search: str | None = None,
        status: Sequence[
            Literal["analyzing", "failed", "blocked", "clear", "shipped_anyway", "superseded"]
        ]
        | None = None,
        track: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.Release]:
        """List releases and their risk status."""
        return self._core.page(
            models.ReleasePage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/releases",
                {},
                {
                    "project": project,
                    "track": track,
                    "status": status,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="review.releases.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncReviewReviews:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def findings(
        self,
        review_id: str,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        resolved: bool | None = None,
        severity: Sequence[Literal["critical", "high", "medium", "low"]] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.ReviewFinding]:
        """Deprecated: List a review's findings, most severe first."""
        return self._core.page(
            models.ReviewFindingPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/reviews/{review_id}/findings",
                {"review_id": review_id},
                {"resolved": resolved, "severity": severity, "limit": limit, "cursor": cursor},
                None,
                operation_id="review.reviews.findings",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        review_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReviewDetail:
        """Get one review: verdict, score, summary, counts."""
        return self._core.request(
            models.ReviewDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/reviews/{review_id}",
                {"review_id": review_id},
                None,
                None,
                operation_id="review.reviews.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        author: Sequence[str] | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        merged: str | None = None,
        number: int | None = None,
        project: str | None = None,
        provider: Literal["gitlab", "github", "bitbucket", "azure_devops", "aws_codecommit"]
        | None = None,
        search: str | None = None,
        state: Sequence[Literal["open", "merged", "closed", "locked", "unknown"]] | None = None,
        status: Sequence[
            Literal["queued", "in_review", "review_complete", "filtered", "failed", "stopped"]
        ]
        | None = None,
        verdict: Sequence[
            Literal[
                "in_review",
                "approved",
                "review_suggested",
                "changes_requested",
                "failed",
                "filtered",
                "stopped",
            ]
        ]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.Review]:
        """List reviewed merge requests: find a PR's review, or what merged."""
        return self._core.page(
            models.ReviewPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/reviews",
                {},
                {
                    "state": state,
                    "merged": merged,
                    "status": status,
                    "verdict": verdict,
                    "provider": provider,
                    "project": project,
                    "number": number,
                    "author": author,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="review.reviews.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def run(
        self,
        review_id: str,
        body: models.ReviewRunCreate | None = None,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReviewRun:
        """Run the review again on the merge request's latest commit."""
        return self._core.request(
            models.ReviewRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/review/reviews/{review_id}/runs",
                {"review_id": review_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="review.reviews.run",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncReview:
    def __init__(self, core: SyncCore) -> None:
        self.findings = _SyncReviewFindings(core)
        self.issues = _SyncReviewIssues(core)
        self.releases = _SyncReviewReleases(core)
        self.reviews = _SyncReviewReviews(core)


class _SyncToken:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def get(
        self,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Token:
        """Read the calling token: user, role, permissions, allowed workspaces, expiry."""
        return self._core.request(
            models.Token,
            build_call(
                "GET",
                "/v1/token",
                {},
                None,
                None,
                operation_id="token.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncWorkspaceAgents:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        active: bool | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        search: str | None = None,
        type: Literal["default", "custom"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.Agent]:
        """List agents in this workspace."""
        return self._core.page(
            models.AgentPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/workspace/agents",
                {},
                {
                    "search": search,
                    "type": type,
                    "active": active,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="workspace.agents.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncWorkspaceConnections:
    def __init__(self, core: SyncCore) -> None:
        self._core = core

    def gcp_keyless_setup_info(
        self,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GcpKeylessSetupInfo:
        """Get GCP keyless setup parameters for this workspace."""
        return self._core.request(
            models.GcpKeylessSetupInfo,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/workspace/connections/gcp/keyless-setup-info",
                {},
                None,
                None,
                operation_id="workspace.connections.gcp_keyless_setup_info",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def get(
        self,
        connection_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionDetail:
        """Get one Connection: status, status message, tools, latest test."""
        return self._core.request(
            models.ConnectionDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/workspace/connections/{connection_id}",
                {"connection_id": connection_id},
                None,
                None,
                operation_id="workspace.connections.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        kind: Literal["builtin", "mcp"] | None = None,
        limit: int | None = None,
        product: Literal["optimize"] | None = None,
        search: str | None = None,
        status: Sequence[Literal["connected", "testing", "disconnecting", "error"]] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Page[models.Connection]:
        """List installed Connections with their status."""
        return self._core.page(
            models.ConnectionPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/workspace/connections",
                {},
                {
                    "search": search,
                    "kind": kind,
                    "status": status,
                    "product": product,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="workspace.connections.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def test(
        self,
        connection_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionTest:
        """Start a new test of a Connection."""
        return self._core.request(
            models.ConnectionTest,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/workspace/connections/{connection_id}/tests",
                {"connection_id": connection_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="workspace.connections.test",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _SyncWorkspace:
    def __init__(self, core: SyncCore) -> None:
        self.agents = _SyncWorkspaceAgents(core)
        self.connections = _SyncWorkspaceConnections(core)


class _SyncScope(_SyncWorkspace):
    def __init__(self, core: SyncCore) -> None:
        super().__init__(core)
        self._scope_core = core
        self._scoped: dict[str, SyncOperations] = {}

    def __call__(self, id: str) -> SyncOperations:
        cached = self._scoped.get(id)
        if cached is not None:
            return cached
        scoped = SyncOperations(self._scope_core.scoped(id))
        self._scoped[id] = scoped
        return scoped


class SyncOperations:
    def __init__(self, core: SyncCore) -> None:
        self.approvals = _SyncApprovals(core)
        self.chat = _SyncChat(core)
        self.connections = _SyncConnections(core)
        self.cyber = _SyncCyber(core)
        self.events = _SyncEvents(core)
        self.guardrails = _SyncGuardrails(core)
        self.library = _SyncLibrary(core)
        self.optimize = _SyncOptimize(core)
        self.org = _SyncOrg(core)
        self.policy = _SyncPolicy(core)
        self.resolve = _SyncResolve(core)
        self.review = _SyncReview(core)
        self.token = _SyncToken(core)
        self.workspace = _SyncScope(core)


class _AsyncApprovalsRequests:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def decide(
        self,
        request_id: str,
        body: models.ApprovalDecisionCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ApprovalRequest:
        """Answer an approval request: approve or deny it as yourself."""
        return await self._core.request(
            models.ApprovalRequest,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/approvals/requests/{request_id}/decision",
                {"request_id": request_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="approvals.requests.decide",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        request_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ApprovalRequest:
        """Get one approval request: the exact action, requester and expiry."""
        return await self._core.request(
            models.ApprovalRequest,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/approvals/requests/{request_id}",
                {"request_id": request_id},
                None,
                None,
                operation_id="approvals.requests.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        kind: Sequence[
            Literal[
                "agent_cli_write",
                "connection_exec_write",
                "chat_tool_call",
                "subagent",
                "runbook_execution",
            ]
        ]
        | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.ApprovalRequest]:
        """List pending approval requests I can answer."""
        return self._core.page(
            models.ApprovalRequestPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/approvals/requests",
                {},
                {"kind": kind, "limit": limit, "cursor": cursor},
                None,
                operation_id="approvals.requests.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncApprovals:
    def __init__(self, core: AsyncCore) -> None:
        self.requests = _AsyncApprovalsRequests(core)


class _AsyncChatConversations:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        match: Literal["literal", "regex", "fuzzy"] | None = None,
        query: str | None = None,
        since: str | None = None,
        type: Sequence[str] | None = None,
        until: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.Conversation]:
        """List or search past conversations."""
        return self._core.page(
            models.ConversationPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/chat/conversations",
                {},
                {
                    "query": query,
                    "match": match,
                    "since": since,
                    "until": until,
                    "type": type,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="chat.conversations.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncChatRuns:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def cancel(
        self,
        run_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ChatRun:
        """Cancel an agent run that is still active."""
        return await self._core.request(
            models.ChatRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/chat/runs/{run_id}/cancel",
                {"run_id": run_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="chat.runs.cancel",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def create(
        self,
        body: models.ChatRunCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ChatRun:
        """Ask CloudThinker: start an agent run, or continue a conversation."""
        return await self._core.request(
            models.ChatRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/chat/runs",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="chat.runs.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        run_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ChatRun:
        """Get a run's status and, when finished, its answer."""
        return await self._core.request(
            models.ChatRun,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/chat/runs/{run_id}",
                {"run_id": run_id},
                None,
                None,
                operation_id="chat.runs.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        conversation_id: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        status: Sequence[
            Literal["pending", "running", "succeeded", "failed", "required_approval", "cancelled"]
        ]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.ChatRunSummary]:
        """List my recent API runs, newest first."""
        return self._core.page(
            models.ChatRunPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/chat/runs",
                {},
                {
                    "conversation_id": conversation_id,
                    "status": status,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="chat.runs.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncChatTranscripts:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        conversation_id: str,
        *,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ChatTranscript:
        """Read a past conversation: messages, tool calls and totals."""
        return await self._core.request(
            models.ChatTranscript,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/chat/transcripts/{conversation_id}",
                {"conversation_id": conversation_id},
                {"limit": limit},
                None,
                operation_id="chat.transcripts.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncChat:
    def __init__(self, core: AsyncCore) -> None:
        self.conversations = _AsyncChatConversations(core)
        self.runs = _AsyncChatRuns(core)
        self.transcripts = _AsyncChatTranscripts(core)


class _AsyncConnectionsExecutions:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def cancel(
        self,
        execution_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Cancel a running background direct Connection execution."""
        return await self._core.request(
            models.ConnectionExecution,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/executions/{execution_id}/cancel",
                {"execution_id": execution_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="connections.executions.cancel",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        execution_id: str,
        *,
        since: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Get a direct Connection execution and poll background output."""
        return await self._core.request(
            models.ConnectionExecution,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/connections/executions/{execution_id}",
                {"execution_id": execution_id},
                {"since": since},
                None,
                operation_id="connections.executions.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncConnectionsReads:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def create(
        self,
        body: models.ConnectionReadCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Run a direct read-only script against explicit workspace Connections."""
        return await self._core.request(
            models.ConnectionExecution,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/reads",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="connections.reads.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncConnectionsTargets:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def list(
        self,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionTargetList:
        """List Connections eligible for direct execution and their read/write capabilities."""
        return await self._core.request(
            models.ConnectionTargetList,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/connections/targets",
                {},
                None,
                None,
                operation_id="connections.targets.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncConnectionsWrites:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def create(
        self,
        body: models.ConnectionWriteCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.NO_AUTO_RETRY_UNKNOWN,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Request a direct write script against explicit workspace Connections."""
        return await self._core.request(
            models.ConnectionExecution,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/writes",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="connections.writes.create",
                confirm=True,
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def resume(
        self,
        execution_id: str,
        body: models.ConnectionWriteResume | None = None,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.NO_AUTO_RETRY_UNKNOWN,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionExecution:
        """Resume an approved direct Connection write once as its requester."""
        return await self._core.request(
            models.ConnectionExecution,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/writes/{execution_id}/resume",
                {"execution_id": execution_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="connections.writes.resume",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncConnections:
    def __init__(self, core: AsyncCore) -> None:
        self.executions = _AsyncConnectionsExecutions(core)
        self.reads = _AsyncConnectionsReads(core)
        self.targets = _AsyncConnectionsTargets(core)
        self.writes = _AsyncConnectionsWrites(core)


class _AsyncCyberApps:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        app_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CyberApp:
        """Get one pentest app."""
        return await self._core.request(
            models.CyberApp,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/apps/{app_id}",
                {"app_id": app_id},
                None,
                None,
                operation_id="cyber.apps.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.CyberApp]:
        """List pentest apps with severity counts and coverage."""
        return self._core.page(
            models.CyberAppPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/apps",
                {},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="cyber.apps.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncCyberAudits:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def create(
        self,
        body: models.CodeAuditStart,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CodeAuditStarted:
        """Start a static code audit from CI."""
        return await self._core.request(
            models.CodeAuditStarted,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/cyber/audits",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="cyber.audits.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        audit_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CodeAudit:
        """Get one code audit run: status, outcome, top priorities."""
        return await self._core.request(
            models.CodeAudit,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/audits/{audit_id}",
                {"audit_id": audit_id},
                None,
                None,
                operation_id="cyber.audits.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncCyberBranches:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    def findings(
        self,
        branch_id: str,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        search: str | None = None,
        severity: Literal["critical", "high", "medium", "low", "info"] | None = None,
        source: Literal["sast", "security_review"] | None = None,
        status: Sequence[
            Literal[
                "needs_verification",
                "confirmed",
                "false_positive",
                "fixed_undetected",
                "fixed",
                "dismissed",
            ]
        ]
        | None = None,
        triage: Literal["none", "in_progress", "awaiting_retest"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.CodeAuditFinding]:
        """List code audit findings on a branch."""
        return self._core.page(
            models.CodeAuditFindingPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/branches/{branch_id}/findings",
                {"branch_id": branch_id},
                {
                    "status": status,
                    "severity": severity,
                    "source": source,
                    "triage": triage,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="cyber.branches.findings",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        branch_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CodeAuditBranchDetail:
        """Get one audited branch: latest audit and finding counts."""
        return await self._core.request(
            models.CodeAuditBranchDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/branches/{branch_id}",
                {"branch_id": branch_id},
                None,
                None,
                operation_id="cyber.branches.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        posture: Literal[
            "confirmed", "incomplete", "needs_verification", "never_scanned", "stale", "no_findings"
        ]
        | None = None,
        search: str | None = None,
        state: Literal["running", "complete", "failed", "partial", "verification_pending"]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.CodeAuditBranch]:
        """List audited branches and their security posture."""
        return self._core.page(
            models.CodeAuditBranchPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/branches",
                {},
                {
                    "search": search,
                    "state": state,
                    "posture": posture,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="cyber.branches.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncCyberFindings:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        finding_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.PentestFindingDetail:
        """Get one pentest finding with evidence."""
        return await self._core.request(
            models.PentestFindingDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/findings/{finding_id}",
                {"finding_id": finding_id},
                None,
                None,
                operation_id="cyber.findings.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        app_id: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        owasp: str | None = None,
        search: str | None = None,
        severity: Literal["critical", "high", "medium", "low", "info"] | None = None,
        status: Literal["confirmed", "fixed", "dismissed", "needs_verification"] | None = None,
        triage: Literal["none", "in_progress", "awaiting_retest"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.PentestFinding]:
        """List pentest findings."""
        return self._core.page(
            models.PentestFindingPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/cyber/findings",
                {},
                {
                    "app_id": app_id,
                    "severity": severity,
                    "status": status,
                    "owasp": owasp,
                    "triage": triage,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="cyber.findings.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncCyber:
    def __init__(self, core: AsyncCore) -> None:
        self.apps = _AsyncCyberApps(core)
        self.audits = _AsyncCyberAudits(core)
        self.branches = _AsyncCyberBranches(core)
        self.findings = _AsyncCyberFindings(core)


class _AsyncEventsEndpoints:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def create(
        self,
        body: models.EventEndpointCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpointCreated:
        """Create an event endpoint: subscribe an HTTPS address to signed events."""
        return await self._core.request(
            models.EventEndpointCreated,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/events/endpoints",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def delete(
        self,
        endpoint_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpoint:
        """Delete an event endpoint: stop deliveries and remove their history."""
        return await self._core.request(
            models.EventEndpoint,
            build_call(
                "DELETE",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}",
                {"endpoint_id": endpoint_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.delete",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def deliveries(
        self,
        endpoint_id: str,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.EventDelivery]:
        """List deliveries: recent events sent to an endpoint and their outcome."""
        return self._core.page(
            models.EventDeliveryPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}/deliveries",
                {"endpoint_id": endpoint_id},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="events.endpoints.deliveries",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        endpoint_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpoint:
        """Get an event endpoint: its address, events and state."""
        return await self._core.request(
            models.EventEndpoint,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}",
                {"endpoint_id": endpoint_id},
                None,
                None,
                operation_id="events.endpoints.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.EventEndpoint]:
        """List event endpoints: every subscription in the workspace."""
        return self._core.page(
            models.EventEndpointPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/events/endpoints",
                {},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="events.endpoints.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def retry_delivery(
        self,
        endpoint_id: str,
        delivery_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventDelivery:
        """
        Send a delivery again: queue a delivered or failed delivery for a fresh round of
        attempts.
        """
        return await self._core.request(
            models.EventDelivery,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}/deliveries/{delivery_id}/retries",
                {"endpoint_id": endpoint_id, "delivery_id": delivery_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.retry_delivery",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def rotate_secret(
        self,
        endpoint_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpointSecret:
        """Rotate the signing secret: issue a new one and keep the old one valid for 24 hours."""
        return await self._core.request(
            models.EventEndpointSecret,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}/secret-rotations",
                {"endpoint_id": endpoint_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.rotate_secret",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def test(
        self,
        endpoint_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventDelivery:
        """Send a test event: deliver a signed `ping` to the endpoint."""
        return await self._core.request(
            models.EventDelivery,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}/tests",
                {"endpoint_id": endpoint_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.test",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def update(
        self,
        endpoint_id: str,
        body: models.EventEndpointUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.EventEndpoint:
        """Update an event endpoint: change its address, events, description or state."""
        return await self._core.request(
            models.EventEndpoint,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/events/endpoints/{endpoint_id}",
                {"endpoint_id": endpoint_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="events.endpoints.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncEventsEvents:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        created_after: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        type: Literal[
            "incident.opened",
            "incident.status_changed",
            "incident.resolved",
            "investigation.completed",
            "fix.proposed",
            "approval.requested",
            "run.finished",
        ]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.EventHistoryItem]:
        """List retained workspace events"""
        return self._core.page(
            models.EventHistoryPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/events",
                {},
                {"limit": limit, "cursor": cursor, "type": type, "created_after": created_after},
                None,
                operation_id="events.events.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncEvents:
    def __init__(self, core: AsyncCore) -> None:
        self.endpoints = _AsyncEventsEndpoints(core)
        self.events = _AsyncEventsEvents(core)


class _AsyncGuardrailsPatterns:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def create(
        self,
        body: models.GuardrailPatternCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GuardrailPattern:
        """Add a custom pattern: mask matching values before agents see them."""
        return await self._core.request(
            models.GuardrailPattern,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/guardrails/patterns",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="guardrails.patterns.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def delete(
        self,
        pattern_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GuardrailPattern:
        """Delete a custom pattern: stop masking its matches."""
        return await self._core.request(
            models.GuardrailPattern,
            build_call(
                "DELETE",
                "/v1/workspaces/{workspace_id}/guardrails/patterns/{pattern_id}",
                {"pattern_id": pattern_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="guardrails.patterns.delete",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        pattern_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GuardrailPattern:
        """Get one custom pattern."""
        return await self._core.request(
            models.GuardrailPattern,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/guardrails/patterns/{pattern_id}",
                {"pattern_id": pattern_id},
                None,
                None,
                operation_id="guardrails.patterns.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.GuardrailPattern]:
        """List custom patterns Guardrails masks."""
        return self._core.page(
            models.GuardrailPatternPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/guardrails/patterns",
                {},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="guardrails.patterns.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def update(
        self,
        pattern_id: str,
        body: models.GuardrailPatternUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GuardrailPattern:
        """Update a custom pattern: rename, change, or turn it off."""
        return await self._core.request(
            models.GuardrailPattern,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/guardrails/patterns/{pattern_id}",
                {"pattern_id": pattern_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="guardrails.patterns.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncGuardrails:
    def __init__(self, core: AsyncCore) -> None:
        self.patterns = _AsyncGuardrailsPatterns(core)


class _AsyncLibraryItems:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def create(
        self,
        body: models.LibraryItemCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.LibraryItem:
        """Create a Library folder, page or file."""
        return await self._core.request(
            models.LibraryItem,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/library/items",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="library.items.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        item_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.LibraryItemDetail:
        """Read a Library item and its current text."""
        return await self._core.request(
            models.LibraryItemDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/library/items/{item_id}",
                {"item_id": item_id},
                None,
                None,
                operation_id="library.items.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        folder_id: str | None = None,
        kind: Literal["folder", "page", "file", "artifact"] | None = None,
        limit: int | None = None,
        search: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.LibraryItem]:
        """List or search Library items: folders, pages, files and Artifacts."""
        return self._core.page(
            models.LibraryItemPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/library/items",
                {},
                {
                    "search": search,
                    "folder_id": folder_id,
                    "kind": kind,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="library.items.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def update(
        self,
        item_id: str,
        body: models.LibraryItemUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.LibraryItem:
        """Replace the text of a page or file. History is kept."""
        return await self._core.request(
            models.LibraryItem,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/library/items/{item_id}",
                {"item_id": item_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="library.items.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncLibrary:
    def __init__(self, core: AsyncCore) -> None:
        self.items = _AsyncLibraryItems(core)


class _AsyncOptimizeIssues:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        issue_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.OptimizeIssueDetail:
        """Get one Optimize Issue with its write-up."""
        return await self._core.request(
            models.OptimizeIssueDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/optimize/issues/{issue_id}",
                {"issue_id": issue_id},
                None,
                None,
                operation_id="optimize.issues.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        connection_id: str | None = None,
        cursor: str | None = None,
        kind: Literal["saving", "change", "limit", "setup"] | None = None,
        limit: int | None = None,
        search: str | None = None,
        severity: Literal["critical", "high", "medium", "low", "info"] | None = None,
        state: Literal["open", "closed", "all"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.OptimizeIssue]:
        """List Optimize Issues: savings, cost changes, limits and setup gaps."""
        return self._core.page(
            models.OptimizeIssuePage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/optimize/issues",
                {},
                {
                    "connection_id": connection_id,
                    "kind": kind,
                    "state": state,
                    "severity": severity,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="optimize.issues.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncOptimizeOverview:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        *,
        connection_id: str,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.CostOverview:
        """
        Get month spend, forecast, top services and open Optimize Issues for a cloud Connection.
        """
        return await self._core.request(
            models.CostOverview,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/optimize/overview",
                {},
                {"connection_id": connection_id},
                None,
                operation_id="optimize.overview.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncOptimize:
    def __init__(self, core: AsyncCore) -> None:
        self.issues = _AsyncOptimizeIssues(core)
        self.overview = _AsyncOptimizeOverview(core)


class _AsyncOrgAudit:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        action: str | None = None,
        actor_id: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        since: str | None = None,
        until: str | None = None,
        workspace_id: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.AuditEvent]:
        """List audit events: who did what across the organization."""
        return self._core.page(
            models.AuditEventPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/org/audit/events",
                {},
                {
                    "since": since,
                    "until": until,
                    "workspace_id": workspace_id,
                    "actor_id": actor_id,
                    "action": action,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="org.audit.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncOrgUsage:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        *,
        since: str,
        until: str,
        workspace_id: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Usage:
        """Get credit usage: credits per day, workspace and feature."""
        return await self._core.request(
            models.Usage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/org/usage",
                {},
                {"since": since, "until": until, "workspace_id": workspace_id},
                None,
                operation_id="org.usage.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncOrg:
    def __init__(self, core: AsyncCore) -> None:
        self.audit = _AsyncOrgAudit(core)
        self.usage = _AsyncOrgUsage(core)


class _AsyncPolicyApprovalMode:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ApprovalModeSettings:
        """Get the approval mode: how agent actions get approved, per run type."""
        return await self._core.request(
            models.ApprovalModeSettings,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/policy/approval-mode",
                {},
                None,
                None,
                operation_id="policy.approval_mode.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def update(
        self,
        body: models.ApprovalModeSettingsUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ApprovalModeSettings:
        """Update the approval mode for one or more run types."""
        return await self._core.request(
            models.ApprovalModeSettings,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/policy/approval-mode",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="policy.approval_mode.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncPolicyRules:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        rule_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.PolicyRule:
        """Get one Rule."""
        return await self._core.request(
            models.PolicyRule,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/policy/rules/{rule_id}",
                {"rule_id": rule_id},
                None,
                None,
                operation_id="policy.rules.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        effect: Sequence[Literal["allow", "require_approval", "deny"]] | None = None,
        limit: int | None = None,
        search: str | None = None,
        source: Sequence[
            Literal["human", "agent_proposal", "runbook", "legacy", "system", "grant", "template"]
        ]
        | None = None,
        status: Sequence[Literal["proposed", "active", "dismissed", "withdrawn", "replaced"]]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.PolicyRule]:
        """List Rules: what agents may do, must ask for, or may not do."""
        return self._core.page(
            models.PolicyRulePage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/policy/rules",
                {},
                {
                    "status": status,
                    "effect": effect,
                    "source": source,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="policy.rules.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def update(
        self,
        rule_id: str,
        body: models.PolicyRuleUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.PolicyRule:
        """Accept, dismiss, turn off, restore or edit a Rule."""
        return await self._core.request(
            models.PolicyRule,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/policy/rules/{rule_id}",
                {"rule_id": rule_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="policy.rules.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncPolicy:
    def __init__(self, core: AsyncCore) -> None:
        self.approval_mode = _AsyncPolicyApprovalMode(core)
        self.rules = _AsyncPolicyRules(core)


class _AsyncResolveFixes:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def dismiss(
        self,
        fix_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Fix:
        """Dismiss a fix: record that the remediation will not be carried out."""
        return await self._core.request(
            models.Fix,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/fixes/{fix_id}/dismiss",
                {"fix_id": fix_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.fixes.dismiss",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def done(
        self,
        fix_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Fix:
        """Mark a fix as applied: record that the remediation was carried out."""
        return await self._core.request(
            models.Fix,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/fixes/{fix_id}/done",
                {"fix_id": fix_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.fixes.done",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        fix_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Fix:
        """Get a fix."""
        return await self._core.request(
            models.Fix,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/fixes/{fix_id}",
                {"fix_id": fix_id},
                None,
                None,
                operation_id="resolve.fixes.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        source: Sequence[Literal["incident_remediation", "infra_change"]] | None = None,
        status: Sequence[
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
        ]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.Fix]:
        """List fixes: remediations from incidents and infrastructure changes."""
        return self._core.page(
            models.FixPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/fixes",
                {},
                {"status": status, "source": source, "limit": limit, "cursor": cursor},
                None,
                operation_id="resolve.fixes.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncResolveIncidents:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def cancel_investigation(
        self,
        incident_id: str,
        run_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.InvestigationRun:
        """Cancel an investigation run that is still active."""
        return await self._core.request(
            models.InvestigationRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/investigations/{run_id}/cancel",
                {"incident_id": incident_id, "run_id": run_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.incidents.cancel_investigation",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        incident_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Incident:
        """Get one incident."""
        return await self._core.request(
            models.Incident,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}",
                {"incident_id": incident_id},
                None,
                None,
                operation_id="resolve.incidents.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get_investigation(
        self,
        incident_id: str,
        run_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.InvestigationRun:
        """Get an investigation run: its status and timing."""
        return await self._core.request(
            models.InvestigationRun,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/investigations/{run_id}",
                {"incident_id": incident_id, "run_id": run_id},
                None,
                None,
                operation_id="resolve.incidents.get_investigation",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def investigate(
        self,
        incident_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.InvestigationRun:
        """Start an investigation: run root cause analysis on an incident."""
        return await self._core.request(
            models.InvestigationRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/investigations",
                {"incident_id": incident_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.incidents.investigate",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def investigation(
        self,
        incident_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.IncidentInvestigation:
        """Get an incident's root cause analysis: summary, causal graph, remediation."""
        return await self._core.request(
            models.IncidentInvestigation,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/investigation",
                {"incident_id": incident_id},
                None,
                None,
                operation_id="resolve.incidents.investigation",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        awaiting: bool | None = None,
        bucket: Sequence[
            Literal[
                "ai_handling", "needs_decision", "not_started", "resolved", "dismissed", "triaged"
            ]
        ]
        | None = None,
        children: bool | None = None,
        cursor: str | None = None,
        from_: str | None = None,
        limit: int | None = None,
        search: str | None = None,
        severity: Sequence[Literal["critical", "high", "medium", "low", "info"]] | None = None,
        status: Sequence[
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
        ]
        | None = None,
        to: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.Incident]:
        """List incidents, newest first."""
        return self._core.page(
            models.IncidentPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents",
                {},
                {
                    "status": status,
                    "bucket": bucket,
                    "severity": severity,
                    "search": search,
                    "from": from_,
                    "to": to,
                    "awaiting": awaiting,
                    "children": children,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="resolve.incidents.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def signals(
        self,
        incident_id: str,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.IncidentSignal]:
        """List the source alerts behind an incident."""
        return self._core.page(
            models.IncidentSignalPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/signals",
                {"incident_id": incident_id},
                {"limit": limit, "cursor": cursor},
                None,
                operation_id="resolve.incidents.signals",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def update(
        self,
        incident_id: str,
        body: models.IncidentUpdate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Incident:
        """Change an incident's status or severity."""
        return await self._core.request(
            models.Incident,
            build_call(
                "PATCH",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}",
                {"incident_id": incident_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.incidents.update",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def verdict(
        self,
        incident_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.IncidentVerdict:
        """
        Get the verdict of an incident investigation: root cause, confidence and the hypotheses
        weighed.
        """
        return await self._core.request(
            models.IncidentVerdict,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/incidents/{incident_id}/verdict",
                {"incident_id": incident_id},
                None,
                None,
                operation_id="resolve.incidents.verdict",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncResolveSignals:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def create(
        self,
        body: models.SignalCreate,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.SignalAccepted:
        """Send a signal: push an alert, deploy or change from your own systems."""
        return await self._core.request(
            models.SignalAccepted,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/resolve/signals",
                {},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="resolve.signals.create",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        signal_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Signal:
        """Get one production event."""
        return await self._core.request(
            models.Signal,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/signals/{signal_id}",
                {"signal_id": signal_id},
                None,
                None,
                operation_id="resolve.signals.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        category: Sequence[str] | None = None,
        change: bool | None = None,
        cursor: str | None = None,
        from_: str | None = None,
        limit: int | None = None,
        resource_id: str | None = None,
        search: str | None = None,
        severity: Sequence[str] | None = None,
        source: Sequence[str] | None = None,
        to: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.Signal]:
        """List production events (deploys, changes, alerts) in a time window."""
        return self._core.page(
            models.SignalPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/resolve/signals",
                {},
                {
                    "from": from_,
                    "to": to,
                    "category": category,
                    "source": source,
                    "severity": severity,
                    "resource_id": resource_id,
                    "change": change,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="resolve.signals.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncResolve:
    def __init__(self, core: AsyncCore) -> None:
        self.fixes = _AsyncResolveFixes(core)
        self.incidents = _AsyncResolveIncidents(core)
        self.signals = _AsyncResolveSignals(core)


class _AsyncReviewFindings:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        finding_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReviewFindingDetail:
        """Deprecated: Get one review finding with code context and suggested fix."""
        return await self._core.request(
            models.ReviewFindingDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/findings/{finding_id}",
                {"finding_id": finding_id},
                None,
                None,
                operation_id="review.findings.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncReviewIssues:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        issue_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReviewIssueDetail:
        """Get one Review Issue with its write-up."""
        return await self._core.request(
            models.ReviewIssueDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/issues/{issue_id}",
                {"issue_id": issue_id},
                None,
                None,
                operation_id="review.issues.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        kind: Literal["change", "pipeline", "pattern", "hotspot", "risk", "debt", "test_gap"]
        | None = None,
        limit: int | None = None,
        search: str | None = None,
        severity: Literal["critical", "high", "medium", "low", "info"] | None = None,
        state: Literal["open", "closed", "all"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.ReviewIssue]:
        """List Review Issues: problems Review found in changes, pipelines and repositories."""
        return self._core.page(
            models.ReviewIssuePage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/issues",
                {},
                {
                    "kind": kind,
                    "state": state,
                    "severity": severity,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="review.issues.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncReviewReleases:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        release_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReleaseDetail:
        """Get one release: blockers, risk factors, next actions, decision."""
        return await self._core.request(
            models.ReleaseDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/releases/{release_id}",
                {"release_id": release_id},
                None,
                None,
                operation_id="review.releases.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        project: str | None = None,
        search: str | None = None,
        status: Sequence[
            Literal["analyzing", "failed", "blocked", "clear", "shipped_anyway", "superseded"]
        ]
        | None = None,
        track: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.Release]:
        """List releases and their risk status."""
        return self._core.page(
            models.ReleasePage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/releases",
                {},
                {
                    "project": project,
                    "track": track,
                    "status": status,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="review.releases.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncReviewReviews:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    def findings(
        self,
        review_id: str,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        resolved: bool | None = None,
        severity: Sequence[Literal["critical", "high", "medium", "low"]] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.ReviewFinding]:
        """Deprecated: List a review's findings, most severe first."""
        return self._core.page(
            models.ReviewFindingPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/reviews/{review_id}/findings",
                {"review_id": review_id},
                {"resolved": resolved, "severity": severity, "limit": limit, "cursor": cursor},
                None,
                operation_id="review.reviews.findings",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        review_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReviewDetail:
        """Get one review: verdict, score, summary, counts."""
        return await self._core.request(
            models.ReviewDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/reviews/{review_id}",
                {"review_id": review_id},
                None,
                None,
                operation_id="review.reviews.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        author: Sequence[str] | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        merged: str | None = None,
        number: int | None = None,
        project: str | None = None,
        provider: Literal["gitlab", "github", "bitbucket", "azure_devops", "aws_codecommit"]
        | None = None,
        search: str | None = None,
        state: Sequence[Literal["open", "merged", "closed", "locked", "unknown"]] | None = None,
        status: Sequence[
            Literal["queued", "in_review", "review_complete", "filtered", "failed", "stopped"]
        ]
        | None = None,
        verdict: Sequence[
            Literal[
                "in_review",
                "approved",
                "review_suggested",
                "changes_requested",
                "failed",
                "filtered",
                "stopped",
            ]
        ]
        | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.Review]:
        """List reviewed merge requests: find a PR's review, or what merged."""
        return self._core.page(
            models.ReviewPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/review/reviews",
                {},
                {
                    "state": state,
                    "merged": merged,
                    "status": status,
                    "verdict": verdict,
                    "provider": provider,
                    "project": project,
                    "number": number,
                    "author": author,
                    "search": search,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="review.reviews.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def run(
        self,
        review_id: str,
        body: models.ReviewRunCreate | None = None,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ReviewRun:
        """Run the review again on the merge request's latest commit."""
        return await self._core.request(
            models.ReviewRun,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/review/reviews/{review_id}/runs",
                {"review_id": review_id},
                None,
                body,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="review.reviews.run",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncReview:
    def __init__(self, core: AsyncCore) -> None:
        self.findings = _AsyncReviewFindings(core)
        self.issues = _AsyncReviewIssues(core)
        self.releases = _AsyncReviewReleases(core)
        self.reviews = _AsyncReviewReviews(core)


class _AsyncToken:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def get(
        self,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.Token:
        """Read the calling token: user, role, permissions, allowed workspaces, expiry."""
        return await self._core.request(
            models.Token,
            build_call(
                "GET",
                "/v1/token",
                {},
                None,
                None,
                operation_id="token.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncWorkspaceAgents:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    def list(
        self,
        *,
        active: bool | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        search: str | None = None,
        type: Literal["default", "custom"] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.Agent]:
        """List agents in this workspace."""
        return self._core.page(
            models.AgentPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/workspace/agents",
                {},
                {
                    "search": search,
                    "type": type,
                    "active": active,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="workspace.agents.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncWorkspaceConnections:
    def __init__(self, core: AsyncCore) -> None:
        self._core = core

    async def gcp_keyless_setup_info(
        self,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.GcpKeylessSetupInfo:
        """Get GCP keyless setup parameters for this workspace."""
        return await self._core.request(
            models.GcpKeylessSetupInfo,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/workspace/connections/gcp/keyless-setup-info",
                {},
                None,
                None,
                operation_id="workspace.connections.gcp_keyless_setup_info",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def get(
        self,
        connection_id: str,
        *,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionDetail:
        """Get one Connection: status, status message, tools, latest test."""
        return await self._core.request(
            models.ConnectionDetail,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/workspace/connections/{connection_id}",
                {"connection_id": connection_id},
                None,
                None,
                operation_id="workspace.connections.get",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    def list(
        self,
        *,
        cursor: str | None = None,
        kind: Literal["builtin", "mcp"] | None = None,
        limit: int | None = None,
        product: Literal["optimize"] | None = None,
        search: str | None = None,
        status: Sequence[Literal["connected", "testing", "disconnecting", "error"]] | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Pager[models.Connection]:
        """List installed Connections with their status."""
        return self._core.page(
            models.ConnectionPage,
            build_call(
                "GET",
                "/v1/workspaces/{workspace_id}/workspace/connections",
                {},
                {
                    "search": search,
                    "kind": kind,
                    "status": status,
                    "product": product,
                    "limit": limit,
                    "cursor": cursor,
                },
                None,
                operation_id="workspace.connections.list",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )

    async def test(
        self,
        connection_id: str,
        *,
        key: str | None = None,
        etag: str | None = None,
        retry_policy: RetryPolicy = RetryPolicy.STANDARD,
        confirm_target: str | None = None,
        confirm_summary: str | None = None,
        timeout: float | httpx.Timeout | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> models.ConnectionTest:
        """Start a new test of a Connection."""
        return await self._core.request(
            models.ConnectionTest,
            build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/workspace/connections/{connection_id}/tests",
                {"connection_id": connection_id},
                None,
                None,
                key,
                etag,
                retry_policy=retry_policy,
                confirm_target=confirm_target,
                confirm_summary=confirm_summary,
                operation_id="workspace.connections.test",
                timeout=timeout,
                extra_headers=extra_headers,
            ),
        )


class _AsyncWorkspace:
    def __init__(self, core: AsyncCore) -> None:
        self.agents = _AsyncWorkspaceAgents(core)
        self.connections = _AsyncWorkspaceConnections(core)


class _AsyncScope(_AsyncWorkspace):
    def __init__(self, core: AsyncCore) -> None:
        super().__init__(core)
        self._scope_core = core
        self._scoped: dict[str, AsyncOperations] = {}

    def __call__(self, id: str) -> AsyncOperations:
        cached = self._scoped.get(id)
        if cached is not None:
            return cached
        scoped = AsyncOperations(self._scope_core.scoped(id))
        self._scoped[id] = scoped
        return scoped


class AsyncOperations:
    def __init__(self, core: AsyncCore) -> None:
        self.approvals = _AsyncApprovals(core)
        self.chat = _AsyncChat(core)
        self.connections = _AsyncConnections(core)
        self.cyber = _AsyncCyber(core)
        self.events = _AsyncEvents(core)
        self.guardrails = _AsyncGuardrails(core)
        self.library = _AsyncLibrary(core)
        self.optimize = _AsyncOptimize(core)
        self.org = _AsyncOrg(core)
        self.policy = _AsyncPolicy(core)
        self.resolve = _AsyncResolve(core)
        self.review = _AsyncReview(core)
        self.token = _AsyncToken(core)
        self.workspace = _AsyncScope(core)
