"""
場所: tools/file_download.py
内容: オブジェクトダウンロードツール。
目的: バイナリ返却に加えてJSONでメタデータを返す。
"""

from typing import Any, Generator
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from botocore.exceptions import ClientError
from provider.utils import initialize_s3_client, handle_s3_client_error
import mimetypes

class FileDownloadTool(Tool):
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
            response = client.get_object(Bucket=bucket_name, Key=object_key)
            
            file_content = response['Body'].read()
            content_type = response.get('ContentType')
            
            if not content_type:
                content_type, _ = mimetypes.guess_type(object_key)
                if not content_type:
                    content_type = 'application/octet-stream'

            # Create a file message
            yield self.create_blob_message(
                blob=file_content,
                meta={
                    "mime_type": content_type
                },
                save_as=object_key.split('/')[-1] # Use the filename part of the key
            )
            yield self.create_json_message({
                "success": True,
                "bucket": bucket_name,
                "object_key": object_key,
                "content_type": content_type,
                "size": len(file_content),
            })
            
        except ClientError as e:
            error_msg = handle_s3_client_error(e, "download file", bucket=bucket_name, key=object_key)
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
