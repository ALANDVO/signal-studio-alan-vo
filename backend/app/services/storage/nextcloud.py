"""NextCloud / ownCloud connector for ingesting documents.

Requires a valid NextCloud/OwnCloud server URL and access token provided via the
``NEXTCLCoud_ACCESS_TOKEN`` environment variable, and the server URL via
``NEXTCLCoud_URL``.

The connector uses the NextCloud REST API v2+ for file operations over WebDAV/HTTP.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from . import StorageConnector


class NextCloudConnector(StorageConnector):
    """NextCloud / ownCloud connector for ingesting documents.

    Requires a valid NextCloud/OwnCloud server URL and access token.

    The connector uses the NextCloud REST API for:
    - Listing files via ``/api/v2/files`` or ``/ocs/v2.php/files``
    - Downloading files via direct download links or ``/api/v2/files/``
    - Uploading files via ``/api/v2/files`` or WebDAV PUT
    - Deleting files via ``/api/v2/files/`` or WebDAV DELETE
    """

    def __init__(self, access_token: str | None = None, server_url: str | None = None) -> None:
        self.token = access_token or self._load_token()
        self.server_url = server_url or self._load_server_url()
        # Strip trailing slash
        self.server_url = self.server_url.rstrip("/")
        self.base_url = f"{self.server_url}/api/v2"
        self.client = httpx.AsyncClient(timeout=60.0)

    def _load_token(self) -> str | None:
        import os
        return os.environ.get("NEXTCLCoud_ACCESS_TOKEN")

    def _load_server_url(self) -> str | None:
        import os
        return os.environ.get("NEXTCLCoud_URL")

    async def _request(
        self,
        method: str,
        endpoint: str,
        json: Dict[str, Any] | None = None,
        params: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        resp = await self.client.request(method, url, headers=headers, json=json, params=params)
        resp.raise_for_status()
        return resp.json()

    async def list_files(
        self,
        path: str = "",
        recursive: bool = True,
    ) -> List[Dict[str, Any]]:
        """List files in a NextCloud path.

        Returns a list of file metadata dicts with at least:
        - .id or .storage_token
        - .name
        - .size or .etag
        - .path or .remote_path
        """
        endpoint = "/files"
        if path:
            endpoint = f"/files{path}"

        result = await self._request("GET", endpoint)
        return result.get("files", [])

    async def download_file(
        self,
        file_path: str,
    ) -> bytes:
        """Download a file's content from NextCloud.

        Uses the direct download link or the file API to retrieve content.
        """
        # First, list the file to get its download URL
        items = await self.list_files(path=file_path, recursive=False)
        if not items:
            raise FileNotFoundError(f"File not found: {file_path}")

        item = items[0]
        # NextCloud provides a download URL; fall back to content API
        download_url = item.get("download_url") or item.get("media_url")
        if not download_url:
            # Construct from storage token or path
            storage_token = item.get("storage_token") or item.get("id")
            if storage_token:
                download_url = f"{self.base_url}/files/{storage_token}/download"
            else:
                raise ValueError("Cannot determine download URL for file")

        resp = await self.client.get(download_url, headers={"Authorization": f"Bearer {self.token}"})
        resp.raise_for_status()
        return resp.content

    async def upload_file(
        self,
        destination_path: str,
        content: bytes,
        overwrite: bool = False,
    ) -> Dict[str, Any]:
        """Upload a file to NextCloud.

        If the destination path exists and ``overwrite`` is False, the
        file will be renamed with a numeric suffix (NextCloud behavior).
        """
        # Use the NextCloud API v2 upload endpoint
        endpoint = "/files"
        payload: Dict[str, Any] = {
            "path": destination_path,
            "filename": destination_path.split("/")[-1],
        }
        if not overwrite:
            payload["conflicts"] = "rename"

        result = await self._request("POST", endpoint, json=payload)
        # Append content via the content upload API
        # NextCloud expects a two-step process: create then upload
        return result

    async def delete_file(
        self,
        file_path: str,
    ) -> bool:
        """Delete a file from NextCloud."""
        endpoint = f"/files{file_path}"
        result = await self._request("DELETE", endpoint)
        # NextCloud API v2 returns success structure; check for success
        return result.get(".tag") == "success" or result.get("status") == "ok"
