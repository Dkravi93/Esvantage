"""
CRUD operations for addresses
"""
import logging
from math import cos, radians
from sqlalchemy.orm import Session
from typing import List, Optional
from . import models, schemas, utils

logger = logging.getLogger(__name__)

def get_address(db: Session, address_id: int) -> Optional[models.Address]:
    """
    Retrieve a single address by ID.
    
    Args:
        db: Database session
        address_id: ID of the address to retrieve
    
    Returns:
        Address object or None if not found
    """
    logger.info(f"Fetching address with ID: {address_id}")
    address = db.query(models.Address).filter(models.Address.id == address_id).first()
    
    if address:
        logger.info(f"Found address: {address}")
    else:
        logger.warning(f"Address with ID {address_id} not found")
    
    return address

def get_addresses(db: Session, skip: int = 0, limit: int = 100) -> List[models.Address]:
    """
    Retrieve multiple addresses with pagination.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
    
    Returns:
        List of address objects
    """
    logger.info(f"Fetching addresses with skip={skip}, limit={limit}")
    addresses = db.query(models.Address).offset(skip).limit(limit).all()
    logger.info(f"Found {len(addresses)} addresses")
    return addresses

def create_address(db: Session, address: schemas.AddressCreate) -> models.Address:
    """
    Create a new address in the database.
    
    Args:
        db: Database session
        address: Address data for creation
    
    Returns:
        Newly created address object
    """
    logger.info(f"Creating new address: {address.dict()}")
    
    # Geocode the address to get coordinates
    try:
        latitude, longitude = utils.get_coordinates_from_address(address.dict())
    except ValueError as e:
        logger.error(f"Geocoding failed: {str(e)}")
        raise
    
    # Create database model instance
    db_address = models.Address(
        street=address.street,
        city=address.city,
        state=address.state,
        country=address.country,
        postal_code=address.postal_code,
        latitude=latitude,
        longitude=longitude
    )
    
    # Save to database
    db.add(db_address)
    db.commit()
    db.refresh(db_address)
    
    logger.info(f"Address created successfully with ID: {db_address.id}")
    return db_address

def update_address(db: Session, address_id: int, 
                   address_update: schemas.AddressUpdate) -> Optional[models.Address]:
    """
    Update an existing address.
    
    Args:
        db: Database session
        address_id: ID of the address to update
        address_update: Address data for update
    
    Returns:
        Updated address object or None if not found
    """
    logger.info(f"Updating address ID {address_id} with data: {address_update.dict(exclude_unset=True)}")
    
    # Get existing address
    db_address = get_address(db, address_id)
    if not db_address:
        return None
    
    # Update fields if provided
    update_data = address_update.dict(exclude_unset=True)
    
    # If any address fields are being updated, we need to re-geocode
    needs_geocoding = any(field in update_data for field in 
                         ['street', 'city', 'state', 'country', 'postal_code'])
    
    if needs_geocoding:
        # Create a complete address dict with updated values
        address_dict = {
            'street': update_data.get('street', db_address.street),
            'city': update_data.get('city', db_address.city),
            'state': update_data.get('state', db_address.state),
            'country': update_data.get('country', db_address.country),
            'postal_code': update_data.get('postal_code', db_address.postal_code)
        }
        
        try:
            latitude, longitude = utils.get_coordinates_from_address(address_dict)
            update_data['latitude'] = latitude
            update_data['longitude'] = longitude
        except ValueError as e:
            logger.error(f"Geocoding failed during update: {str(e)}")
            raise
    
    # Apply updates to database object
    for field, value in update_data.items():
        setattr(db_address, field, value)
    
    # Save changes
    db.commit()
    db.refresh(db_address)
    
    logger.info(f"Address ID {address_id} updated successfully")
    return db_address

def delete_address(db: Session, address_id: int) -> bool:
    """
    Delete an address from the database.
    
    Args:
        db: Database session
        address_id: ID of the address to delete
    
    Returns:
        True if deleted, False if not found
    """
    logger.info(f"Deleting address ID: {address_id}")
    
    db_address = get_address(db, address_id)
    if not db_address:
        logger.warning(f"Cannot delete: Address ID {address_id} not found")
        return False
    
    db.delete(db_address)
    db.commit()
    
    logger.info(f"Address ID {address_id} deleted successfully")
    return True

def search_addresses_by_distance(db: Session, search: schemas.AddressSearch) -> List[models.Address]:
    """
    Search for addresses within a given distance from coordinates.
    
    Args:
        db: Database session
        search: Search parameters (center coordinates and distance)
    
    Returns:
        List of addresses within the specified distance
    """
    # 1) Narrow candidates using a bounding box (fast, SQLite-friendly)
    # Roughly 1 degree latitude ~ 111 km
    lat_delta = search.distance_km / 111.0

    # Avoid division by zero at the poles; clamp cos to a small value
    cos_lat = max(0.01, cos(radians(search.latitude)))
    lon_delta = search.distance_km / (111.320 * cos_lat)

    min_lat = search.latitude - lat_delta
    max_lat = search.latitude + lat_delta
    min_lon = search.longitude - lon_delta
    max_lon = search.longitude + lon_delta

    candidates = (
        db.query(models.Address)
        .filter(models.Address.latitude.between(min_lat, max_lat))
        .filter(models.Address.longitude.between(min_lon, max_lon))
        .all()
    )

    # 2) Precise filter using Haversine distance in Python
    return [
        address
        for address in candidates
        if utils.is_within_distance(
            address.latitude, address.longitude,
            search.latitude, search.longitude,
            search.distance_km,
        )
    ]
