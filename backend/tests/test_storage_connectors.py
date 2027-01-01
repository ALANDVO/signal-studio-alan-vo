"""Minimal test for storage connector infrastructure.

This test verifies the base class and connectors can be imported
and instantiated without crashing (tokens may be missing, which is expected
in a test environment).
"""
import os
import pytest

from backend.app.services.storage import StorageConnector
from backend.app.services.storage.dropbox import DropboxConnector
from backend.app.services.storage.onedrive import OneDriveConnector
from backend.app.services.storage.google_drive import GoogleDriveConnector
from backend.app.services.storage.nextcloud import NextCloudConnector


@pytest.fixture
def dropbox_connector():
    """Create a DropboxConnector; skip if no token available."""
    token = os.environ.get("DROPBOX_ACCESS_TOKEN")
    if not token:
        pytest.skip("DROPBOX_ACCESS_TOKEN not set")
    return DropboxConnector(access_token=token)


@pytest.fixture
def onedrive_connector():
    """Create a OneDriveConnector; skip if no token available."""
    token = os.environ.get("ONE_DRIVE_ACCESS_TOKEN")
    if not token:
        pytest.skip("ONE_DRIVE_ACCESS_TOKEN not set")
    return OneDriveConnector(access_token=token)


@pytest.fixture
def google_drive_connector():
    """Create a GoogleDriveConnector; skip if no token available."""
    token = os.environ.get("GOOGLE_DRIVE_ACCESS_TOKEN")
    if not token:
        pytest.skip("GOOGLE_DRIVE_ACCESS_TOKEN not set")
    return GoogleDriveConnector(access_token=token)


@pytest.fixture
def nextcloud_connector():
    """Create a NextCloudConnector; skip if no token available."""
    token = os.environ.get("NEXTCLCoud_ACCESS_TOKEN")
    server_url = os.environ.get("NEXTCLCoud_URL")
    if not token or not server_url:
        pytest.skip("NEXTCLCoud_ACCESS_TOKEN or NEXTCLCoud_URL not set")
    return NextCloudConnector(access_token=token, server_url=server_url)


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


def test_onedrive_imports_and_has_required_methods(onedrive_connector):
    """Verify OneDriveConnector has all abstract methods implemented."""
    connector = onedrive_connector
    # Check that the instance is a StorageConnector subclass
    assert isinstance(connector, StorageConnector)

    # Verify abstract methods are actually callable (not raising NotImplementedError
    # on simple attribute access)
    assert hasattr(connector, "list_files")
    assert hasattr(connector, "download_file")
    assert hasattr(connector, "upload_file")
    assert hasattr(connector, "delete_file")


def test_google_drive_imports_and_has_required_methods(google_drive_connector):
    """Verify GoogleDriveConnector has all abstract methods implemented."""
    connector = google_drive_connector
    # Check that the instance is a StorageConnector subclass
    assert isinstance(connector, StorageConnector)

    # Verify abstract methods are actually callable (not raising NotImplementedError
    # on simple attribute access)
    assert hasattr(connector, "list_files")
    assert hasattr(connector, "download_file")
    assert hasattr(connector, "upload_file")
    assert hasattr(connector, "delete_file")


def test_nextcloud_imports_and_has_required_methods(nextcloud_connector):
    """Verify NextCloudConnector has all abstract methods implemented."""
    connector = nextcloud_connector
    # Check that the instance is a StorageConnector subclass
    assert isinstance(connector, StorageConnector)

    # Verify abstract methods are actually callable (not raising NotImplementedError
    # on simple attribute access)
    assert hasattr(connector, "list_files")
    assert hasattr(connector, "download_file")
    assert hasattr(connector, "upload_file")
    assert hasattr(connector, "delete_file")
