"""
場所: tools/file_uploader.py
内容: オブジェクトストレージへのファイルアップロードツール。
目的: 成功/失敗をテキストとJSONの両方で返却する。
"""

from typing import Any, Generator
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from botocore.exceptions import ClientError
from provider.utils import initialize_s3_client, handle_s3_client_error

class FileUploaderTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        bucket_name = tool_parameters.get("bucket_name")
        file_obj = tool_parameters.get("file")
        object_key = tool_parameters.get("object_key")
        
        if not bucket_name or not file_obj:
            message = "Bucket name and file are required."
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
                "bucket": bucket_name,
            })
            return

        if not object_key:
            object_key = file_obj.filename

        try:
            client = initialize_s3_client(self, tool_parameters)

            # Read file content
            file_content = file_obj.blob
            mime_type = file_obj.mime_type or 'application/octet-stream'

            client.put_object(
                Bucket=bucket_name,
                Key=object_key,
                Body=file_content,
                ContentType=mime_type
            )

            message = f"File uploaded successfully to s3://{bucket_name}/{object_key}"
            payload = {
                "success": True,
                "bucket": bucket_name,
                "object_key": object_key,
                "mime_type": mime_type,
                "size": len(file_content),
            }
            yield self.create_text_message(message)
            yield self.create_json_message(payload)

        except ClientError as e:
            error_msg = handle_s3_client_error(e, "upload file", bucket=bucket_name, key=object_key)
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
