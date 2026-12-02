"""Minimal test for storage connector infrastructure.

This test verifies the base class and Dropbox connector can be imported
and instantiated without crashing (token may be missing, which is expected
in a test environment).
"""
import os
import pytest

from backend.app.services.storage import StorageConnector
from backend.app.services.storage.dropbox import DropboxConnector


@pytest.fixture
def dropbox_connector():
    """Create a DropboxConnector; skip if no token available."""
    token = os.environ.get("DROPBOX_ACCESS_TOKEN")
    if not token:
        pytest.skip("DROPBOX_ACCESS_TOKEN not set")
    return DropboxConnector(access_token=token)


def test_base_connector_is_abstract():
    """Ensure StorageConnector cannot be instantiated directly."""
    with pytest.raises(TypeError):
        StorageConnector()  # type: ignore


def test_dropbox_imports_and_has_required_methods(dropbox_connector):
    """Verify DropboxConnector has all abstract methods implemented."""
    connector = dropbox_connector
    # Check that the instance is a StorageConnector subclass
    assert isinstance(connector, StorageConnector)

    # Verify abstract methods are actually callable (not raising NotImplementedError
    # on simple attribute access)
    assert hasattr(connector, "list_files")
    assert hasattr(connector, "download_file")
    assert hasattr(connector, "upload_file")
    assert hasattr(connector, "delete_file")
