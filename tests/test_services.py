import pytest
import json
import tempfile
import os
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, mock_open

from app.services.storage_service import StorageService
from app.services.external_service import ExternalService
from app.models.shift_code import ShiftCode, Reward, ShiftCodeCollection


class TestStorageService:
    """Test cases for the StorageService."""
    
    @pytest.fixture
    def temp_file(self):
        """Create a temporary file for testing."""
        fd, path = tempfile.mkstemp(suffix='.json')
        os.close(fd)
        yield path
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass
    
    @pytest.fixture
    def sample_codes(self):
        """Create sample codes for testing."""
        now = datetime.now(timezone.utc)
        return [
            ShiftCode(
                code="TEST-001",
                expiration=now + timedelta(days=30),
                rewards=[Reward(type="Golden Key", description="Test key")],
                active_at=now
            ),
            ShiftCode(
                code="TEST-002",
                expiration=None,
                rewards=[Reward(type="Cosmetic", description="Test skin")],
                active_at=now - timedelta(hours=1)
            )
        ]
    
    def test_save_and_load_codes(self, temp_file, sample_codes):
        """Test saving and loading codes."""
        storage = StorageService(temp_file)
        collection = ShiftCodeCollection(codes=sample_codes)
        
        # Save codes
        storage.save_codes(collection)
        
        # Verify file exists and has content
        assert os.path.exists(temp_file)
        with open(temp_file, 'r') as f:
            data = json.load(f)
            assert len(data['codes']) == 2
        
        # Load codes
        loaded_collection = storage.load_codes()
        assert len(loaded_collection.codes) == 2
        assert loaded_collection.codes[0].code == "TEST-001"
        assert loaded_collection.codes[1].code == "TEST-002"
    
    def test_load_codes_file_not_exists(self, temp_file):
        """Test loading codes when file doesn't exist."""
        os.unlink(temp_file)  # Remove the file
        storage = StorageService(temp_file)
        
        collection = storage.load_codes()
        assert len(collection.codes) == 0
        assert isinstance(collection, ShiftCodeCollection)
    
    def test_load_codes_invalid_json(self, temp_file):
        """Test loading codes with invalid JSON."""
        # Write invalid JSON to file
        with open(temp_file, 'w') as f:
            f.write("invalid json content")
        
        storage = StorageService(temp_file)
        with pytest.raises(json.JSONDecodeError):
            storage.load_codes()
    
    def test_add_new_codes(self, temp_file, sample_codes):
        """Test adding new codes to existing collection."""
        storage = StorageService(temp_file)
        initial_collection = ShiftCodeCollection(codes=sample_codes[:1])
        storage.save_codes(initial_collection)
        
        # Add new codes
        new_codes = sample_codes[1:]
        result_count = storage.add_new_codes(new_codes)
        
        assert result_count == 1
        
        # Verify codes were added
        collection = storage.load_codes()
        assert len(collection.codes) == 2
    
    def test_add_duplicate_codes(self, temp_file, sample_codes):
        """Test that duplicate codes are not added."""
        storage = StorageService(temp_file)
        initial_collection = ShiftCodeCollection(codes=sample_codes)
        storage.save_codes(initial_collection)
        
        # Try to add the same codes again
        result_count = storage.add_new_codes(sample_codes)
        
        assert result_count == 0  # No new codes should be added
        
        # Verify no duplicates
        collection = storage.load_codes()
        assert len(collection.codes) == 2


class TestExternalService:
    """Test cases for the ExternalService."""
    
    def test_fetch_new_codes_mock_data(self):
        """Test fetching mock codes from external service."""
        service = ExternalService()
        codes = service.fetch_new_codes()
        
        assert isinstance(codes, list)
        # Mock service can return 0-5 codes, so we just check the structure
        # when codes are returned
        for code in codes:
            assert isinstance(code, ShiftCode)
            assert code.code is not None
            assert len(code.rewards) > 0
            assert code.active_at is not None
    
    def test_fetch_new_codes_different_calls(self):
        """Test that different calls can return different mock data."""
        service = ExternalService()
        
        codes1 = service.fetch_new_codes()
        codes2 = service.fetch_new_codes()
        
        # Mock service should potentially return different codes
        # or at least maintain consistency
        assert isinstance(codes1, list)
        assert isinstance(codes2, list)
    
    def test_fetch_new_codes_returns_list(self):
        """Test that the mock service returns a list of codes."""
        service = ExternalService()
        codes = service.fetch_new_codes()
        
        assert isinstance(codes, list)
        # Verify the structure of returned codes
        for code in codes:
            assert isinstance(code, ShiftCode)
            assert code.code is not None
            assert len(code.rewards) > 0
            assert code.active_at is not None
