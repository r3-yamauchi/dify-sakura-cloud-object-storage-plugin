"""
場所: tools/operator.py
内容: テキスト読み書き/署名付きURL生成ツール。
目的: すべての結果をテキストとJSONで提供する。
"""

from typing import Any, Generator
from urllib.parse import urlparse
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from botocore.exceptions import ClientError
from provider.utils import initialize_s3_client, handle_s3_client_error

class OperatorTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        s3_uri = tool_parameters.get("s3_uri")
        operation_type = tool_parameters.get("operation_type", "read")
        text_content = tool_parameters.get("text_content")
        generate_presign_url = tool_parameters.get("generate_presign_url", False)
        presign_expiry = int(tool_parameters.get("presign_expiry", 3600))

        if not s3_uri:
            message = "S3 URI is required."
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
                "operation": operation_type,
            })
            return

        parsed_uri = urlparse(s3_uri)
        if parsed_uri.scheme != "s3":
            message = "Invalid S3 URI format. Must start with 's3://'"
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
                "operation": operation_type,
                "s3_uri": s3_uri,
            })
            return

        bucket_name = parsed_uri.netloc
        object_key = parsed_uri.path.lstrip("/")

        if not bucket_name or not object_key:
            message = "Invalid S3 URI. Bucket name and object key are required."
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
                "operation": operation_type,
                "s3_uri": s3_uri,
            })
            return

        try:
            client = initialize_s3_client(self, tool_parameters)

            if operation_type == "write":
                if text_content is None:
                    message = "Text content is required for write operation."
                    yield self.create_text_message(message)
                    yield self.create_json_message({
                        "success": False,
                        "error": message,
                        "operation": operation_type,
                        "bucket": bucket_name,
                        "object_key": object_key,
                    })
                    return
                
                client.put_object(Bucket=bucket_name, Key=object_key, Body=text_content.encode("utf-8"))
                
                if generate_presign_url:
                    url = client.generate_presigned_url(
                        'get_object',
                        Params={'Bucket': bucket_name, 'Key': object_key},
                        ExpiresIn=presign_expiry
                    )
                    payload = {
                        "success": True,
                        "operation": "write",
                        "bucket": bucket_name,
                        "object_key": object_key,
                        "presigned_url": url,
                        "presign_expiry": presign_expiry,
                    }
                    yield self.create_text_message(url)
                    yield self.create_json_message(payload)
                else:
                    message = f"Successfully wrote to {s3_uri}"
                    payload = {
                        "success": True,
                        "operation": "write",
                        "bucket": bucket_name,
                        "object_key": object_key,
                    }
                    yield self.create_text_message(message)
                    yield self.create_json_message(payload)

            else: # read
                if generate_presign_url:
                    url = client.generate_presigned_url(
                        'get_object',
                        Params={'Bucket': bucket_name, 'Key': object_key},
                        ExpiresIn=presign_expiry
                    )
                    payload = {
                        "success": True,
                        "operation": "read",
                        "bucket": bucket_name,
                        "object_key": object_key,
                        "presigned_url": url,
                        "presign_expiry": presign_expiry,
                    }
                    yield self.create_text_message(url)
                    yield self.create_json_message(payload)
                else:
                    response = client.get_object(Bucket=bucket_name, Key=object_key)
                    content = response['Body'].read().decode('utf-8')
                    payload = {
                        "success": True,
                        "operation": "read",
                        "bucket": bucket_name,
                        "object_key": object_key,
                        "content": content,
                    }
                    yield self.create_text_message(content)
                    yield self.create_json_message(payload)

        except ClientError as e:
            error_msg = handle_s3_client_error(e, operation_type, bucket=bucket_name, key=object_key)
            yield self.create_text_message(error_msg)
            yield self.create_json_message({
                "success": False,
                "error": error_msg,
                "operation": operation_type,
                "bucket": bucket_name,
                "object_key": object_key,
            })
        except Exception as e:
            message = f"An unexpected error occurred: {str(e)}"
            yield self.create_text_message(message)
            yield self.create_json_message({
                "success": False,
                "error": message,
                "operation": operation_type,
                "bucket": bucket_name,
                "object_key": object_key,
            })
