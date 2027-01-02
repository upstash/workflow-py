import io
import re
import secrets
import base64
import logging
import importlib

from upstash_workflow.error import WorkflowError

NANOID_CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
NANOID_LENGTH = 21

# Zstandard frame magic, stored little-endian (0xFD2FB528).
_ZSTD_MAGIC = b"\x28\xb5\x2f\xfd"

_logger = logging.getLogger(__name__)


def _nanoid() -> str:
    return "".join([secrets.choice(NANOID_CHARS) for _ in range(NANOID_LENGTH)])


_CONTROL = r"\x00-\x1f\x7f"
_FORBIDDEN_IN_SEGMENT = re.compile(rf"[/?#{_CONTROL}]")
# Scheme and host, then optionally a path and a query or fragment. A backslash
# is only allowed in the query or fragment.
_WORKFLOW_URL = re.compile(
    rf"https?://[^/?#\\{_CONTROL}]+(?:(/[^?#\\{_CONTROL}]*)(?:[?#][^{_CONTROL}]*)?)?"
)


def _is_dot_segment(segment: str) -> bool:
    # whitespace is ignored and "%2e" counts as a dot
    segment = re.sub(rf"[\s{_CONTROL}]", "", segment)
    return segment.lower().replace("%2e", ".") in (".", "..")


def _path_segment(value: str, name: str = "Id") -> str:
    """Checks that an id can be used as a single segment of a request path."""
    if not isinstance(value, str):
        raise WorkflowError(f"{name} must be a string.")
    if not value:
        raise WorkflowError(f"{name} cannot be empty.")
    # A backslash is allowed in an id, but "." and ".." are not allowed on
    # either side of one.
    if any(_is_dot_segment(part) for part in value.split("\\")):
        raise WorkflowError(f'{name} cannot be "." or "..".')
    if _FORBIDDEN_IN_SEGMENT.search(value) or value != value.strip():
        raise WorkflowError(
            f"{name} cannot contain '/', '?', '#' or control characters, "
            "or start or end with whitespace."
        )
    return value


def _destination_path(url: str) -> str:
    """Checks that a workflow url can be used as the destination of a publish request."""
    match = _WORKFLOW_URL.fullmatch(url) if isinstance(url, str) else None
    if not match or any(
        _is_dot_segment(segment) for segment in (match.group(1) or "").split("/")
    ):
        raise WorkflowError("Workflow url is not usable as a destination.")
    return url


def _decompress_zstd(data: bytes) -> bytes:
    """
    Decompress a zstd frame.

    Prefers the standard library decoder on Python 3.14+. On older versions,
    uses the zstandard package. QStash frames may omit the content size, so
    decompression has to stream instead of using a one-shot buffer sized from
    the frame header.
    """
    try:
        stdlib_zstd = importlib.import_module("compression.zstd")
    except ImportError:
        stdlib_zstd = None

    if stdlib_zstd is not None:
        decompressed = stdlib_zstd.decompress(data)
        if not isinstance(decompressed, bytes):
            raise WorkflowError("Failed to decompress a zstd workflow payload.")
        return decompressed

    try:
        zstandard = importlib.import_module("zstandard")
    except ImportError as error:
        raise WorkflowError(
            "Received a zstd-compressed workflow payload, but no zstd decoder "
            "is available. Use Python 3.14 or newer, or install the zstandard "
            "package."
        ) from error

    decompressor = zstandard.ZstdDecompressor()
    with decompressor.stream_reader(io.BytesIO(data)) as reader:
        decompressed = reader.read()
    if not isinstance(decompressed, bytes):
        raise WorkflowError("Failed to decompress a zstd workflow payload.")
    return decompressed


def _decode_payload_bytes(decoded_bytes: bytes, encoding: str) -> str:
    if decoded_bytes.startswith(_ZSTD_MAGIC):
        decoded_bytes = _decompress_zstd(decoded_bytes)
        encoding = "utf-8"
    return decoded_bytes.decode(encoding)


def _decode_base64(base64_str: str) -> str:
    try:
        decoded_bytes = base64.b64decode(base64_str)
        return _decode_payload_bytes(decoded_bytes, "utf-8")
    except WorkflowError:
        raise
    except Exception as error:
        _logger.error(
            f"Upstash Qstash: Failed while decoding base64 '{base64_str}'."
            f" Falling back to standard base64 decoding. {error}"
        )
        decoded_bytes = base64.b64decode(base64_str)
        return _decode_payload_bytes(decoded_bytes, "ascii")
