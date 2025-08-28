import asyncio
import json
import sys
from typing import Any, Dict, List, Optional
import pandas as pd
import io
import base64
from pathlib import Path

class MCPServer:
    def __init__(self):
        self.tools = {
            "excel_to_markdown": {
                "name": "excel_to_markdown",
                "description": "Convert Excel file (.xlsx, .xls, .csv) to Markdown format",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "file_content": {
                            "type": "string",
                            "description": "Base64 encoded Excel file content"
                        },
                        "file_name": {
                            "type": "string", 
                            "description": "Original filename with extension"
                        },
                        "sheet_name": {
                            "type": "string",
                            "description": "Specific sheet name to convert (optional, defaults to first sheet)"
                        },
                        "include_index": {
                            "type": "boolean",
                            "description": "Whether to include row index in markdown table (default: false)"
                        }
                    },
                    "required": ["file_content", "file_name"]
                }
            }
        }

    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP requests"""
        try:
            method = request.get("method")
            params = request.get("params", {})
            
            if method == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {"listChanged": True}
                        },
                        "serverInfo": {
                            "name": "basic-excel-mcp",
                            "version": "1.0.0"
                        }
                    }
                }
            
            elif method == "tools/list":
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "tools": list(self.tools.values())
                    }
                }
            
            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                
                if tool_name == "excel_to_markdown":
                    result = await self.excel_to_markdown(arguments)
                    return {
                        "jsonrpc": "2.0",
                        "id": request.get("id"),
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": result
                                }
                            ]
                        }
                    }
                else:
                    raise ValueError(f"Unknown tool: {tool_name}")
            
            else:
                raise ValueError(f"Unknown method: {method}")
                
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }

    async def excel_to_markdown(self, arguments: Dict[str, Any]) -> str:
        """Convert Excel file to Markdown format"""
        try:
            file_content = arguments["file_content"]
            file_name = arguments["file_name"]
            sheet_name = arguments.get("sheet_name")
            include_index = arguments.get("include_index", False)
            
            # Decode base64 content
            file_bytes = base64.b64decode(file_content)
            file_buffer = io.BytesIO(file_bytes)
            
            # Determine file type and read accordingly
            file_extension = Path(file_name).suffix.lower()
            
            if file_extension in ['.xlsx', '.xls']:
                if sheet_name:
                    df = pd.read_excel(file_buffer, sheet_name=sheet_name)
                else:
                    df = pd.read_excel(file_buffer)
            elif file_extension == '.csv':
                df = pd.read_csv(file_buffer)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            # Convert to markdown
            markdown_content = f"# Excel File: {file_name}\n\n"
            
            if sheet_name:
                markdown_content += f"## Sheet: {sheet_name}\n\n"
            
            # Add basic statistics
            markdown_content += f"**Rows:** {len(df)}\n"
            markdown_content += f"**Columns:** {len(df.columns)}\n\n"
            
            # Convert DataFrame to markdown table
            markdown_table = df.to_markdown(index=include_index)
            markdown_content += markdown_table
            
            # Add column information
            markdown_content += "\n\n## Column Information\n\n"
            for col in df.columns:
                dtype = str(df[col].dtype)
                non_null_count = df[col].count()
                markdown_content += f"- **{col}**: {dtype} ({non_null_count} non-null values)\n"
            
            return markdown_content
            
        except Exception as e:
            raise Exception(f"Failed to convert Excel to Markdown: {str(e)}")

    async def run(self):
        """Main server loop"""
        try:
            while True:
                line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
                if not line:
                    break
                
                try:
                    request = json.loads(line.strip())
                    response = await self.handle_request(request)
                    print(json.dumps(response), flush=True)
                except json.JSONDecodeError:
                    continue
                except Exception as e:
                    error_response = {
                        "jsonrpc": "2.0",
                        "id": None,
                        "error": {
                            "code": -32700,
                            "message": f"Parse error: {str(e)}"
                        }
                    }
                    print(json.dumps(error_response), flush=True)
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    server = MCPServer()
    asyncio.run(server.run())