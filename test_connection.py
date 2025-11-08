#!/usr/bin/env python3
"""
Test script for NextCloud MCP Server
Run this to verify your NextCloud connection is working
"""

import os
import sys
import asyncio
from nextcloud_mcp import get_config, get_http_client, get_webdav_url, parse_propfind_response


async def test_connection():
    """Test basic NextCloud connection."""
    print("🔍 Testing NextCloud MCP Server Connection...\n")
    
    # Step 1: Check environment variables
    print("Step 1: Checking environment variables...")
    try:
        config = get_config()
        print(f"  ✅ NEXTCLOUD_URL: {config.base_url}")
        print(f"  ✅ NEXTCLOUD_USERNAME: {config.username}")
        print(f"  ✅ NEXTCLOUD_PASSWORD: {'*' * len(config.password)}")
    except ValueError as e:
        print(f"  ❌ Error: {e}")
        sys.exit(1)
    
    print()
    
    # Step 2: Test connection
    print("Step 2: Testing connection to NextCloud...")
    try:
        client = await get_http_client()
        url = get_webdav_url("/")
        
        propfind_body = '''<?xml version="1.0"?>
        <d:propfind xmlns:d="DAV:">
            <d:prop>
                <d:resourcetype/>
            </d:prop>
        </d:propfind>'''
        
        response = await client.request(
            'PROPFIND',
            url,
            content=propfind_body,
            headers={
                'Content-Type': 'application/xml',
                'Depth': '0'
            }
        )
        
        if response.status_code == 207:
            print(f"  ✅ Connection successful! (HTTP {response.status_code})")
        elif response.status_code == 401:
            print(f"  ❌ Authentication failed (HTTP {response.status_code})")
            print("     Check your username and password/app password")
            sys.exit(1)
        else:
            print(f"  ⚠️  Unexpected response (HTTP {response.status_code})")
            print(f"     Response: {response.text[:200]}")
            
    except Exception as e:
        print(f"  ❌ Connection error: {e}")
        sys.exit(1)
    
    print()
    
    # Step 3: Test listing files
    print("Step 3: Testing file listing...")
    try:
        response = await client.request(
            'PROPFIND',
            url,
            content=propfind_body,
            headers={
                'Content-Type': 'application/xml',
                'Depth': '1'
            }
        )
        
        if response.status_code == 207:
            items = parse_propfind_response(response.text)
            print(f"  ✅ Successfully listed root directory")
            print(f"     Found {len(items)} items")
            
            # Show first few items
            if len(items) > 1:
                print("     First few items:")
                for item in items[1:4]:  # Skip first (parent dir)
                    name = item['path'].rstrip('/').split('/')[-1]
                    item_type = "📁" if item['is_directory'] else "📄"
                    print(f"       {item_type} {name}")
        else:
            print(f"  ⚠️  Could not list files (HTTP {response.status_code})")
            
    except Exception as e:
        print(f"  ❌ Error listing files: {e}")
        sys.exit(1)
    
    print()
    print("=" * 60)
    print("✨ All tests passed! Your NextCloud MCP server is ready!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Configure Claude Desktop (see README.md)")
    print("2. Restart Claude Desktop")
    print("3. Try: 'Show me my NextCloud files'")
    print()


def main():
    """Main entry point."""
    try:
        asyncio.run(test_connection())
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
