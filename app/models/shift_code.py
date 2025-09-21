from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class Reward(BaseModel):
    """Represents a reward from a SHIFT code."""
    
    type: str = Field(..., description="Type of reward (e.g., 'Golden Key', 'Cosmetic', 'Weapon')")
    description: str = Field(..., description="Description of the reward")
    quantity: int = Field(1, description="Quantity of the reward", ge=1)


class ShiftCode(BaseModel):
    """Represents a SHIFT code with all its properties."""
    
    code: str = Field(..., description="The SHIFT code string", min_length=1)
    expiration: Optional[datetime] = Field(
        None, 
        description="When the code expires (None for permanent codes)"
    )
    rewards: List[Reward] = Field(
        ..., 
        description="List of rewards this code provides",
        min_length=1
    )
    active_at: datetime = Field(
        ..., 
        description="When the code becomes active"
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="When this code was added to our system"
    )
    
    @field_validator('expiration', 'active_at', 'created_at')
    @classmethod
    def ensure_timezone_aware(cls, v):
        """Ensure all datetime fields are timezone-aware."""
        if v is not None and v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v
    
    @model_validator(mode='after')
    def validate_expiration_after_active(self):
        """Ensure expiration is after active_at if both are provided."""
        if self.expiration is not None and self.active_at is not None:
            if self.expiration <= self.active_at:
                raise ValueError('Expiration must be after active_at')
        return self
    
    @property
    def is_expired(self) -> bool:
        """Check if the code has expired."""
        if self.expiration is None:
            return False
        return datetime.now(timezone.utc) > self.expiration
    
    @property
    def is_active(self) -> bool:
        """Check if the code is currently active."""
        now = datetime.now(timezone.utc)
        return now >= self.active_at and not self.is_expired


class ShiftCodeCollection(BaseModel):
    """Collection of SHIFT codes with metadata."""
    
    codes: List[ShiftCode] = Field(default_factory=list)
    last_updated: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    
    @field_validator('last_updated')
    @classmethod
    def ensure_last_updated_timezone_aware(cls, v):
        """Ensure last_updated is timezone-aware."""
        if v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v


class ShiftCodeResponse(BaseModel):
    """Response model for API endpoints."""
    
    total_codes: int
    active_codes: int
    expired_codes: int
    permanent_codes: int
    codes: List[ShiftCode]
    last_updated: datetime


class RefreshResponse(BaseModel):
    """Response model for refresh endpoint."""
    
    message: str
    new_codes_added: int
    total_codes: int
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
