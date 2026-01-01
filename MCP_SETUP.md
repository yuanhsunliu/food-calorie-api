# MCP Server Configuration Examples

This document shows how to configure the Food Calorie API MCP server with different AI agents.

## Configuration for Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "food-calorie-api": {
      "command": "python3",
      "args": [
        "-m",
        "food_calorie_api.mcp_server"
      ],
      "cwd": "/Users/yuanhsun.liu/vscode-workspace/SDD-Class/food-calori-api",
      "env": {
        "DATA_FILE": "data/food_entries.csv"
      }
    }
  }
}
```

## Configuration for Cline (VS Code Extension)

Add to your Cline MCP settings:

```json
{
  "mcpServers": {
    "food-calorie-api": {
      "command": "python3",
      "args": ["-m", "food_calorie_api.mcp_server"],
      "cwd": "/Users/yuanhsun.liu/vscode-workspace/SDD-Class/food-calori-api",
      "env": {
        "DATA_FILE": "data/food_entries.csv"
      }
    }
  }
}
```

## Configuration for Other MCP Clients

Generic configuration format:

```json
{
  "servers": {
    "food-calorie-api": {
      "type": "stdio",
      "command": "python3",
      "args": ["-m", "food_calorie_api.mcp_server"],
      "workingDirectory": "/Users/yuanhsun.liu/vscode-workspace/SDD-Class/food-calori-api",
      "environment": {
        "DATA_FILE": "data/food_entries.csv"
      }
    }
  }
}
```

## Manual Testing

To manually test the MCP server:

```bash
# Start the server
python3 -m food_calorie_api.mcp_server

# The server listens on stdin/stdout for JSON-RPC messages
```

## Available Tools

Once configured, the AI agent can use these tools:

### 1. add_food_entry
```json
{
  "name": "add_food_entry",
  "arguments": {
    "food_name": "Apple",
    "calories": 95,
    "timestamp": "2026-01-01T10:00:00Z",
    "notes": "Morning snack"
  }
}
```

### 2. list_food_entries
```json
{
  "name": "list_food_entries",
  "arguments": {
    "start_date": "2026-01-01",
    "end_date": "2026-01-31",
    "limit": 50
  }
}
```

### 3. get_calorie_stats
```json
{
  "name": "get_calorie_stats",
  "arguments": {
    "start_date": "2026-01-01",
    "end_date": "2026-01-31"
  }
}
```

## Available Resources

The agent can also read these resources:

- `food://entries` - All food calorie entries
- `food://stats` - Overall statistics

## Example Agent Prompts

Once configured, you can ask the AI agent:

- "Add an apple (95 calories) to my food log"
- "Show me all the food I logged today"
- "What are my total calories for this week?"
- "Calculate my average daily calorie intake"

## Troubleshooting

If the MCP server doesn't work:

1. Check Python is in PATH: `which python3`
2. Verify dependencies: `pip3 list | grep mcp`
3. Test the module: `python3 -m food_calorie_api.mcp_server --version`
4. Check the data file path exists: `ls data/food_entries.csv`
5. Review agent logs for connection errors

## Notes

- The MCP server and REST API share the same CSV data file
- Changes made via MCP are immediately visible in the REST API
- The server uses stdio protocol, not HTTP
- Multiple agents can't connect simultaneously (stdio limitation)
