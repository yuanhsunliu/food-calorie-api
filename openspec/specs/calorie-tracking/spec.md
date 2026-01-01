# calorie-tracking Specification

## Purpose
TBD - created by archiving change add-food-calorie-api. Update Purpose after archive.
## Requirements
### Requirement: Food Entry Creation
The system SHALL provide an API endpoint to create food calorie entries with food name, calorie value, timestamp, and optional notes.

#### Scenario: Create valid food entry
- **WHEN** POST request to /api/foods with valid food_name, calories, and timestamp
- **THEN** system creates entry with auto-generated ID
- **AND** returns 201 Created with complete entry data

#### Scenario: Create entry with server timestamp
- **WHEN** POST request without timestamp
- **THEN** system uses current server time as timestamp
- **AND** creates entry successfully

#### Scenario: Reject invalid calorie value
- **WHEN** POST request with negative calories value
- **THEN** system returns 400 Bad Request with structured error response

#### Scenario: Reject missing required fields
- **WHEN** POST request without food_name or calories
- **THEN** system returns 400 Bad Request with field error details

#### Scenario: Reject future timestamp
- **WHEN** POST request with timestamp in the future
- **THEN** system returns 400 Bad Request with validation error

### Requirement: Food Entry Retrieval
The system SHALL provide an API endpoint to retrieve food entries with optional date range filtering and pagination.

#### Scenario: List all entries
- **WHEN** GET request to /api/foods without filters
- **THEN** system returns paginated list of all food entries
- **AND** includes total count in response

#### Scenario: Filter by date range
- **WHEN** GET request with start_date and end_date parameters
- **THEN** system returns only entries within specified date range

#### Scenario: Paginate results
- **WHEN** GET request with limit and offset parameters
- **THEN** system returns specified number of entries starting from offset

### Requirement: Calorie Statistics
The system SHALL provide an API endpoint to calculate calorie statistics including total calories, daily average, and entry count.

#### Scenario: Calculate statistics for date range
- **WHEN** GET request to /api/foods/stats with date range
- **THEN** system returns total_calories, average_per_day, and total_entries
- **AND** includes date_range in response

#### Scenario: Calculate all-time statistics
- **WHEN** GET request to /api/foods/stats without date filters
- **THEN** system calculates statistics across all stored entries

#### Scenario: Calculate average including empty days
- **WHEN** date range includes days with no entries
- **THEN** average_per_day equals total_calories divided by number of days in range
- **AND** days with zero entries are included in calculation

#### Scenario: Handle no data case
- **WHEN** GET request for date range with no entries
- **THEN** system returns total_calories as 0, average_per_day as 0, total_entries as 0

### Requirement: Data Persistence
The system SHALL store food entries in CSV format with proper file locking to prevent data corruption.

#### Scenario: Persist new entry
- **WHEN** food entry is created via API
- **THEN** system appends entry to CSV file with all fields
- **AND** assigns unique auto-incrementing ID

#### Scenario: Handle concurrent writes
- **WHEN** multiple requests attempt to write simultaneously
- **THEN** system uses file locking to serialize writes
- **AND** ensures data integrity

#### Scenario: Load existing entries
- **WHEN** system starts or reads entries
- **THEN** system parses CSV file into structured data
- **AND** handles malformed rows gracefully

### Requirement: Input Validation
The system SHALL validate all input data according to defined constraints before processing.

#### Scenario: Validate food_name constraints
- **WHEN** food_name is empty or exceeds 200 characters
- **THEN** system rejects request with 400 status and structured error

#### Scenario: Validate calories constraints
- **WHEN** calories is negative or exceeds 10000
- **THEN** system rejects request with 400 status and structured error

#### Scenario: Validate calories precision
- **WHEN** calories has more than 1 decimal place
- **THEN** system rounds to 1 decimal place and accepts request

#### Scenario: Validate timestamp format
- **WHEN** timestamp is not ISO8601 UTC format
- **THEN** system rejects request with 400 status and format error

#### Scenario: Validate date format
- **WHEN** start_date or end_date is not ISO8601 format
- **THEN** system rejects request with 400 status and format error

### Requirement: Error Response Format
The system SHALL return structured error responses in consistent JSON format for all validation and error cases.

#### Scenario: Validation error response
- **WHEN** request fails validation
- **THEN** response includes error message, error code, and field details
- **AND** returns appropriate HTTP status code

#### Scenario: Multiple validation errors
- **WHEN** request fails multiple validations
- **THEN** response includes array of error details for all failed fields

#### Scenario: Server error response
- **WHEN** internal server error occurs
- **THEN** response includes error message and code without exposing internal details

### Requirement: OpenAPI Documentation
The system SHALL provide OpenAPI v3 specification documenting all endpoints, request/response schemas, and validation rules.

#### Scenario: Generate OpenAPI spec
- **WHEN** system is deployed
- **THEN** OpenAPI v3 specification is available at /openapi.yaml
- **AND** includes all endpoints with complete schemas

#### Scenario: Document validation rules
- **WHEN** API consumer views OpenAPI spec
- **THEN** all field constraints are documented
- **AND** example requests and responses are provided

