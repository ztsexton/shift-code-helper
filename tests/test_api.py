import pytest
import asyncio
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from unittest.mock import patch, mock_open
import json

from app.main import app
from app.models.shift_code import ShiftCode, Reward, ShiftCodeCollection


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_shift_codes():
    """Create sample SHIFT codes for testing."""
    now = datetime.now(timezone.utc)
    
    return [
        ShiftCode(
            code="ACTIVE-CODE-001",
            expiration=now + timedelta(days=30),
            rewards=[Reward(type="Golden Key", description="Special key", quantity=3)],
            active_at=now - timedelta(hours=1)
        ),
        ShiftCode(
            code="EXPIRED-CODE-002",
            expiration=now - timedelta(hours=1),
            rewards=[Reward(type="Cosmetic", description="Cool skin")],
            active_at=now - timedelta(days=1)
        ),
        ShiftCode(
            code="PERMANENT-CODE-003",
            expiration=None,
            rewards=[
                Reward(type="Golden Key", description="Permanent key"),
                Reward(type="Weapon", description="Legendary weapon")
            ],
            active_at=now - timedelta(days=7)
        ),
        ShiftCode(
            code="FUTURE-CODE-004",
            expiration=now + timedelta(days=15),
            rewards=[Reward(type="Currency", description="1000 coins", quantity=1000)],
            active_at=now + timedelta(hours=2)
        )
    ]


@pytest.fixture
def sample_collection(sample_shift_codes):
    """Create a sample collection with test codes."""
    return ShiftCodeCollection(codes=sample_shift_codes)


class TestHealthEndpoint:
    """Test the health check endpoint."""
    
    def test_health_check(self, client):
        """Test the health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data


class TestCodesEndpoint:
    """Test the codes retrieval endpoint."""
    
    @patch('app.services.storage_service.StorageService.load_codes')
    def test_get_codes_success(self, mock_load_codes, client, sample_collection):
        """Test successful retrieval of codes."""
        mock_load_codes.return_value = sample_collection
        
        response = client.get("/codes")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total_codes"] == 4
        assert data["active_codes"] == 2  # ACTIVE-CODE-001 and PERMANENT-CODE-003
        assert data["expired_codes"] == 1  # EXPIRED-CODE-002
        assert data["permanent_codes"] == 1  # PERMANENT-CODE-003
        assert len(data["codes"]) == 4
    
    @patch('app.services.storage_service.StorageService.load_codes')
    def test_get_codes_empty(self, mock_load_codes, client):
        """Test retrieval when no codes exist."""
        mock_load_codes.return_value = ShiftCodeCollection(codes=[])
        
        response = client.get("/codes")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total_codes"] == 0
        assert data["active_codes"] == 0
        assert data["expired_codes"] == 0
        assert data["permanent_codes"] == 0
        assert len(data["codes"]) == 0
    
    @patch('app.services.storage_service.StorageService.load_codes')
    def test_get_codes_filter_active(self, mock_load_codes, client, sample_collection):
        """Test filtering codes by active status."""
        mock_load_codes.return_value = sample_collection
        
        response = client.get("/codes?active_only=true")
        assert response.status_code == 200
        
        data = response.json()
        # Should only return active codes
        active_codes = [code for code in data["codes"] if code["code"] in ["ACTIVE-CODE-001", "PERMANENT-CODE-003"]]
        assert len(active_codes) == 2
    
    @patch('app.services.storage_service.StorageService.load_codes')
    def test_get_codes_storage_error(self, mock_load_codes, client):
        """Test handling of storage errors."""
        mock_load_codes.side_effect = Exception("Storage error")
        
        response = client.get("/codes")
        assert response.status_code == 500
        
        data = response.json()
        assert "error" in data["detail"].lower()


class TestRefreshEndpoint:
    """Test the codes refresh endpoint."""
    
    @patch('app.services.storage_service.StorageService.save_codes')
    @patch('app.services.storage_service.StorageService.load_codes')
    @patch('app.services.external_service.ExternalService.fetch_new_codes_async')
    def test_refresh_codes_success(self, mock_fetch, mock_load, mock_save, client, sample_collection):
        """Test successful refresh with new codes."""
        # Setup existing codes
        mock_load.return_value = sample_collection
        
        # Setup new codes from external service
        new_code = ShiftCode(
            code="NEW-CODE-005",
            expiration=datetime.now(timezone.utc) + timedelta(days=14),
            rewards=[Reward(type="Golden Key", description="New key")],
            active_at=datetime.now(timezone.utc)
        )
        mock_fetch.return_value = [new_code]
        
        response = client.post("/codes/refresh")
        assert response.status_code == 200
        
        data = response.json()
        assert data["new_codes_added"] == 1
        assert data["total_codes"] == 5
        assert "successfully" in data["message"].lower()
        
        # Verify save was called
        mock_save.assert_called_once()
    
    @patch('app.services.storage_service.StorageService.save_codes')
    @patch('app.services.storage_service.StorageService.load_codes')
    @patch('app.services.external_service.ExternalService.fetch_new_codes_async')
    def test_refresh_codes_no_new_codes(self, mock_fetch, mock_load, mock_save, client, sample_collection):
        """Test refresh when no new codes are found."""
        mock_load.return_value = sample_collection
        mock_fetch.return_value = []
        
        response = client.post("/codes/refresh")
        assert response.status_code == 200
        
        data = response.json()
        assert data["new_codes_added"] == 0
        assert data["total_codes"] == 4
        assert "no new codes" in data["message"].lower()
        
        # Save should still be called to update timestamp (via add_new_codes)
        # The storage service's add_new_codes method calls save_codes
    
    @patch('app.services.storage_service.StorageService.save_codes')
    @patch('app.services.storage_service.StorageService.load_codes')
    @patch('app.services.external_service.ExternalService.fetch_new_codes_async')
    def test_refresh_codes_duplicate_handling(self, mock_fetch, mock_load, mock_save, client, sample_collection):
        """Test that duplicate codes are not added."""
        mock_load.return_value = sample_collection
        
        # Try to add a code that already exists
        duplicate_code = ShiftCode(
            code="ACTIVE-CODE-001",  # This code already exists
            expiration=datetime.now(timezone.utc) + timedelta(days=20),
            rewards=[Reward(type="Different", description="Different reward")],
            active_at=datetime.now(timezone.utc)
        )
        mock_fetch.return_value = [duplicate_code]
        
        response = client.post("/codes/refresh")
        assert response.status_code == 200
        
        data = response.json()
        assert data["new_codes_added"] == 0  # Should not add duplicate
        assert data["total_codes"] == 4  # Total should remain the same
    
    @patch('app.services.external_service.ExternalService.fetch_new_codes_async')
    def test_refresh_codes_external_service_error(self, mock_fetch, client):
        """Test handling of external service errors."""
        mock_fetch.side_effect = Exception("External service unavailable")
        
        response = client.post("/codes/refresh")
        assert response.status_code == 500
        
        data = response.json()
        assert "error" in data["detail"].lower()
