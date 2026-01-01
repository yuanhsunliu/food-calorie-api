# mcp-integration Specification

## Purpose
TBD - created by archiving change add-food-calorie-api. Update Purpose after archive.
## Requirements
### Requirement: MCP Server Configuration
The system SHALL provide an MCP server that exposes food calorie tracking capabilities to AI agents through the Model Context Protocol.

#### Scenario: Start MCP server
- **WHEN** MCP server is started with valid configuration
- **THEN** server listens for MCP protocol messages
- **AND** registers all available tools and resources

#### Scenario: Configure data file path
- **WHEN** DATA_FILE environment variable is set
- **THEN** MCP server uses specified path for CSV storage
- **AND** creates file if it does not exist

### Requirement: Add Food Entry Tool
The system SHALL provide an MCP tool named "add_food_entry" that allows agents to create food calorie entries.

#### Scenario: Agent adds food entry
- **WHEN** agent invokes add_food_entry with food_name and calories
- **THEN** system creates entry in CSV storage
- **AND** returns entry with generated ID and timestamp to agent

#### Scenario: Agent includes optional notes
- **WHEN** agent invokes add_food_entry with notes parameter
- **THEN** system stores notes with entry
- **AND** returns complete entry including notes

#### Scenario: Handle invalid tool parameters
- **WHEN** agent invokes add_food_entry with invalid data
- **THEN** system returns error with validation details
- **AND** does not create entry

### Requirement: List Food Entries Tool
The system SHALL provide an MCP tool named "list_food_entries" that allows agents to query food history with filters.

#### Scenario: Agent lists recent entries
- **WHEN** agent invokes list_food_entries without filters
- **THEN** system returns array of food entries
- **AND** applies default limit of 100 entries

#### Scenario: Agent filters by date range
- **WHEN** agent invokes list_food_entries with start_date and end_date
- **THEN** system returns only entries within specified range
- **AND** includes metadata about total count

#### Scenario: Agent paginates results
- **WHEN** agent invokes list_food_entries with limit parameter
- **THEN** system returns specified number of entries
- **AND** supports offset for pagination

### Requirement: Get Calorie Statistics Tool
The system SHALL provide an MCP tool named "get_calorie_stats" that allows agents to retrieve calorie analytics.

#### Scenario: Agent requests daily statistics
- **WHEN** agent invokes get_calorie_stats for date range
- **THEN** system calculates total_calories, average_per_day, total_entries
- **AND** returns statistics object with date_range

#### Scenario: Agent requests all-time statistics
- **WHEN** agent invokes get_calorie_stats without date filters
- **THEN** system calculates statistics across entire history

### Requirement: MCP Resource Access
The system SHALL expose food entry data as MCP resources that agents can read directly.

#### Scenario: Agent reads food entries resource
- **WHEN** agent requests food_entries resource
- **THEN** system returns structured list of entries
- **AND** supports URI-based filtering

#### Scenario: Agent reads statistics resource
- **WHEN** agent requests statistics resource
- **THEN** system returns current calorie statistics
- **AND** includes calculation timestamp

### Requirement: Error Handling for MCP
The system SHALL provide clear error messages through MCP protocol when operations fail.

#### Scenario: Handle storage errors
- **WHEN** CSV file is locked or inaccessible
- **THEN** MCP server returns error with retry guidance
- **AND** maintains connection to agent

#### Scenario: Handle validation errors
- **WHEN** agent provides invalid input to tool
- **THEN** MCP server returns structured error with field details
- **AND** agent can retry with corrected input

### Requirement: MCP Tool Documentation
The system SHALL provide tool schemas through MCP discovery that document parameters, return types, and examples.

#### Scenario: Agent discovers available tools
- **WHEN** agent connects to MCP server
- **THEN** server provides list of available tools
- **AND** includes JSON schema for each tool's parameters

#### Scenario: Agent views tool description
- **WHEN** agent requests tool metadata
- **THEN** server provides human-readable description
- **AND** includes usage examples

### Requirement: Business Logic Reuse
The system SHALL reuse core business logic between REST API and MCP interfaces to ensure consistency.

#### Scenario: Same validation rules
- **WHEN** entry is created via MCP tool
- **THEN** same validation rules apply as REST API
- **AND** error messages are equivalent

#### Scenario: Same data access
- **WHEN** agent queries entries via MCP
- **THEN** results match what REST API would return
- **AND** CSV storage layer is shared

