"""
場所: tools/bucket_create.py
内容: バケット作成ツール。
目的: 成功と失敗をテキスト/JSON両形式で返す。
"""

from typing import Any, Generator
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from botocore.exceptions import ClientError
from provider.utils import initialize_s3_client, handle_s3_client_error

class BucketCreateTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        bucket_name = tool_parameters.get("bucket_name")
        if not bucket_name:
            message = "Bucket name is required."
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
            })
            return

        try:
            client = initialize_s3_client(self, tool_parameters)
            client.create_bucket(Bucket=bucket_name)
            
            message = f"Bucket '{bucket_name}' created successfully."
            payload = {
                "success": True,
                "bucket": bucket_name,
            }
            yield self.create_text_message(message)
            yield self.create_json_message(payload)
            
        except ClientError as e:
            error_msg = handle_s3_client_error(e, "create bucket", bucket=bucket_name)
            yield self.create_text_message(error_msg)
            yield self.create_json_message({
                "success": False,
                "error": error_msg,
                "bucket": bucket_name,
            })
        except Exception as e:
            message = f"An unexpected error occurred: {str(e)}"
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
                "bucket": bucket_name,
            })
