"""
場所: provider/sakura_cloud_object_storage.py
内容: プロバイダーのメタロジックと認証検証を定義する。
目的: 実行前に設定済みの資格情報を一貫した形でチェックする。
"""

from typing import Any

from dify_plugin import ToolProvider


class SakuraCloudObjectStorageProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """プロバイダー設定済みの資格情報を軽量に検証する。"""

        access_key = credentials.get("access_key_id")
        secret_key = credentials.get("secret_access_key")

        if not access_key and not secret_key:
            # 任意設定なので空の場合はそのまま許可する。
            return

        if not access_key or not secret_key:
            raise ValueError(
                "Access Key ID と Secret Access Key はセットで設定してください。"
            )
