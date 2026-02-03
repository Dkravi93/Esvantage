"""
FastAPI application main file with API endpoints
"""
import logging
from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List

from . import crud, models, schemas, database
from .database import get_db, init_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="Address Book API",
    description="A REST API for managing addresses with geocoding capabilities",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc UI
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    """Initialize database on application startup"""
    logger.info("Starting Address Book API...")
    init_db()
    logger.info("Application started successfully")

@app.on_event("shutdown")
def shutdown_event():
    """Log shutdown event"""
    logger.info("Shutting down Address Book API...")

# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint to verify API is running.
    """
    logger.info("Health check requested")
    return {"status": "healthy", "service": "Address Book API"}

# Address CRUD endpoints
@app.post("/addresses/", 
          response_model=schemas.AddressResponse,
          status_code=status.HTTP_201_CREATED,
          tags=["Addresses"],
          summary="Create a new address",
          description="Create a new address with automatic geocoding to get coordinates")
async def create_address(
    address: schemas.AddressCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new address.
    
    - **street**: Street address (required)
    - **city**: City (required)
    - **state**: State/Province (required)
    - **country**: Country (required)
    - **postal_code**: Postal/ZIP code (required)
    
    The address will be automatically geocoded to get latitude and longitude coordinates.
    """
    try:
        logger.info(f"POST /addresses/ called with data: {address.dict()}")
        return crud.create_address(db=db, address=address)
    except ValueError as e:
        logger.error(f"Error creating address: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@app.get("/addresses/", 
         response_model=List[schemas.AddressResponse],
         tags=["Addresses"],
         summary="Get all addresses",
         description="Retrieve all addresses with pagination support")
async def read_addresses(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum records to return"),
    db: Session = Depends(get_db)
):
    """
    Retrieve addresses with pagination.
    
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return (max 1000)
    """
    logger.info(f"GET /addresses/ called with skip={skip}, limit={limit}")
    addresses = crud.get_addresses(db, skip=skip, limit=limit)
    return addresses

@app.get("/addresses/{address_id}", 
         response_model=schemas.AddressResponse,
         tags=["Addresses"],
         summary="Get address by ID",
         description="Retrieve a specific address by its ID")
async def read_address(
    address_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific address by ID.
    
    - **address_id**: The ID of the address to retrieve
    """
    logger.info(f"GET /addresses/{address_id} called")
    db_address = crud.get_address(db, address_id=address_id)
    if db_address is None:
        logger.warning(f"Address ID {address_id} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with ID {address_id} not found"
        )
    return db_address

@app.put("/addresses/{address_id}", 
         response_model=schemas.AddressResponse,
         tags=["Addresses"],
         summary="Update an address",
         description="Update an existing address. If address fields change, coordinates will be re-geocoded")
async def update_address(
    address_id: int,
    address_update: schemas.AddressUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing address.
    
    - **address_id**: The ID of the address to update
    - All address fields are optional. Only provided fields will be updated.
    - If any address fields change, the coordinates will be automatically re-calculated.
    """
    logger.info(f"PUT /addresses/{address_id} called")
    
    try:
        db_address = crud.update_address(db, address_id=address_id, address_update=address_update)
        if db_address is None:
            logger.warning(f"Address ID {address_id} not found for update")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Address with ID {address_id} not found"
            )
        return db_address
    except ValueError as e:
        logger.error(f"Error updating address: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@app.delete("/addresses/{address_id}", 
            tags=["Addresses"],
            summary="Delete an address",
            description="Delete an address by its ID")
async def delete_address(
    address_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete an address.
    
    - **address_id**: The ID of the address to delete
    """
    logger.info(f"DELETE /addresses/{address_id} called")
    
    success = crud.delete_address(db, address_id=address_id)
    if not success:
        logger.warning(f"Address ID {address_id} not found for deletion")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with ID {address_id} not found"
        )
    
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": f"Address with ID {address_id} deleted successfully"}
    )

@app.post("/addresses/search/distance", 
          response_model=List[schemas.AddressResponse],
          tags=["Search"],
          summary="Search addresses by distance",
          description="Find addresses within a specified distance from given coordinates")
async def search_addresses_by_distance(
    search: schemas.AddressSearch,
    db: Session = Depends(get_db)
):
    """
    Search for addresses within a given distance from coordinates.
    
    - **latitude**: Center point latitude (-90 to 90)
    - **longitude**: Center point longitude (-180 to 180)
    - **distance_km**: Search radius in kilometers (greater than 0)
    
    Returns all addresses within the specified distance.
    """
    logger.info(f"POST /addresses/search/distance called with: {search.dict()}")
    
    try:
        addresses = crud.search_addresses_by_distance(db, search=search)
        return addresses
    except Exception as e:
        logger.error(f"Error searching addresses: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during search"
        )

# Custom exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom handler for HTTP exceptions"""
    logger.error(f"HTTPException: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )
