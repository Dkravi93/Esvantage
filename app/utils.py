"""
Utility functions for geocoding and distance calculation
"""
import logging
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
from math import radians, sin, cos, sqrt, atan2
from typing import Tuple, Optional

logger = logging.getLogger(__name__)

# Initialize geocoder with a user agent
geolocator = Nominatim(user_agent="address_book_app")

def get_coordinates_from_address(address_dict: dict) -> Tuple[float, float]:
    """
    Geocode an address to get latitude and longitude coordinates.
    
    Args:
        address_dict: Dictionary containing address components
    
    Returns:
        Tuple of (latitude, longitude)
    
    Raises:
        ValueError: If address cannot be geocoded
    """
    try:
        # Create address string for geocoding
        address_str = f"{address_dict['street']}, {address_dict['city']}, {address_dict['state']} {address_dict['postal_code']}, {address_dict['country']}"
        
        logger.info(f"Geocoding address: {address_str}")
        
        # Geocode the address
        location = geolocator.geocode(address_str, timeout=10)
        
        if not location:
            logger.error(f"Could not geocode address: {address_str}")
            raise ValueError(f"Could not find coordinates for address: {address_str}")
        
        logger.info(f"Successfully geocoded address to: {location.latitude}, {location.longitude}")
        return (location.latitude, longitude := location.longitude)
    
    except (GeocoderTimedOut, GeocoderServiceError) as e:
        logger.error(f"Geocoding service error: {str(e)}")
        raise ValueError(f"Geocoding service unavailable. Please try again later.")
    
    except Exception as e:
        logger.error(f"Unexpected error during geocoding: {str(e)}")
        raise ValueError(f"Failed to process address: {str(e)}")

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the Haversine distance between two points in kilometers.
    
    Args:
        lat1, lon1: Latitude and longitude of first point
        lat2, lon2: Latitude and longitude of second point
    
    Returns:
        Distance in kilometers
    """
    # Earth radius in kilometers
    R = 6371.0
    
    # Convert degrees to radians
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)
    
    # Differences
    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad
    
    # Haversine formula
    a = sin(dlat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    
    distance = R * c
    return distance

def is_within_distance(point_lat: float, point_lon: float, 
                      center_lat: float, center_lon: float, 
                      max_distance_km: float) -> bool:
    """
    Check if a point is within a specified distance from a center point.
    
    Args:
        point_lat, point_lon: Coordinates of the point to check
        center_lat, center_lon: Coordinates of the center point
        max_distance_km: Maximum allowed distance in kilometers
    
    Returns:
        True if the point is within the distance, False otherwise
    """
    distance = calculate_distance(point_lat, point_lon, center_lat, center_lon)
    return distance <= max_distance_km
