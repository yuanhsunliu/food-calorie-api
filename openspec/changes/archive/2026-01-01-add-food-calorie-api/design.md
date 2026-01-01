# Design Document: Food Calorie API with MCP Integration

## Context
This is the initial implementation of a food calorie tracking system. The system needs to be simple, maintainable, and integrate with AI agents through MCP protocol. The tech stack prioritizes standard Python libraries and avoids complex dependencies like databases or caching layers.

## Goals / Non-Goals

### Goals
- Provide simple REST API for food calorie tracking
- Enable MCP integration for AI agent access
- Use CSV for data persistence (as specified in project constraints)
- Follow OpenAPI v3 standards for documentation
- Maintain PEP8 code style
- Support basic analytics (daily totals, averages)

### Non-Goals
- User authentication/authorization (explicitly excluded per project constraints)
- Real-time updates or WebSocket connections
- Complex nutritional analysis beyond calories
- Multi-user support or data isolation
- Database migrations or ORM patterns

## Decisions

### Decision 1: Data Storage Format
**What**: Use CSV with the following schema:
```
id,timestamp,food_name,calories,notes
1,2026-01-01T10:30:00Z,Apple,95,Morning snack
```

**Why**: 
- Project constraint requires CSV-only storage
- Simple to implement with Python's built-in `csv` module
- Human-readable for debugging
- Easy to backup and version control

**Alternatives considered**:
- SQLite: More robust but violates "no database" constraint
- JSON file: Less structured, harder to query efficiently

**CSV Escaping Strategy**:
- Use `csv.QUOTE_MINIMAL` - only quotes fields when necessary (contains comma, newline, or quote)
- Automatically handled by Python's csv module
- Example: `123,2026-01-01T10:30:00Z,"Apple, Red Delicious",95.5,"Line 1
Line 2"`
- No manual escaping required in application code

### Decision 2: API Design Pattern
**What**: Use Flask-RESTful with resource-based routing

**Why**:
- Project specifies flask-restful
- Provides clean REST semantics
- Built-in request parsing and validation
- Easy to generate OpenAPI docs

### Decision 3: MCP Integration Architecture
**What**: Implement MCP server as separate module that wraps the Flask API logic

**Why**:
- Separation of concerns (HTTP vs MCP protocols)
- Reuse business logic between API and MCP
- MCP tools map directly to API operations
- Enables both REST and agent-based access

**MCP Tools to expose**:
- `add_food_entry` - Add new food with calories
- `list_food_entries` - Query food history with filters
- `get_calorie_stats` - Retrieve statistics

### Decision 4: File Locking Strategy
**What**: Use Python's `fcntl` module (Unix) or `msvcrt` (Windows) for CSV file locking

**Why**:
- Prevents race conditions during concurrent writes
- Standard library solution
- Minimal overhead for expected usage patterns

**Risk**: May not scale to high concurrency, but acceptable for target use case

### Decision 5: ID Generation
**What**: Use auto-incrementing integers stored in CSV

**Why**:
- Simple to implement
- Sufficient for single-file storage
- No UUID dependencies needed

**Alternative**: Could use timestamps, but integers are more compact

## Data Model

```
FoodEntry:
  id: int (auto-increment)
  timestamp: ISO8601 string (UTC, provided by client or server-generated)
  food_name: string (required, 1-200 chars)
  calories: float (required, >= 0, <= 10000, max 1 decimal place)
  notes: string (optional, max 500 chars)
```

**Timestamp Rules**:
- Client MAY provide timestamp in ISO8601 UTC format (e.g., `2026-01-01T10:30:00Z`)
- If not provided, server uses current time
- Timestamp MUST NOT be in the future
- Allows users to log historical meals

**Calories Precision**:
- Accepts float values with up to 1 decimal place
- Values with more precision are rounded: `165.123` → `165.1`
- Rationale: Balances accuracy with practical nutrition tracking needs

## API Endpoints

### POST /api/foods
Create new food entry
```json
Request:
{
  "food_name": "Chicken Breast",
  "calories": 165.5,
  "timestamp": "2026-01-01T10:30:00Z",  // optional
  "notes": "Grilled, 100g"              // optional
}

Response: 201 Created
{
  "id": 123,
  "timestamp": "2026-01-01T10:30:00Z",
  "food_name": "Chicken Breast",
  "calories": 165.5,
  "notes": "Grilled, 100g"
}

Error Response: 400 Bad Request
{
  "error": "Validation failed",
  "code": "INVALID_INPUT",
  "details": [
    {
      "field": "calories",
      "message": "Must be between 0 and 10000"
    },
    {
      "field": "timestamp",
      "message": "Cannot be in the future"
    }
  ]
}
```

### GET /api/foods
List food entries with optional filters
```
Query params:
  - start_date: ISO8601 date
  - end_date: ISO8601 date
  - limit: int (default 100)
  - offset: int (default 0)

Response: 200 OK
{
  "total": 250,
  "entries": [...]
}
```

### GET /api/foods/stats
Get calorie statistics
```
Query params:
  - start_date: ISO8601 date
  - end_date: ISO8601 date

Response: 200 OK
{
  "total_calories": 5420.5,
  "average_per_day": 1806.83,
  "total_entries": 18,
  "date_range": {
    "start": "2026-01-01",
    "end": "2026-01-03"
  }
}

Note: average_per_day = total_calories / number_of_days_in_range
Days with no entries are included in the calculation (counted as 0 calories).
```

## MCP Integration Details

### MCP Server Configuration
```json
{
  "mcpServers": {
    "food-calorie-api": {
      "command": "python",
      "args": ["-m", "food_calorie_api.mcp_server"],
      "env": {
        "DATA_FILE": "data/food_entries.csv"
      }
    }
  }
}
```

### MCP Tools

1. **add_food_entry**
   - Input: food_name (string), calories (number), timestamp (optional string), notes (optional string)
   - Output: Created entry with ID
   - JSON Schema:
     ```json
     {
       "type": "object",
       "properties": {
         "food_name": {"type": "string", "minLength": 1, "maxLength": 200},
         "calories": {"type": "number", "minimum": 0, "maximum": 10000},
         "timestamp": {"type": "string", "format": "date-time", "description": "ISO8601 UTC format"},
         "notes": {"type": "string", "maxLength": 500}
       },
       "required": ["food_name", "calories"]
     }
     ```

2. **list_food_entries**
   - Input: start_date (optional), end_date (optional), limit (optional)
   - Output: Array of food entries
   - JSON Schema:
     ```json
     {
       "type": "object",
       "properties": {
         "start_date": {"type": "string", "format": "date"},
         "end_date": {"type": "string", "format": "date"},
         "limit": {"type": "integer", "minimum": 1, "maximum": 1000, "default": 100}
       }
     }
     ```

3. **get_calorie_stats**
   - Input: start_date (optional), end_date (optional)
   - Output: Statistics object
   - JSON Schema:
     ```json
     {
       "type": "object",
       "properties": {
         "start_date": {"type": "string", "format": "date"},
         "end_date": {"type": "string", "format": "date"}
       }
     }
     ```
   - Input: start_date (optional), end_date (optional)
   - Output: Statistics object

## Error Handling

### HTTP Status Codes
- 200 OK: Successful GET
- 201 Created: Successful POST
- 400 Bad Request: Invalid input data
- 404 Not Found: Resource not found
- 500 Internal Server Error: Server-side errors

### Error Response Format
All error responses follow this structure:
```json
{
  "error": "Human-readable error message",
  "code": "ERROR_CODE",
  "details": [
    {
      "field": "field_name",
      "message": "Specific field error"
    }
  ]
}
```

**Error Codes**:
- `INVALID_INPUT`: Validation failed
- `FUTURE_TIMESTAMP`: Timestamp cannot be in the future
- `STORAGE_ERROR`: CSV file access error
- `NOT_FOUND`: Resource not found
- `INTERNAL_ERROR`: Unexpected server error

### Validation Rules
- `food_name`: Required, non-empty string, 1-200 chars, allows any characters (CSV escaping handled automatically)
- `calories`: Required, number >= 0, <= 10000, rounded to 1 decimal place
- `timestamp`: Optional, ISO8601 UTC format, must not be in the future, defaults to server time if not provided
- `notes`: Optional, max 500 chars
- `start_date`, `end_date`: ISO8601 date format (YYYY-MM-DD)

## File Structure
```
food-calorie-api/
├── food_calorie_api/
│   ├── __init__.py
│   ├── app.py              # Flask application
│   ├── resources.py        # API resources
│   ├── storage.py          # CSV storage layer
│   ├── models.py           # Data models
│   ├── validators.py       # Input validation
│   └── mcp_server.py       # MCP integration
├── tests/
│   ├── test_api.py
│   ├── test_storage.py
│   └── test_mcp.py
├── data/
│   └── food_entries.csv    # Data file
├── requirements.txt
├── README.md
└── openapi.yaml           # Generated OpenAPI spec
```

## Risks / Trade-offs

### Risk: CSV Concurrent Access
**Mitigation**: 
- Implement file locking
- Document single-instance deployment requirement
- Consider write queue if needed

### Risk: Large File Performance
**Mitigation**:
- Implement pagination with limit/offset
- Document data archival recommendations
- CSV reading optimized with `csv.DictReader`

### Trade-off: No Authentication
**Impact**: API is open to anyone with network access
**Acceptance**: Per project requirements; deploy behind firewall or VPN

### Trade-off: In-Memory Filtering
**Impact**: Stats calculation loads all data into memory
**Acceptance**: Acceptable for target scale; optimize if needed later

## Migration Plan

This is initial implementation, no migration needed.

### Deployment Steps
1. Install Python dependencies: `pip install -r requirements.txt`
2. Create data directory: `mkdir -p data`
3. Start Flask app: `python -m food_calorie_api.app`
4. Start MCP server: `python -m food_calorie_api.mcp_server`
5. Verify API: `curl http://localhost:5000/api/foods`

### Rollback
- Stop services
- Remove application code
- Data persists in CSV for recovery

## Open Questions

None at this time. All requirements are clear from project context.
