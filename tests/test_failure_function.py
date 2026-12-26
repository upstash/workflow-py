"""Tests for the error message passed to the failure function."""

import asyncio
import base64
import json
from typing import Any, Dict, List, Optional, cast

import pytest
from qstash import AsyncQStash, QStash

from tests.utils import MOCK_QSTASH_SERVER_URL, WORKFLOW_ENDPOINT
from upstash_workflow import AsyncWorkflowContext, WorkflowContext
from upstash_workflow.asyncio.workflow_parser import (
    _handle_failure as _handle_failure_async,
)
from upstash_workflow.constants import WORKFLOW_FAILURE_HEADER
from upstash_workflow.workflow_parser import _handle_failure
from upstash_workflow.workflow_types import _AsyncRequest, _SyncRequest


class FailureRequest:
    headers = {WORKFLOW_FAILURE_HEADER: "true"}


def _failure_payload(body: Optional[str]) -> str:
    return json.dumps(
        {
            "status": 504,
            "header": {},
            "body": base64.b64encode(body.encode()).decode() if body else body,
            "url": WORKFLOW_ENDPOINT,
            "sourceBody": "",
            "workflowRunId": "wfr-id",
        }
    )


def _fallback_message(body: str) -> str:
    return f"Couldn't parse 'failResponse' in 'failure_function', received: '{body}'"


BODIES_AND_MESSAGES = [
    ('{"error": "ValueError", "message": "my-error"}', "my-error"),
    (
        "An error occurred with your deployment\n\nFUNCTION_INVOCATION_TIMEOUT",
        _fallback_message(
            "An error occurred with your deployment\n\nFUNCTION_INVOCATION_TIMEOUT"
        ),
    ),
    ('["my-error"]', _fallback_message('["my-error"]')),
    (None, _fallback_message("{}")),
]


@pytest.mark.parametrize("body,expected", BODIES_AND_MESSAGES)
def test_failure_function_message(body: Optional[str], expected: str) -> None:
    messages: List[str] = []

    def route_function(context: WorkflowContext[Any]) -> None:
        context.run("step", lambda: None)

    def failure_function(
        context: WorkflowContext[Any],
        status: int,
        message: str,
        headers: Dict[str, str],
    ) -> None:
        messages.append(message)

    result = _handle_failure(
        cast(_SyncRequest, FailureRequest()),
        _failure_payload(body),
        QStash("mock-token", base_url=MOCK_QSTASH_SERVER_URL),
        json.loads,
        route_function,
        failure_function,
        {},
        3,
    )

    assert result == "is-failure-callback"
    assert messages == [expected]


@pytest.mark.parametrize("body,expected", BODIES_AND_MESSAGES)
def test_failure_function_message_async(body: Optional[str], expected: str) -> None:
    messages: List[str] = []

    async def step() -> None:
        pass

    async def route_function(context: AsyncWorkflowContext[Any]) -> None:
        await context.run("step", step)

    async def failure_function(
        context: AsyncWorkflowContext[Any],
        status: int,
        message: str,
        headers: Dict[str, str],
    ) -> None:
        messages.append(message)

    result = asyncio.run(
        _handle_failure_async(
            cast(_AsyncRequest, FailureRequest()),
            _failure_payload(body),
            AsyncQStash("mock-token", base_url=MOCK_QSTASH_SERVER_URL),
            json.loads,
            route_function,
            failure_function,
            {},
            3,
        )
    )

    assert result == "is-failure-callback"
    assert messages == [expected]
