# Change: Add Food Calorie Tracking API with MCP Integration

## Why
The system currently lacks the core functionality to record and track food calorie intake. This change provides a REST API for logging food entries with their calorie values, and exposes MCP (Model Context Protocol) capabilities to enable AI agents to integrate seamlessly with the calorie tracking system.

## What Changes
- Add REST API endpoint for creating food calorie entries (POST /api/foods)
- Add REST API endpoint for retrieving food calorie history (GET /api/foods)
- Add REST API endpoint for getting calorie statistics (GET /api/foods/stats)
- Implement CSV-based persistence for food entries
- Provide MCP server integration for agent access
- Generate OpenAPI v3 documentation for all endpoints

## Impact
- Affected specs: calorie-tracking (NEW), mcp-integration (NEW)
- Affected code: 
  - New Flask application structure
  - New CSV data storage module
  - New MCP server implementation
  - New API route handlers
  - New OpenAPI spec generation
