"""Tests for scan service"""
import pytest
import os
import tempfile
import shutil
from datetime import date
from app.services import scan_service
from app.models import App, DirectoryGroup, Lifecycle, AppStatus


@pytest.fixture
def temp_directory():
    """Create a temporary directory for testing"""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


def test_scan_directory(temp_directory):
    """Test scanning a directory"""
    # Create some test folders
    os.makedirs(os.path.join(temp_directory, "App1"))
    os.makedirs(os.path.join(temp_directory, "App2"))
    os.makedirs(os.path.join(temp_directory, "App3"))
    
    # Create a file (should be ignored)
    with open(os.path.join(temp_directory, "file.txt"), "w") as f:
        f.write("test")
    
    folders = scan_service.scan_directory(temp_directory)
    
    assert len(folders) == 3
    folder_names = [name for name, _ in folders]
    assert "App1" in folder_names
    assert "App2" in folder_names
    assert "App3" in folder_names


def test_scan_directory_not_found():
    """Test scanning a non-existent directory"""
    with pytest.raises(FileNotFoundError):
        scan_service.scan_directory("C:\\nonexistent\\directory")


def test_import_apps_create_new(db_session, temp_directory, monkeypatch):
    """Test importing new apps"""
    # Create test folders
    os.makedirs(os.path.join(temp_directory, "NewApp1"))
    os.makedirs(os.path.join(temp_directory, "NewApp2"))
    
    # Mock the get_directory_path function
    def mock_get_directory_path(directory_group):
        return temp_directory
    
    monkeypatch.setattr(scan_service, "get_directory_path", mock_get_directory_path)
    
    result = scan_service.import_apps_from_scan(db_session, DirectoryGroup.AESA)
    
    assert result["created"] == 2
    assert result["updated"] == 0
    assert result["retired"] == 0
    assert result["reactivated"] == 0
    
    # Verify apps were created
    apps = db_session.query(App).all()
    assert len(apps) == 2
    app_names = [app.name for app in apps]
    assert "NewApp1" in app_names
    assert "NewApp2" in app_names


def test_import_apps_retire_missing(db_session, temp_directory, monkeypatch):
    """Test retiring apps that are no longer in the directory"""
    # Create an app in the database
    existing_app = App(
        name="OldApp",
        path=os.path.join(temp_directory, "OldApp"),
        directory_group=DirectoryGroup.AESA,
        status=AppStatus.OK,
        lifecycle=Lifecycle.ACTIVE
    )
    db_session.add(existing_app)
    db_session.commit()
    
    # Mock the get_directory_path function
    def mock_get_directory_path(directory_group):
        return temp_directory
    
    monkeypatch.setattr(scan_service, "get_directory_path", mock_get_directory_path)
    
    # Scan (empty directory, so the app should be retired)
    result = scan_service.import_apps_from_scan(db_session, DirectoryGroup.AESA)
    
    assert result["created"] == 0
    assert result["retired"] == 1
    
    # Verify app was retired
    db_session.refresh(existing_app)
    assert existing_app.lifecycle == Lifecycle.RETIRED
    assert existing_app.retired_at == date.today()
    assert existing_app.retired_reason == "Removed from repository (scan)"


def test_import_apps_reactivate(db_session, temp_directory, monkeypatch):
    """Test reactivating a retired app that reappears"""
    # Create a retired app in the database
    retired_app = App(
        name="RetiredApp",
        path=os.path.join(temp_directory, "RetiredApp"),
        directory_group=DirectoryGroup.PESOS,
        status=AppStatus.OK,
        lifecycle=Lifecycle.RETIRED,
        retired_at=date.today(),
        retired_reason="Test retirement"
    )
    db_session.add(retired_app)
    db_session.commit()
    
    # Create the folder
    os.makedirs(os.path.join(temp_directory, "RetiredApp"))
    
    # Mock the get_directory_path function
    def mock_get_directory_path(directory_group):
        return temp_directory
    
    monkeypatch.setattr(scan_service, "get_directory_path", mock_get_directory_path)
    
    # Scan
    result = scan_service.import_apps_from_scan(db_session, DirectoryGroup.PESOS)
    
    assert result["reactivated"] == 1
    assert result["created"] == 0
    
    # Verify app was reactivated
    db_session.refresh(retired_app)
    assert retired_app.lifecycle == Lifecycle.ACTIVE
    assert retired_app.retired_at is None
    assert retired_app.retired_reason is None


def test_import_apps_update_existing(db_session, temp_directory, monkeypatch):
    """Test updating an existing app"""
    # Create an app with a different name
    existing_app = App(
        name="OldName",
        path=os.path.join(temp_directory, "NewName"),
        directory_group=DirectoryGroup.AESA,
        status=AppStatus.OK,
        lifecycle=Lifecycle.ACTIVE
    )
    db_session.add(existing_app)
    db_session.commit()
    
    # Create the folder with the new name
    os.makedirs(os.path.join(temp_directory, "NewName"))
    
    # Mock the get_directory_path function
    def mock_get_directory_path(directory_group):
        return temp_directory
    
    monkeypatch.setattr(scan_service, "get_directory_path", mock_get_directory_path)
    
    # Scan
    result = scan_service.import_apps_from_scan(db_session, DirectoryGroup.AESA)
    
    assert result["updated"] == 1
    
    # Verify app name was updated
    db_session.refresh(existing_app)
    assert existing_app.name == "NewName"
