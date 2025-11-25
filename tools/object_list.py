"""
場所: tools/object_list.py
内容: オブジェクト一覧取得ツールのエントリポイント。
目的: 指定バケット内のオブジェクト情報をテキストと JSON で返す。
"""

from typing import Any, Generator
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from botocore.exceptions import ClientError
from provider.utils import initialize_s3_client, handle_s3_client_error

class ObjectListTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        bucket_name = tool_parameters.get("bucket_name")
        prefix = tool_parameters.get("prefix", "")
        
        if not bucket_name:
            yield self.create_text_message("Bucket name is required.")
            return

        try:
            client = initialize_s3_client(self, tool_parameters)
            paginator = client.get_paginator('list_objects_v2')
            page_iterator = paginator.paginate(Bucket=bucket_name, Prefix=prefix)

            objects: list[dict[str, Any]] = []
            for page in page_iterator:
                if "Contents" in page:
                    for obj in page["Contents"]:
                        last_modified = obj.get("LastModified")
                        if last_modified is not None and hasattr(last_modified, "isoformat"):
                            last_modified_str = last_modified.isoformat()
                        else:
                            last_modified_str = str(last_modified) if last_modified is not None else None

                        objects.append(
                            {
                                "key": obj.get("Key"),
                                "size": obj.get("Size"),
                                "last_modified": last_modified_str,
                            }
                        )

            if not objects:
                result = "No objects found."
                yield self.create_text_message(result)
                yield self.create_json_message({"objects": []})
                return
            else:
                lines = [
                    f"{entry['key']} (Size: {entry['size']}, LastModified: {entry['last_modified']})"
                    for entry in objects
                ]
                result = "Objects:\n" + "\n".join(lines)
            
            yield self.create_text_message(result)
            yield self.create_json_message({"objects": objects})
            
        except ClientError as e:
            error_msg = handle_s3_client_error(e, "list objects", bucket=bucket_name)
            yield self.create_text_message(error_msg)
        except Exception as e:
            yield self.create_text_message(f"An unexpected error occurred: {str(e)}")
