"""Tests for decoding uncompressed and zstd-compressed workflow payloads."""

import json
import base64
from typing import Any, Dict, List, Optional, cast

import pytest
import zstandard
from qstash import AsyncQStash, QStash

from tests.utils import MOCK_QSTASH_SERVER_URL, WORKFLOW_ENDPOINT
from upstash_workflow import AsyncWorkflowContext, WorkflowContext
from upstash_workflow.asyncio.workflow_parser import (
    _handle_failure as _handle_failure_async,
)
from upstash_workflow.constants import WORKFLOW_FAILURE_HEADER
from upstash_workflow.utils import _decode_base64
from upstash_workflow.workflow_parser import (
    _handle_failure,
    _parse_payload,
    _parse_request,
)
from upstash_workflow.workflow_types import _AsyncRequest, _SyncRequest

# Sample body from https://github.com/upstash/workflow-py/issues/35
ISSUE_SAMPLE_B64 = (
    "KLUv/QBIZQMAwocXGYC5OfhG1KSglKWqu1HS75rcuD2dgzyRFQ0LS9yLoT6yyQfKozST5Rx6q8Zo+"
    "Va+sZBDcuj397smUOWumj4y9kBp1csmJ8gZmDEbB9GKAez3C9IPgXgKXgQz9vttigMAg+kq9ZbQrzID"
)
ISSUE_SAMPLE_TEXT = (
    '{"error":"OnePasswordError","message":"Failed to fetch secret from 1Password: '
    'error resolving secret reference: no vault matched the secret reference query"}'
)
NORMAL_PAYLOAD = '{"hello":"world"}'


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _zstd_b64(text: str, *, write_content_size: bool) -> str:
    compressed = zstandard.ZstdCompressor(
        write_content_size=write_content_size
    ).compress(text.encode("utf-8"))
    return _b64(compressed)


def _workflow_payload(initial_body: str, step_body: str) -> str:
    return json.dumps(
        [
            {"messageId": "msg_init", "body": initial_body},
            {
                "messageId": "msg_step",
                "callType": "step",
                "body": step_body,
            },
        ]
    )


def _step_json(output: str) -> str:
    return json.dumps(
        {
            "stepId": 1,
            "stepName": "step1",
            "stepType": "Run",
            "out": output,
            "concurrent": 1,
        }
    )


class FailureRequest:
    headers = {WORKFLOW_FAILURE_HEADER: "true"}


def _failure_payload(body: str, source_body: str) -> str:
    return json.dumps(
        {
            "status": 500,
            "header": {},
            "body": body,
            "url": WORKFLOW_ENDPOINT,
            "sourceBody": source_body,
            "workflowRunId": "wfr-id",
        }
    )


def test_decode_issue_sample_payload() -> None:
    assert _decode_base64(ISSUE_SAMPLE_B64) == ISSUE_SAMPLE_TEXT


def test_decode_normal_payload() -> None:
    assert _decode_base64(_b64(NORMAL_PAYLOAD.encode("utf-8"))) == NORMAL_PAYLOAD


@pytest.mark.parametrize("write_content_size", [True, False])
def test_decode_generated_zstd_payload(write_content_size: bool) -> None:
    encoded = _zstd_b64(NORMAL_PAYLOAD, write_content_size=write_content_size)
    assert _decode_base64(encoded) == NORMAL_PAYLOAD


def test_parse_payload_with_compressed_and_normal_bodies() -> None:
    compressed_initial = ISSUE_SAMPLE_B64
    compressed_step = _zstd_b64(
        _step_json("compressed-step-result"), write_content_size=False
    )
    raw_initial_payload, steps = _parse_payload(
        _workflow_payload(compressed_initial, compressed_step)
    )

    assert raw_initial_payload == ISSUE_SAMPLE_TEXT
    assert steps[0].out == ISSUE_SAMPLE_TEXT
    assert steps[1].step_name == "step1"
    assert steps[1].out == "compressed-step-result"

    normal_initial = _b64(NORMAL_PAYLOAD.encode("utf-8"))
    normal_step = _b64(_step_json("normal-step-result").encode("utf-8"))
    raw_initial_payload, steps = _parse_payload(
        _workflow_payload(normal_initial, normal_step)
    )

    assert raw_initial_payload == NORMAL_PAYLOAD
    assert steps[1].out == "normal-step-result"


def test_parse_request_used_by_sync_and_async_serve() -> None:
    compressed_step = _zstd_b64(
        _step_json("compressed-step-result"), write_content_size=False
    )
    parsed = _parse_request(
        _workflow_payload(ISSUE_SAMPLE_B64, compressed_step),
        is_first_invocation=False,
    )
    assert parsed.raw_initial_payload == ISSUE_SAMPLE_TEXT
    assert parsed.steps[1].out == "compressed-step-result"

    parsed = _parse_request(
        _workflow_payload(
            _b64(NORMAL_PAYLOAD.encode("utf-8")),
            _b64(_step_json("normal-step-result").encode("utf-8")),
        ),
        is_first_invocation=False,
    )
    assert parsed.raw_initial_payload == NORMAL_PAYLOAD
    assert parsed.steps[1].out == "normal-step-result"


def test_sync_failure_handler_decodes_compressed_and_normal_bodies() -> None:
    messages: List[str] = []
    initial_payloads: List[Optional[str]] = []

    def route_function(context: WorkflowContext[Any]) -> None:
        context.run("step", lambda: None)

    def failure_function(
        context: WorkflowContext[Any],
        status: int,
        message: str,
        headers: Dict[str, str],
    ) -> None:
        messages.append(message)
        initial_payloads.append(context.request_payload)

    compressed_result = _handle_failure(
        cast(_SyncRequest, FailureRequest()),
        _failure_payload(ISSUE_SAMPLE_B64, ISSUE_SAMPLE_B64),
        QStash("mock-token", base_url=MOCK_QSTASH_SERVER_URL),
        lambda payload: payload,
        route_function,
        failure_function,
        {},
        3,
    )
    normal_error = '{"error":"ValueError","message":"my-error"}'
    normal_result = _handle_failure(
        cast(_SyncRequest, FailureRequest()),
        _failure_payload(
            _b64(normal_error.encode("utf-8")),
            _b64(NORMAL_PAYLOAD.encode("utf-8")),
        ),
        QStash("mock-token", base_url=MOCK_QSTASH_SERVER_URL),
        lambda payload: payload,
        route_function,
        failure_function,
        {},
        3,
    )

    assert compressed_result == "is-failure-callback"
    assert normal_result == "is-failure-callback"
    assert messages == [
        "Failed to fetch secret from 1Password: error resolving secret reference: "
        "no vault matched the secret reference query",
        "my-error",
    ]
    assert initial_payloads == [ISSUE_SAMPLE_TEXT, NORMAL_PAYLOAD]


@pytest.mark.asyncio
async def test_async_failure_handler_decodes_compressed_and_normal_bodies() -> None:
    messages: List[str] = []
    initial_payloads: List[Optional[str]] = []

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
        initial_payloads.append(context.request_payload)

    compressed_result = await _handle_failure_async(
        cast(_AsyncRequest, FailureRequest()),
        _failure_payload(ISSUE_SAMPLE_B64, ISSUE_SAMPLE_B64),
        AsyncQStash("mock-token", base_url=MOCK_QSTASH_SERVER_URL),
        lambda payload: payload,
        route_function,
        failure_function,
        {},
        3,
    )
    normal_error = '{"error":"ValueError","message":"my-error"}'
    normal_result = await _handle_failure_async(
        cast(_AsyncRequest, FailureRequest()),
        _failure_payload(
            _b64(normal_error.encode("utf-8")),
            _b64(NORMAL_PAYLOAD.encode("utf-8")),
        ),
        AsyncQStash("mock-token", base_url=MOCK_QSTASH_SERVER_URL),
        lambda payload: payload,
        route_function,
        failure_function,
        {},
        3,
    )

    assert compressed_result == "is-failure-callback"
    assert normal_result == "is-failure-callback"
    assert messages == [
        "Failed to fetch secret from 1Password: error resolving secret reference: "
        "no vault matched the secret reference query",
        "my-error",
    ]
    assert initial_payloads == [ISSUE_SAMPLE_TEXT, NORMAL_PAYLOAD]
