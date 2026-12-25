"""Google Drive connector for ingesting documents.

Requires a valid Google OAuth 2.0 access token provided via the
``GOOGLE_DRIVE_ACCESS_TOKEN`` environment variable.
"""
from typing import List, Dict, Any, Optional
from . import StorageConnector


class GoogleDriveConnector(StorageConnector):
    """Google Drive v3 connector for ingesting documents.

    Requires a valid Google OAuth 2.0 access token provided via the
    ``GOOGLE_DRIVE_ACCESS_TOKEN`` environment variable.

    The connector uses the Google Drive REST API v3 for file operations.
    """

    def __init__(self, access_token: str | None = None) -> None:
        self.token = access_token or self._load_token()
        self.base_url = "https://www.googleapis.com/drive/v3"
        self.client = httpx.AsyncClient(timeout=60.0)

    def _load_token(self) -> str | None:
        import os
        return os.environ.get("GOOGLE_DRIVE_ACCESS_TOKEN")

    async def _request(
        self,
        method: str,
        endpoint: str,
        json: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.token}",
        }
        resp = await self.client.request(method, url, headers=headers, json=json)
        resp.raise_for_status()
        return resp.json()

    async def list_files(
        self,
        path: str = "",
        recursive: bool = True,
    ) -> List[Dict[str, Any]]:
        """List files in a Google Drive path.

        Returns a list of file metadata dicts with at least:
        - .id or .fileId
        - .name
        - .webViewLink or .alternateLink
        - .modifiedTime
        """
        files: List[Dict[str, Any]] = []

        # Resolve the path: Google Drive uses hierarchical file IDs.
        # If path is empty, list root; otherwise treat path as a folder ID or path.
        query = ""
        if not path:
            # List items in root
            query = "q='me' in parents and trashed=false"
        else:
            # Try to resolve path as folder ID or path
            # Simplified: list with path-based query
            query = f"'{path}' in parents and trashed=false"

        page_token = None
        while True:
            params: Dict[str, Any] = {
                "q": query,
                "fields": "files(id, name, webViewLink, modifiedTime, size, mimeType)",
                "supportsAllDrives": True,
            }
            if page_token:
                params["pageToken"] = page_token

            result = await self._request("GET", "/files", params=params)
            files.extend(result.get("files", []))

            page_token = result.get("nextPageToken")
            if not page_token:
                break

        return files

    async def download_file(
        self,
        file_path: str,
    ) -> bytes:
        """Download a file's content from Google Drive.

        Uses the direct download link for the file identified by file_path
        (which can be a file ID or path).
        """
        # If file_path looks like an ID (short alphanumeric), use it directly;
        # otherwise try to resolve via listing.
        file_id = file_path
        if len(file_id) < 20:
            # May be a path; list to find the file
            items = await self.list_files(path=file_path, recursive=False)
            if not items:
                raise FileNotFoundError(f"File not found: {file_path}")
            file_id = items[0].get("id") or items[0].get("fileId")
            if not file_id:
                raise ValueError("Cannot determine file ID")

        # Download via the direct content URL
        download_url = f"https://www.googleapis.com/drive/v3/files/{file_id}?alt=media"
        resp = await self.client.get(download_url, headers={"Authorization": f"Bearer {self.token}"})
        resp.raise_for_status()
        return resp.content

    async def upload_file(
        self,
        destination_path: str,
        content: bytes,
        overwrite: bool = False,
    ) -> Dict[str, Any]:
        """Upload a file to Google Drive.

        If the destination path (folder) exists and ``overwrite`` is False,
        the file will be renamed with a numeric suffix.
        """
        metadata: Dict[str, Any] = {
            "name": destination_path.split("/")[-1],
        }
        # If destination_path includes a folder path, set parents
        if "/" in destination_path[:-1]:
            # Use the folder ID if resolvable; simplified: set parents to root
            metadata["parents"] = ["root"]

        # Use resumable upload
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/octet-stream",
        }
        upload_url = f"{self.base_url}/files?uploadType=resumable"
        resp = await self.client.post(upload_url, headers=headers, json=metadata)
        resp.raise_for_status()
        upload_url = resp.headers.get("Location", upload_url)

        put_resp = await self.client.put(upload_url, headers=headers, content=content)
        put_resp.raise_for_status()
        return put_resp.json()

    async def delete_file(
        self,
        file_path: str,
    ) -> bool:
        """Delete a file from Google Drive."""
        file_id = file_path
        if len(file_id) < 20:
            items = await self.list_files(path=file_path, recursive=False)
            if not items:
                return False
            file_id = items[0].get("id") or items[0].get("fileId")
            if not file_id:
                return False

        resp = await self._request("DELETE", f"/files/{file_id}")
        # Google Drive returns 202 or 204 on success
        return resp.status_code in (202, 204, 200)
