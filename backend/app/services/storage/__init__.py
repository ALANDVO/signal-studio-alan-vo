from typing import List, Dict, Any, Optional, BinaryIO
from abc import ABC, abstractmethod


class StorageConnector(ABC):
    """Abstract base class for cloud storage document connectors."""

    @abstractmethod
    async def list_files(
        self,
        path: str = "",
        recursive: bool = True,
    ) -> List[Dict[str, Any]]:
        """List files in the given path."""

    @abstractmethod
    async def download_file(
        self,
        file_path: str,
    ) -> bytes:
        """Download a file's contents."""

    @abstractmethod
    async def upload_file(
        self,
        destination_path: str,
        content: bytes,
        overwrite: bool = False,
    ) -> Dict[str, Any]:
        """Upload a file."""

    @abstractmethod
    async def delete_file(
        self,
        file_path: str,
    ) -> bool:
        """Delete a file."""
