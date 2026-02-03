"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class AddressBase(BaseModel):
    """Base schema for address data"""
    street: str = Field(..., min_length=1, max_length=200, description="Street address")
    city: str = Field(..., min_length=1, max_length=100, description="City")
    state: str = Field(..., min_length=1, max_length=100, description="State/Province")
    country: str = Field(..., min_length=1, max_length=100, description="Country")
    postal_code: str = Field(..., min_length=1, max_length=20, description="Postal/ZIP code")
    
    @validator('street', 'city', 'state', 'country')
    def validate_not_empty(cls, v):
        """Validate that string fields are not empty or only whitespace"""
        if not v or not v.strip():
            logger.warning(f"Validation failed: Empty field value")
            raise ValueError("Field cannot be empty or whitespace only")
        return v.strip()

class AddressCreate(AddressBase):
    """Schema for creating a new address"""
    pass

class AddressUpdate(BaseModel):
    """Schema for updating an address (all fields optional)"""
    street: Optional[str] = Field(None, min_length=1, max_length=200)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    state: Optional[str] = Field(None, min_length=1, max_length=100)
    country: Optional[str] = Field(None, min_length=1, max_length=100)
    postal_code: Optional[str] = Field(None, min_length=1, max_length=20)
    
    @validator('street', 'city', 'state', 'country', 'postal_code')
    def validate_not_empty_if_present(cls, v):
        """Validate that if a field is provided, it's not empty"""
        if v is not None:
            if not v.strip():
                logger.warning(f"Validation failed: Empty field value in update")
                raise ValueError("Field cannot be empty or whitespace only")
            return v.strip()
        return v

class AddressResponse(AddressBase):
    """Schema for address response with all fields including coordinates"""
    id: int
    latitude: float = Field(..., ge=-90, le=90, description="Latitude (-90 to 90)")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude (-180 to 180)")
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class AddressSearch(BaseModel):
    """Schema for address search by distance"""
    latitude: float = Field(..., ge=-90, le=90, description="Center point latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Center point longitude")
    distance_km: float = Field(..., gt=0, description="Search radius in kilometers")
    
    @validator('distance_km')
    def validate_distance(cls, v):
        """Validate distance is reasonable"""
        if v > 10000:  # Arbitrary limit: 10,000 km
            logger.warning(f"Validation failed: Distance too large: {v}km")
            raise ValueError("Distance cannot exceed 10,000 km")
        return v
