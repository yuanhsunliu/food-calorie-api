"""Test MCP server functionality."""

import json
import subprocess
import sys

def test_mcp_server():
    """Test MCP server by sending JSON-RPC requests."""
    
    print("╔══════════════════════════════════════════════════════════╗")
    print("║           Testing MCP Server                             ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()
    
    # Start MCP server process
    process = subprocess.Popen(
        [sys.executable, '-m', 'food_calorie_api.mcp_server'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )
    
    print("✓ MCP Server started")
    print()
    
    # Test 1: Initialize
    print("Test 1: Initialize MCP connection")
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }
    
    process.stdin.write(json.dumps(init_request) + '\n')
    process.stdin.flush()
    
    response = process.stdout.readline()
    if response:
        result = json.loads(response)
        print(f"✓ Initialized: {result.get('result', {}).get('serverInfo', {}).get('name', 'Unknown')}")
    print()
    
    # Test 2: List tools
    print("Test 2: List available tools")
    list_tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }
    
    process.stdin.write(json.dumps(list_tools_request) + '\n')
    process.stdin.flush()
    
    response = process.stdout.readline()
    if response:
        result = json.loads(response)
        tools = result.get('result', {}).get('tools', [])
        print(f"✓ Found {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool['name']}: {tool['description']}")
    print()
    
    # Test 3: Call add_food_entry tool
    print("Test 3: Add food entry via MCP")
    add_food_request = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "add_food_entry",
            "arguments": {
                "food_name": "MCP Test Apple",
                "calories": 95,
                "notes": "Added via MCP"
            }
        }
    }
    
    process.stdin.write(json.dumps(add_food_request) + '\n')
    process.stdin.flush()
    
    response = process.stdout.readline()
    if response:
        result = json.loads(response)
        content = result.get('result', {}).get('content', [])
        if content:
            entry_data = json.loads(content[0]['text'])
            print(f"✓ Entry created:")
            print(f"  ID: {entry_data['id']}")
            print(f"  Food: {entry_data['food_name']}")
            print(f"  Calories: {entry_data['calories']}")
    print()
    
    # Test 4: List resources
    print("Test 4: List available resources")
    list_resources_request = {
        "jsonrpc": "2.0",
        "id": 4,
        "method": "resources/list"
    }
    
    process.stdin.write(json.dumps(list_resources_request) + '\n')
    process.stdin.flush()
    
    response = process.stdout.readline()
    if response:
        result = json.loads(response)
        resources = result.get('result', {}).get('resources', [])
        print(f"✓ Found {len(resources)} resources:")
        for resource in resources:
            print(f"  - {resource['uri']}: {resource['name']}")
    print()
    
    # Test 5: Read resource
    print("Test 5: Read food://stats resource")
    read_resource_request = {
        "jsonrpc": "2.0",
        "id": 5,
        "method": "resources/read",
        "params": {
            "uri": "food://stats"
        }
    }
    
    process.stdin.write(json.dumps(read_resource_request) + '\n')
    process.stdin.flush()
    
    response = process.stdout.readline()
    if response:
        result = json.loads(response)
        contents = result.get('result', {}).get('contents', [])
        if contents:
            stats = json.loads(contents[0]['text'])
            print(f"✓ Statistics:")
            print(f"  Total calories: {stats['total_calories']}")
            print(f"  Total entries: {stats['total_entries']}")
            print(f"  Average per day: {stats['average_per_day']}")
    print()
    
    # Cleanup
    process.terminate()
    process.wait()
    
    print("╔══════════════════════════════════════════════════════════╗")
    print("║           ✅ All MCP tests completed!                    ║")
    print("╚══════════════════════════════════════════════════════════╝")

if __name__ == '__main__':
    try:
        test_mcp_server()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
