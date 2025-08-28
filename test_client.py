import asyncio
import json
import base64
import subprocess
import sys
from pathlib import Path

async def test_mcp_server():
    """Test client for the MCP server"""
    
    # Sample Excel file content (you would replace this with actual file content)
    sample_csv_content = """Name,Age,City
John Doe,30,New York
Jane Smith,25,Los Angeles
Bob Johnson,35,Chicago"""
    
    # Encode as base64
    file_content_b64 = base64.b64encode(sample_csv_content.encode()).decode()
    
    # Use the same Python executable that's running this script
    python_executable = sys.executable
    
    # Start the MCP server process
    server_process = subprocess.Popen(
        [python_executable, "server.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    try:
        # Initialize request
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {}
        }
        
        server_process.stdin.write(json.dumps(init_request) + "\n")
        server_process.stdin.flush()
        
        response = server_process.stdout.readline()
        print("Initialize response:", response.strip())
        
        # List tools request
        list_tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }
        
        server_process.stdin.write(json.dumps(list_tools_request) + "\n")
        server_process.stdin.flush()
        
        response = server_process.stdout.readline()
        print("List tools response:", response.strip())
        
        # Convert Excel to Markdown request
        convert_request = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "excel_to_markdown",
                "arguments": {
                    "file_content": file_content_b64,
                    "file_name": "sample.csv",
                    "include_index": False
                }
            }
        }
        
        server_process.stdin.write(json.dumps(convert_request) + "\n")
        server_process.stdin.flush()
        
        response = server_process.stdout.readline()
        print("Convert response:", response.strip())
        
        # Try to parse and display the markdown content
        try:
            response_data = json.loads(response.strip())
            if "result" in response_data and "content" in response_data["result"]:
                markdown_content = response_data["result"]["content"][0]["text"]
                print("\n" + "="*50)
                print("GENERATED MARKDOWN:")
                print("="*50)
                print(markdown_content)
                print("="*50)
            else:
                print("Unexpected response format")
        except json.JSONDecodeError as e:
            print(f"Failed to parse response: {e}")
        
    except Exception as e:
        print(f"Test failed: {e}")
        # Check if there are any error messages from the server
        try:
            stderr_output = server_process.stderr.read()
            if stderr_output:
                print(f"Server stderr: {stderr_output}")
        except:
            pass
    finally:
        server_process.terminate()
        server_process.wait()

if __name__ == "__main__":
    asyncio.run(test_mcp_server())