"""
場所: tools/object_delete.py
内容: オブジェクト削除ツール。
目的: 削除結果をテキストとJSONで返す。
"""

from typing import Any, Generator
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from botocore.exceptions import ClientError
from provider.utils import initialize_s3_client, handle_s3_client_error

class ObjectDeleteTool(Tool):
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
            client.delete_object(Bucket=bucket_name, Key=object_key)
            
            message = f"Object '{object_key}' deleted from bucket '{bucket_name}'."
            payload = {
                "success": True,
                "bucket": bucket_name,
                "object_key": object_key,
            }
            yield self.create_text_message(message)
            yield self.create_json_message(payload)
            
        except ClientError as e:
            error_msg = handle_s3_client_error(e, "delete object", bucket=bucket_name, key=object_key)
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
