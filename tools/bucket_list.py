"""
場所: tools/bucket_list.py
内容: バケット一覧取得ツール。
目的: テキストとJSONの両方で結果を提示する。
"""

from typing import Any, Generator
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from botocore.exceptions import ClientError
from provider.utils import initialize_s3_client, handle_s3_client_error

class BucketListTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            client = initialize_s3_client(self, tool_parameters)
            response = client.list_buckets()

            buckets = [bucket["Name"] for bucket in response.get("Buckets", [])]

            result = "Buckets:\n" + "\n".join(f"- {b}" for b in buckets) if buckets else "No buckets found."

            yield self.create_text_message(result)
            yield self.create_json_message({"buckets": buckets})
            
        except ClientError as e:
            error_msg = handle_s3_client_error(e, "list buckets")
            yield self.create_text_message(error_msg)
            yield self.create_json_message({
                "success": False,
                "error": error_msg,
            })
        except Exception as e:
            message = f"An unexpected error occurred: {str(e)}"
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
            })
