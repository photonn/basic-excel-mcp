#!/usr/bin/env python3
"""
Simple test script that manually tests the MCP server components
without using subprocess
"""

import json
import base64
import pandas as pd
import io
from server import MCPServer

def test_excel_conversion():
    """Test the Excel to Markdown conversion directly"""
    
    # Create test data
    sample_csv_content = """Name,Age,City,Salary
John Doe,30,New York,50000
Jane Smith,25,Los Angeles,55000
Bob Johnson,35,Chicago,60000"""
    
    # Encode as base64
    file_content_b64 = base64.b64encode(sample_csv_content.encode()).decode()
    
    # Create server instance
    server = MCPServer()
    
    print("Testing Excel to Markdown conversion...")
    print("=" * 50)
    
    try:
        # Test the conversion function directly
        arguments = {
            "file_content": file_content_b64,
            "file_name": "employees.csv",
            "include_index": False
        }
        
        # Use asyncio to run the async function
        import asyncio
        result = asyncio.run(server.excel_to_markdown(arguments))
        
        print("✓ Conversion successful!")
        print("\nGenerated Markdown:")
        print("-" * 50)
        print(result)
        print("-" * 50)
        
        # Test with index included
        print("\nTesting with index included...")
        arguments["include_index"] = True
        result_with_index = asyncio.run(server.excel_to_markdown(arguments))
        
        print("✓ Conversion with index successful!")
        print("\nGenerated Markdown (with index):")
        print("-" * 50)
        print(result_with_index)
        print("-" * 50)
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        import traceback
        traceback.print_exc()

def test_real_excel_file():
    """Test with a real Excel file created in memory"""
    
    print("\nTesting with real Excel file...")
    print("=" * 50)
    
    # Create sample Excel data
    data = {
        'Product': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Webcam'],
        'Price': [999.99, 25.50, 75.00, 299.99, 89.99],
        'Stock': [50, 100, 75, 30, 60],
        'Category': ['Electronics', 'Accessories', 'Accessories', 'Electronics', 'Electronics'],
        'Rating': [4.5, 4.2, 4.7, 4.3, 4.1]
    }
    
    df = pd.DataFrame(data)
    
    # Save to Excel in memory
    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Products', index=False)
        
        # Add another sheet
        df2 = pd.DataFrame({
            'Month': ['Jan', 'Feb', 'Mar', 'Apr'],
            'Sales': [1000, 1200, 950, 1100]
        })
        df2.to_excel(writer, sheet_name='Sales', index=False)
    
    excel_content = excel_buffer.getvalue()
    excel_content_b64 = base64.b64encode(excel_content).decode()
    
    # Test conversion
    server = MCPServer()
    
    try:
        # Test first sheet
        arguments = {
            "file_content": excel_content_b64,
            "file_name": "products.xlsx",
            "sheet_name": "Products"
        }
        
        import asyncio
        result = asyncio.run(server.excel_to_markdown(arguments))
        
        print("✓ Excel conversion successful!")
        print("\nProducts Sheet Markdown:")
        print("-" * 50)
        print(result)
        print("-" * 50)
        
        # Test second sheet
        arguments["sheet_name"] = "Sales"
        result_sales = asyncio.run(server.excel_to_markdown(arguments))
        
        print("\nSales Sheet Markdown:")
        print("-" * 50)
        print(result_sales)
        print("-" * 50)
        
    except Exception as e:
        print(f"✗ Excel test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Running Simple MCP Server Tests")
    print("================================")
    
    # Test basic CSV conversion
    test_excel_conversion()
    
    # Test real Excel file
    test_real_excel_file()
    
    print("\n✓ All tests completed!")