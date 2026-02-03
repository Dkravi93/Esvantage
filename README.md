# Address Book API

A FastAPI-based REST API for managing addresses with automatic geocoding and distance-based search capabilities.

## Features

- **CRUD Operations**: Create, Read, Update, Delete addresses
- **Automatic Geocoding**: Addresses are automatically converted to coordinates (latitude/longitude)
- **Distance-based Search**: Find addresses within a specified radius from given coordinates
- **SQLite Database**: Persistent storage with SQLAlchemy ORM
- **Input Validation**: Comprehensive validation using Pydantic
- **Logging**: Detailed logging for debugging and monitoring
- **Swagger Documentation**: Automatic API documentation at `/docs`

## Requirements

- Python 3.8+
- See `requirements.txt` for dependencies

## Installation

1. Clone the repository:
```bash
git clone [<repository-url>](https://github.com/Dkravi93/Esvantage.git)
cd address_book
```

2. Create and activate virtual environment:
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the FastAPI development server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at:
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Health Check
- `GET /health` - Check API status

### Address Management
- `POST /addresses/` - Create new address
- `GET /addresses/` - List all addresses (with pagination)
- `GET /addresses/{id}` - Get specific address
- `PUT /addresses/{id}` - Update address
- `DELETE /addresses/{id}` - Delete address

### Search
- `POST /addresses/search/distance` - Find addresses within distance

## Database
The application uses SQLite with the database file `address_book.db` created automatically in the project directory.

## Testing the API

1. Create an Address:
```bash
curl -X 'POST' \
  'http://localhost:8000/addresses/' \
  -H 'Content-Type: application/json' \
  -d '{
    "street": "1600 Amphitheatre Parkway",
    "city": "Mountain View",
    "state": "California",
    "country": "USA",
    "postal_code": "94043"
  }'
```

2. Get All Addresses:
```bash
curl -X 'GET' 'http://localhost:8000/addresses/'
```

3. Search Addresses by Distance:
```bash
curl -X 'POST' \
  'http://localhost:8000/addresses/search/distance' \
  -H 'Content-Type: application/json' \
  -d '{
    "latitude": 37.4220,
    "longitude": -122.0841,
    "distance_km": 10
  }'
```

## Project Structure
```
address_book/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application and endpoints
│   ├── database.py       # Database configuration
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   ├── crud.py           # CRUD operations
│   └── utils.py          # Geocoding and distance utilities
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Geocoding Service
The application uses Nominatim (OpenStreetMap) for geocoding. Note:
- Free service with usage limits
- Requires internet connection
- Add proper error handling for production use

## Production Considerations
For production deployment:
- Use a production ASGI server (e.g., Gunicorn with Uvicorn workers)
- Replace SQLite with PostgreSQL/MySQL
- Implement rate limiting
- Add authentication/authorization
- Use environment variables for configuration
- Consider using a paid geocoding service for higher reliability

## Logging
Logs are configured to show:
- Timestamp
- Logger name
- Log level
- Message

Logs appear in the console where the application is running.
