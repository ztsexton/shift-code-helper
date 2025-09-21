import pytest
from datetime import datetime, timezone, timedelta
from app.models.shift_code import ShiftCode, Reward, ShiftCodeCollection, RefreshResponse


class TestReward:
    """Test cases for the Reward model."""
    
    def test_reward_creation_valid(self):
        """Test creating a valid reward."""
        reward = Reward(
            type="Golden Key",
            description="A golden key for special loot",
            quantity=5
        )
        assert reward.type == "Golden Key"
        assert reward.description == "A golden key for special loot"
        assert reward.quantity == 5
    
    def test_reward_default_quantity(self):
        """Test reward with default quantity."""
        reward = Reward(
            type="Cosmetic",
            description="A cool skin"
        )
        assert reward.quantity == 1
    
    def test_reward_invalid_quantity(self):
        """Test reward with invalid quantity."""
        with pytest.raises(ValueError):
            Reward(
                type="Weapon",
                description="A legendary weapon",
                quantity=0
            )


class TestShiftCode:
    """Test cases for the ShiftCode model."""
    
    def test_shift_code_creation_with_expiration(self):
        """Test creating a SHIFT code with expiration."""
        active_at = datetime.now(timezone.utc)
        expiration = active_at + timedelta(days=30)
        
        reward = Reward(type="Golden Key", description="Special key", quantity=3)
        
        code = ShiftCode(
            code="ABCD-EFGH-IJKL",
            expiration=expiration,
            rewards=[reward],
            active_at=active_at
        )
        
        assert code.code == "ABCD-EFGH-IJKL"
        assert code.expiration == expiration
        assert len(code.rewards) == 1
        assert code.active_at == active_at
        assert code.created_at is not None
    
    def test_shift_code_permanent(self):
        """Test creating a permanent SHIFT code (no expiration)."""
        active_at = datetime.now(timezone.utc)
        reward = Reward(type="Cosmetic", description="Permanent skin")
        
        code = ShiftCode(
            code="PERM-ANEN-TKEY",
            expiration=None,
            rewards=[reward],
            active_at=active_at
        )
        
        assert code.code == "PERM-ANEN-TKEY"
        assert code.expiration is None
        assert not code.is_expired
    
    def test_shift_code_invalid_expiration_before_active(self):
        """Test that expiration cannot be before active_at."""
        active_at = datetime.now(timezone.utc)
        expiration = active_at - timedelta(days=1)
        
        reward = Reward(type="Golden Key", description="Key")
        
        with pytest.raises(ValueError, match="Expiration must be after active_at"):
            ShiftCode(
                code="INVALID-CODE",
                expiration=expiration,
                rewards=[reward],
                active_at=active_at
            )
    
    def test_shift_code_empty_rewards_list(self):
        """Test that empty rewards list is invalid."""
        with pytest.raises(ValueError):
            ShiftCode(
                code="NO-REWARDS",
                expiration=None,
                rewards=[],
                active_at=datetime.now(timezone.utc)
            )
    
    def test_is_expired_property(self):
        """Test the is_expired property."""
        # Expired code
        expired_code = ShiftCode(
            code="EXPIRED",
            expiration=datetime.now(timezone.utc) - timedelta(hours=1),
            rewards=[Reward(type="Key", description="Test")],
            active_at=datetime.now(timezone.utc) - timedelta(days=1)
        )
        assert expired_code.is_expired
        
        # Active code
        active_code = ShiftCode(
            code="ACTIVE",
            expiration=datetime.now(timezone.utc) + timedelta(hours=1),
            rewards=[Reward(type="Key", description="Test")],
            active_at=datetime.now(timezone.utc) - timedelta(hours=1)
        )
        assert not active_code.is_expired
        
        # Permanent code
        permanent_code = ShiftCode(
            code="PERMANENT",
            expiration=None,
            rewards=[Reward(type="Key", description="Test")],
            active_at=datetime.now(timezone.utc) - timedelta(hours=1)
        )
        assert not permanent_code.is_expired
    
    def test_is_active_property(self):
        """Test the is_active property."""
        now = datetime.now(timezone.utc)
        
        # Not yet active
        future_code = ShiftCode(
            code="FUTURE",
            expiration=now + timedelta(days=30),
            rewards=[Reward(type="Key", description="Test")],
            active_at=now + timedelta(hours=1)
        )
        assert not future_code.is_active
        
        # Currently active
        active_code = ShiftCode(
            code="ACTIVE",
            expiration=now + timedelta(days=30),
            rewards=[Reward(type="Key", description="Test")],
            active_at=now - timedelta(hours=1)
        )
        assert active_code.is_active
        
        # Expired
        expired_code = ShiftCode(
            code="EXPIRED",
            expiration=now - timedelta(hours=1),
            rewards=[Reward(type="Key", description="Test")],
            active_at=now - timedelta(days=1)
        )
        assert not expired_code.is_active


class TestShiftCodeCollection:
    """Test cases for the ShiftCodeCollection model."""
    
    def test_empty_collection(self):
        """Test creating an empty collection."""
        collection = ShiftCodeCollection()
        assert len(collection.codes) == 0
        assert collection.last_updated is not None
    
    def test_collection_with_codes(self):
        """Test creating a collection with codes."""
        reward = Reward(type="Golden Key", description="Test key")
        code = ShiftCode(
            code="TEST-CODE",
            expiration=None,
            rewards=[reward],
            active_at=datetime.now(timezone.utc)
        )
        
        collection = ShiftCodeCollection(codes=[code])
        assert len(collection.codes) == 1
        assert collection.codes[0].code == "TEST-CODE"
