import httpx
from typing import List, Dict, Any, Optional
from . import StorageConnector


class DropboxConnector(StorageConnector):
    """Dropbox API v2 connector for ingesting documents.

    Requires a valid Dropbox access token provided via the
    ``DROPBOX_ACCESS_TOKEN`` environment variable.
    """

    def __init__(self, access_token: str | None = None) -> None:
        self.token = access_token or self._load_token()
        self.base_url = "https://api.dropboxapi.com/2"
        self.client = httpx.AsyncClient(timeout=60.0)

    def _load_token(self) -> str | None:
        import os
        return os.environ.get("DROPBOX_ACCESS_TOKEN")

    async def _request(
        self,
        method: str,
        endpoint: str,
        json: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        resp = await self.client.request(method, url, headers=headers, json=json)
        resp.raise_for_status()
        return resp.json()

    async def list_files(
        self,
        path: str = "",
        recursive: bool = True,
    ) -> List[Dict[str, Any]]:
        """List files in a Dropbox path.

        Returns a list of file metadata dicts with at least:
        - .id or .path_lower
        - .name
        - .content_hash or .rev
        """
        endpoint = "/files/list_folder"
        if path:
            endpoint = "/files/list_folder/continue"
        result = await self._request(
            "POST",
            endpoint,
            {"path": path, "recursive": recursive},
        )
        return result.get("entries", [])

    async def download_file(
        self,
        file_path: str,
    ) -> bytes:
        """Download a file's content from Dropbox."""
        # Use content_download for direct download
        result = await self._request(
            "POST",
            "/files/download",
            {"path": file_path},
        )
        # Dropbox returns {"error": ...} or the binary content in some SDKs;
        # the API returns a raw download link via `/oembed`-style, but we use
        # the direct content API which streams the bytes.
        # For httpx-based direct download:
        download_url = f"https://content.dropbox.com/2{file_path.replace('/', '%2F')}"
        resp = await self.client.get(download_url, headers={"Authorization": f"Bearer {self.token}"})
        resp.raise_for_status()
        return resp.content

    async def upload_file(
        self,
        destination_path: str,
        content: bytes,
        overwrite: bool = False,
    ) -> Dict[str, Any]:
        """Upload a file to Dropbox."""
        mode = "overwrite" if overwrite else "add"
        result = await self._request(
            "POST",
            "/files/upload",
            {
                "path": destination_path,
                "mode": mode,
                "autorename": True,
                "mute": False,
                "content": content,
            },
        )
        return result

    async def delete_file(
        self,
        file_path: str,
    ) -> bool:
        """Delete a file from Dropbox."""
        result = await self._request(
            "POST",
            "/files/delete",
            {"path": file_path},
        )
        return result.get(".tag") == "success"
