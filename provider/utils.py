"""
場所: provider/utils.py
内容: S3 クライアント初期化と例外整形の共通処理。
目的: 重複ロジックを排除し、安全な資格情報処理を提供する。
"""

from typing import Any, Optional
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

DEFAULT_ENDPOINT_URL = "https://s3.isk01.sakurastorage.jp"
DEFAULT_REGION_NAME = "jp-north-1"


def _resolve_credential(tool: Any, tool_parameters: dict[str, Any], key: str, default: Optional[str] = None) -> Optional[str]:
    """ツールパラメータ > ランタイム設定 > デフォルトの順で値を解決する。"""

    if tool_parameters.get(key):
        return tool_parameters[key]

    runtime_credentials = getattr(tool.runtime, "credentials", {}) or {}
    value = runtime_credentials.get(key)
    if value:
        return value

    return default


def initialize_s3_client(tool: Any, tool_parameters: dict[str, Any]) -> Any:
    """Sakura Cloud Object Storage 用の boto3 S3 クライアントを初期化する。"""

    access_key_id = _resolve_credential(tool, tool_parameters, "access_key_id")
    secret_access_key = _resolve_credential(tool, tool_parameters, "secret_access_key")
    endpoint_url = _resolve_credential(
        tool,
        tool_parameters,
        "endpoint_url",
        DEFAULT_ENDPOINT_URL,
    )
    region_name = _resolve_credential(
        tool,
        tool_parameters,
        "region_name",
        DEFAULT_REGION_NAME,
    )

    if not access_key_id or not secret_access_key:
        raise ValueError("Access Key ID と Secret Access Key が設定されていません。")

    config = Config(
        region_name=region_name,
        signature_version='s3v4'
    )

    client = boto3.client(
        's3',
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key_id,
        aws_secret_access_key=secret_access_key,
        config=config
    )

    return client

def handle_s3_client_error(exc: ClientError, operation: str, bucket: Optional[str] = None, key: Optional[str] = None) -> str:
    """
    Handles boto3 ClientError and returns a user-friendly error message.
    """
    error_code = exc.response.get("Error", {}).get("Code", "Unknown")
    error_message = exc.response.get("Error", {}).get("Message", str(exc))
    
    base_msg = f"Failed to {operation}"
    if bucket:
        base_msg += f" on bucket '{bucket}'"
    if key:
        base_msg += f" with key '{key}'"
        
    return f"{base_msg}. Error: {error_code} - {error_message}"
