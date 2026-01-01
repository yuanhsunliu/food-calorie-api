"""MCP server for Food Calorie API."""

import asyncio
import json
import os
from typing import Any, Optional

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, Resource, ResourceTemplate

from .storage import CSVStorage
from .validators import validate_food_entry


# Initialize storage
data_file = os.getenv('DATA_FILE', 'data/food_entries.csv')
storage = CSVStorage(data_file)

# Create MCP server
app = Server("food-calorie-api")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="add_food_entry",
            description="Add a new food calorie entry",
            inputSchema={
                "type": "object",
                "properties": {
                    "food_name": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 200,
                        "description": "Name of the food"
                    },
                    "calories": {
                        "type": "number",
                        "minimum": 0,
                        "maximum": 10000,
                        "description": "Calorie value"
                    },
                    "timestamp": {
                        "type": "string",
                        "format": "date-time",
                        "description": "ISO8601 UTC timestamp (optional)"
                    },
                    "notes": {
                        "type": "string",
                        "maxLength": 500,
                        "description": "Optional notes"
                    }
                },
                "required": ["food_name", "calories"]
            }
        ),
        Tool(
            name="list_food_entries",
            description="List food entries with optional date filtering",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Filter from this date"
                    },
                    "end_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Filter to this date"
                    },
                    "limit": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 1000,
                        "default": 100,
                        "description": "Maximum entries to return"
                    }
                }
            }
        ),
        Tool(
            name="get_calorie_stats",
            description="Get calorie statistics for a date range",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "format": "date",
                        "description": "Start of date range"
                    },
                    "end_date": {
                        "type": "string",
                        "format": "date",
                        "description": "End of date range"
                    }
                }
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "add_food_entry":
            # Validate input
            validated, errors = validate_food_entry(arguments)
            if errors:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "error": "Validation failed",
                        "code": "INVALID_INPUT",
                        "details": errors
                    }, indent=2)
                )]
            
            # Create entry
            entry = storage.create_entry(
                food_name=validated['food_name'],
                calories=validated['calories'],
                timestamp=validated['timestamp'],
                notes=validated.get('notes')
            )
            
            return [TextContent(
                type="text",
                text=json.dumps(entry.to_dict(), indent=2)
            )]
        
        elif name == "list_food_entries":
            entries = storage.list_entries(
                start_date=arguments.get('start_date'),
                end_date=arguments.get('end_date'),
                limit=arguments.get('limit', 100)
            )
            
            return [TextContent(
                type="text",
                text=json.dumps([e.to_dict() for e in entries], indent=2)
            )]
        
        elif name == "get_calorie_stats":
            stats = storage.calculate_stats(
                start_date=arguments.get('start_date'),
                end_date=arguments.get('end_date')
            )
            
            return [TextContent(
                type="text",
                text=json.dumps(stats, indent=2)
            )]
        
        else:
            return [TextContent(
                type="text",
                text=f"Unknown tool: {name}"
            )]
    
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({
                "error": str(e),
                "code": "INTERNAL_ERROR"
            }, indent=2)
        )]


@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available MCP resources."""
    return [
        Resource(
            uri="food://entries",
            name="Food Entries",
            description="List of all food calorie entries",
            mimeType="application/json"
        ),
        Resource(
            uri="food://stats",
            name="Calorie Statistics",
            description="Overall calorie statistics",
            mimeType="application/json"
        )
    ]


@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read resource content."""
    if uri == "food://entries":
        entries = storage.list_entries(limit=1000)
        return json.dumps([e.to_dict() for e in entries], indent=2)
    
    elif uri == "food://stats":
        stats = storage.calculate_stats()
        return json.dumps(stats, indent=2)
    
    else:
        raise ValueError(f"Unknown resource: {uri}")


async def main():
    """Run MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
