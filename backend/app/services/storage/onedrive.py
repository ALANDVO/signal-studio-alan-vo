"""OneDrive (Microsoft Graph) connector for ingesting documents.

Requires a valid Microsoft Graph access token provided via the
``ONE_DRIVE_ACCESS_TOKEN`` environment variable.
"""
from typing import List, Dict, Any, Optional
from . import StorageConnector


class OneDriveConnector(StorageConnector):
    """Microsoft Graph OneDrive connector for ingesting documents.

    Requires a valid Microsoft Graph access token provided via the
    ``ONE_DRIVE_ACCESS_TOKEN`` environment variable.

    The connector uses the beta endpoint for listing items and the
    standard download URL for file content.
    """

    def __init__(self, access_token: str | None = None) -> None:
        self.token = access_token or self._load_token()
        self.base_url = "https://graph.microsoft.com/v1.0"
        self.client = httpx.AsyncClient(timeout=60.0)

    def _load_token(self) -> str | None:
        import os
        return os.environ.get("ONE_DRIVE_ACCESS_TOKEN")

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
        """List files in a OneDrive path.

        Returns a list of file metadata dicts with at least:
        - .id or .remoteId
        - .name
        - .downloadUrl or .c.id
        """
        # Use /drive/root/children for top-level, or /drive/items/{id}/children
        if not path:
            endpoint = "/drive/root/children"
        else:
            # Resolve path to item id first (simplified: assume path is relative to root)
            endpoint = f"/drive/root:{path.replace('/', '/')}/children"

        result = await self._request("GET", endpoint)
        return result.get("value", [])

    async def download_file(
        self,
        file_path: str,
    ) -> bytes:
        """Download a file's content from OneDrive.

        Uses the direct download link from the file metadata.
        """
        # Get the file metadata first to obtain the download URL
        items = await self.list_files(path=file_path, recursive=False)
        if not items:
            raise FileNotFoundError(f"File not found: {file_path}")

        item = items[0]
        download_url = item.get("downloadUrl") or item.get("@content.downloadUrl")
        if not download_url:
            # Fallback: construct direct download URL
            file_id = item.get("id") or item.get("remoteId")
            if file_id:
                download_url = f"https://graph.microsoft.com/v1.0/me/drive/items/{file_id}/content"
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
        """Upload a file to OneDrive.

        If the destination path exists and ``overwrite`` is False, the
        upload will fail (OneDrive behavior).
        """
        # Determine if we're uploading to root or a subpath
        if not destination_path:
            endpoint = "/drive/root:"
        else:
            endpoint = f"/drive/root:{destination_path.replace('/', '/')}"

        # Use PUT with the content
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/octet-stream",
        }
        # OneDrive API expects the content in the body for direct upload
        upload_url = endpoint
        resp = await self.client.put(upload_url, headers=headers, content=content)
        if resp.status_code == 409 and not overwrite:
            # Conflict - item already exists
            return {"status": "skipped", "reason": "item exists"}
        resp.raise_for_status()
        return resp.json()

    async def delete_file(
        self,
        file_path: str,
    ) -> bool:
        """Delete a file from OneDrive."""
        # Resolve the item id via listing
        items = await self.list_files(path=file_path, recursive=False)
        if not items:
            return False

        item_id = items[0].get("id")
        if not item_id:
            return False

        endpoint = f"/drive/items/{item_id}"
        resp = await self._request("DELETE", endpoint)
        return resp.status_code == 200 or resp.status_code == 202
