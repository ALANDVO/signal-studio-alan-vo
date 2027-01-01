# Changelog

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.1 — work-in-progress checkpoint

- Added `NextCloudConnector` class in `backend/app/services/storage/nextcloud.py` for ingesting documents from NextCloud / ownCloud storage
- Added `test_nextcloud_imports_and_has_required_methods` test in `backend/tests/test_storage_connectors.py` verifying the connector implements the `StorageConnector` abstract interface
- Updated `backend/app/services/storage/__init__.py` to export NextCloud connector

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.8.1 — work-in-progress checkpoint

- Added `OneDriveConnector` class in `backend/app/services/storage/onedrive.py`
  for ingesting documents from Microsoft Graph OneDrive
- Added `test_onedrive_imports_and_has_required_methods` test in
  `backend/tests/test_storage_connectors.py` verifying the connector
  implements the `StorageConnector` abstract interface
- Updated `backend/tests/test_storage_connectors.py` with OneDrive connector fixture
- Infrastructure for external cloud storage connectors (Google Drive, NextCloud,
  Dropbox, OneDrive) with base `StorageConnector` ABC and concrete implementations

Known issues: None new for this checkpoint.

## 1.8.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

- Added `MultimodalProcessor` class in `backend/app/services/multimodal_processor.py`
  with methods for extracting, processing, and formatting audio/video messages
- Added `process_multimodal_messages()` for converting messages to LLM-compatible format
- Added `create_multimodal_prompt()` for generating multimodal prompts with audio/image content
- Added comprehensive test suite in `backend/tests/test_multimodal_processor.py`
  with 16 test cases covering audio extraction, video extraction, message processing,
  and prompt creation

Known issues: None new for this checkpoint.
## 1.5.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.1.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.0.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

All notable changes to Signal Studio are documented in this file.

## [1.0.0] - 2026-10-12

### Added
- Conversational DAG validation and repair engine preventing frontend deadlocks from orphan messages (#15189).
- Reasoning isolation parser with configurable `reinject_reasoning` policy to stop ``)

---

Alan Vo · [alanvo.net](https://alanvo.net) · [X: @alanvoasi](https://x.com/alanvoasi)
