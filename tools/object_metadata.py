"""
場所: tools/object_metadata.py
内容: オブジェクトメタデータ取得ツール。
目的: 取得結果をテキスト（整形JSON）と create_json_message の両方で返す。
"""

from typing import Any, Generator
import json
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from botocore.exceptions import ClientError
from provider.utils import initialize_s3_client, handle_s3_client_error

class ObjectMetadataTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        bucket_name = tool_parameters.get("bucket_name")
        object_key = tool_parameters.get("object_key")
        
        if not bucket_name or not object_key:
            message = "Bucket name and object key are required."
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
                "bucket": bucket_name,
                "object_key": object_key,
            })
            return

        try:
            client = initialize_s3_client(self, tool_parameters)
            response = client.head_object(Bucket=bucket_name, Key=object_key)
            
            # Extract relevant metadata
            metadata = {
                "bucket": bucket_name,
                "object_key": object_key,
                "content_length": response.get("ContentLength"),
                "content_type": response.get("ContentType"),
                "last_modified": str(response.get("LastModified")),
                "etag": response.get("ETag"),
                "metadata": response.get("Metadata", {}),
            }
            
            yield self.create_text_message(json.dumps(metadata, indent=2, ensure_ascii=False))
            yield self.create_json_message(metadata)
            
        except ClientError as e:
            error_msg = handle_s3_client_error(e, "get object metadata", bucket=bucket_name, key=object_key)
            yield self.create_text_message(error_msg)
            yield self.create_json_message({
                "success": False,
                "error": error_msg,
                "bucket": bucket_name,
                "object_key": object_key,
            })
        except Exception as e:
            message = f"An unexpected error occurred: {str(e)}"
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
                "bucket": bucket_name,
                "object_key": object_key,
            })
