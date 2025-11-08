#!/usr/bin/env python3
"""
NextCloud MCP Server

Provides tools to interact with NextCloud via WebDAV API.
Enables file browsing, searching, reading, uploading, and management.
"""

import os
import json
import base64
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime
from urllib.parse import urljoin, quote
import xml.etree.ElementTree as ET

import httpx
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, field_validator, ConfigDict

# Constants
CHARACTER_LIMIT = 25000
DEFAULT_PAGE_SIZE = 100

# Initialize MCP server
mcp = FastMCP("nextcloud_mcp")

# Global client for connection pooling
http_client: Optional[httpx.AsyncClient] = None


# ============================================================================
# Configuration and Initialization
# ============================================================================

class NextCloudConfig(BaseModel):
    """NextCloud server configuration."""
    base_url: str
    username: str
    password: str  # App password recommended
    
    @field_validator('base_url')
    @classmethod
    def validate_base_url(cls, v: str) -> str:
        """Ensure base URL doesn't have trailing slash."""
        return v.rstrip('/')


def get_config() -> NextCloudConfig:
    """Load NextCloud configuration from environment variables."""
    base_url = os.getenv('NEXTCLOUD_URL')
    username = os.getenv('NEXTCLOUD_USERNAME')
    password = os.getenv('NEXTCLOUD_PASSWORD')
    
    if not all([base_url, username, password]):
        raise ValueError(
            "Missing required environment variables. Please set:\n"
            "  NEXTCLOUD_URL (e.g., 'https://cloud.example.com')\n"
            "  NEXTCLOUD_USERNAME\n"
            "  NEXTCLOUD_PASSWORD (app password recommended)"
        )
    
    return NextCloudConfig(
        base_url=base_url,
        username=username,
        password=password
    )


def get_webdav_url(path: str = "") -> str:
    """Construct WebDAV URL for a given path."""
    config = get_config()
    base = f"{config.base_url}/remote.php/dav/files/{config.username}"
    if path:
        # Ensure path starts with /
        if not path.startswith('/'):
            path = '/' + path
        # URL encode the path
        path = quote(path)
    return f"{base}{path}"


async def get_http_client() -> httpx.AsyncClient:
    """Get or create HTTP client with authentication."""
    global http_client
    if http_client is None:
        config = get_config()
        http_client = httpx.AsyncClient(
            auth=(config.username, config.password),
            timeout=30.0,
            follow_redirects=True
        )
    return http_client


# ============================================================================
# Helper Functions
# ============================================================================

def parse_propfind_response(xml_content: str) -> List[Dict[str, Any]]:
    """Parse PROPFIND XML response into structured data."""
    try:
        root = ET.fromstring(xml_content)
        
        # Define namespaces
        ns = {
            'd': 'DAV:',
            'oc': 'http://owncloud.org/ns',
            'nc': 'http://nextcloud.org/ns'
        }
        
        items = []
        for response in root.findall('.//d:response', ns):
            href = response.find('d:href', ns)
            if href is None:
                continue
            
            propstat = response.find('.//d:propstat', ns)
            if propstat is None:
                continue
            
            props = propstat.find('d:prop', ns)
            if props is None:
                continue
            
            # Extract properties
            item = {
                'path': href.text,
                'is_directory': False,
                'size': 0,
                'last_modified': None,
                'content_type': None,
                'etag': None,
                'file_id': None
            }
            
            # Resource type (file or directory)
            resourcetype = props.find('d:resourcetype', ns)
            if resourcetype is not None:
                collection = resourcetype.find('d:collection', ns)
                item['is_directory'] = collection is not None
            
            # File size
            size = props.find('d:getcontentlength', ns)
            if size is not None and size.text:
                item['size'] = int(size.text)
            
            # Last modified
            lastmod = props.find('d:getlastmodified', ns)
            if lastmod is not None and lastmod.text:
                item['last_modified'] = lastmod.text
            
            # Content type
            content_type = props.find('d:getcontenttype', ns)
            if content_type is not None and content_type.text:
                item['content_type'] = content_type.text
            
            # ETag
            etag = props.find('d:getetag', ns)
            if etag is not None and etag.text:
                item['etag'] = etag.text.strip('"')
            
            # File ID (NextCloud specific)
            file_id = props.find('oc:fileid', ns)
            if file_id is not None and file_id.text:
                item['file_id'] = file_id.text
            
            items.append(item)
        
        return items
    except Exception as e:
        raise ValueError(f"Failed to parse WebDAV response: {str(e)}")


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def format_items_as_markdown(items: List[Dict[str, Any]], path: str) -> str:
    """Format file listing as markdown."""
    if not items:
        return f"No items found in `{path}`"
    
    lines = [f"# Contents of `{path}`\n"]
    
    # Separate directories and files
    dirs = [item for item in items if item['is_directory']]
    files = [item for item in items if not item['is_directory']]
    
    if dirs:
        lines.append("## 📁 Directories\n")
        for item in dirs:
            name = item['path'].rstrip('/').split('/')[-1]
            lines.append(f"- **{name}/**")
        lines.append("")
    
    if files:
        lines.append("## 📄 Files\n")
        for item in files:
            name = item['path'].split('/')[-1]
            size = format_file_size(item['size'])
            content_type = item.get('content_type', 'unknown')
            lines.append(f"- **{name}** ({size}, {content_type})")
        lines.append("")
    
    return '\n'.join(lines)


def truncate_content(content: str, max_chars: int = CHARACTER_LIMIT) -> str:
    """Truncate content if it exceeds the character limit."""
    if len(content) <= max_chars:
        return content
    
    truncated = content[:max_chars]
    return truncated + f"\n\n[Content truncated. Showing first {max_chars:,} characters]"


# ============================================================================
# Tool Input Models
# ============================================================================

class ListFilesInput(BaseModel):
    """Input for listing files in a directory."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    path: str = Field(
        default="/",
        description="Path to list files from (e.g., '/', '/Documents', '/Photos/2024'). Use '/' for root.",
        max_length=1000
    )
    format: Literal["json", "markdown"] = Field(
        default="markdown",
        description="Response format: 'json' for structured data, 'markdown' for human-readable"
    )


class ReadFileInput(BaseModel):
    """Input for reading a file."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    path: str = Field(
        ...,
        description="Full path to the file (e.g., '/Documents/report.txt', '/notes.md')",
        min_length=1,
        max_length=1000
    )
    encoding: str = Field(
        default="utf-8",
        description="Text encoding for the file (default: 'utf-8')"
    )


class SearchFilesInput(BaseModel):
    """Input for searching files."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    query: str = Field(
        ...,
        description="Search query (filename or pattern, e.g., 'report', '*.pdf', 'meeting')",
        min_length=1,
        max_length=200
    )
    path: str = Field(
        default="/",
        description="Base path to search from (e.g., '/', '/Documents')",
        max_length=1000
    )
    content_type: Optional[str] = Field(
        default=None,
        description="Filter by content type (e.g., 'image/', 'text/', 'application/pdf')"
    )
    format: Literal["json", "markdown"] = Field(
        default="markdown",
        description="Response format"
    )


class FileInfoInput(BaseModel):
    """Input for getting file information."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    path: str = Field(
        ...,
        description="Path to the file or folder",
        min_length=1,
        max_length=1000
    )


class UploadFileInput(BaseModel):
    """Input for uploading a file."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    path: str = Field(
        ...,
        description="Destination path (e.g., '/Documents/report.pdf')",
        min_length=1,
        max_length=1000
    )
    content: str = Field(
        ...,
        description="File content (text or base64-encoded binary data)",
        min_length=1
    )
    is_base64: bool = Field(
        default=False,
        description="Whether content is base64-encoded binary data"
    )


class CreateFolderInput(BaseModel):
    """Input for creating a folder."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    path: str = Field(
        ...,
        description="Path of the new folder (e.g., '/Projects/NewProject')",
        min_length=1,
        max_length=1000
    )


class MoveItemInput(BaseModel):
    """Input for moving a file or folder."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    source: str = Field(
        ...,
        description="Source path (e.g., '/old/file.txt')",
        min_length=1,
        max_length=1000
    )
    destination: str = Field(
        ...,
        description="Destination path (e.g., '/new/file.txt')",
        min_length=1,
        max_length=1000
    )


class CopyItemInput(BaseModel):
    """Input for copying a file or folder."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    source: str = Field(
        ...,
        description="Source path (e.g., '/original/file.txt')",
        min_length=1,
        max_length=1000
    )
    destination: str = Field(
        ...,
        description="Destination path (e.g., '/copy/file.txt')",
        min_length=1,
        max_length=1000
    )


class DeleteItemInput(BaseModel):
    """Input for deleting a file or folder."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )
    
    path: str = Field(
        ...,
        description="Path to delete (e.g., '/old/file.txt'). WARNING: This will permanently delete the item!",
        min_length=1,
        max_length=1000
    )


# ============================================================================
# Tool Implementations
# ============================================================================

@mcp.tool(
    name="nextcloud_list_files",
    annotations={
        "title": "List NextCloud Files",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def list_files(params: ListFilesInput) -> str:
    """
    List files and folders in a NextCloud directory.
    
    This tool retrieves the contents of a directory including files and subdirectories,
    along with metadata like file size, content type, and modification dates.
    
    Args:
        params: ListFilesInput with path and format options
    
    Returns:
        File listing in the requested format (JSON or Markdown)
    
    Example usage:
        - List root directory: path="/"
        - List Documents folder: path="/Documents"
        - Get structured data: format="json"
    """
    try:
        client = await get_http_client()
        url = get_webdav_url(params.path)
        
        # PROPFIND request to list directory contents
        propfind_body = '''<?xml version="1.0"?>
        <d:propfind xmlns:d="DAV:" xmlns:oc="http://owncloud.org/ns" xmlns:nc="http://nextcloud.org/ns">
            <d:prop>
                <d:resourcetype/>
                <d:getcontentlength/>
                <d:getlastmodified/>
                <d:getcontenttype/>
                <d:getetag/>
                <oc:fileid/>
            </d:prop>
        </d:propfind>'''
        
        response = await client.request(
            'PROPFIND',
            url,
            content=propfind_body,
            headers={
                'Content-Type': 'application/xml',
                'Depth': '1'
            }
        )
        
        if response.status_code == 207:  # Multi-Status
            items = parse_propfind_response(response.text)
            
            # Remove the parent directory from results
            items = [item for item in items if not item['path'].rstrip('/').endswith(params.path.rstrip('/'))]
            
            if params.format == "json":
                return json.dumps({
                    'path': params.path,
                    'items': items,
                    'count': len(items)
                }, indent=2)
            else:
                return format_items_as_markdown(items, params.path)
        
        elif response.status_code == 404:
            return f"Error: Path '{params.path}' not found. Please check the path and try again."
        
        elif response.status_code == 401:
            return "Error: Authentication failed. Please check your NextCloud credentials (NEXTCLOUD_USERNAME and NEXTCLOUD_PASSWORD environment variables)."
        
        else:
            return f"Error: Failed to list files (HTTP {response.status_code}). Response: {response.text}"
    
    except Exception as e:
        return f"Error listing files: {str(e)}"


@mcp.tool(
    name="nextcloud_read_file",
    annotations={
        "title": "Read NextCloud File",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def read_file(params: ReadFileInput) -> str:
    """
    Read and download a file from NextCloud.
    
    Downloads the content of a text file from NextCloud. For large files,
    content will be truncated to respect token limits.
    
    Args:
        params: ReadFileInput with file path and encoding
    
    Returns:
        File content as text
    
    Example usage:
        - Read a text file: path="/Documents/notes.txt"
        - Read markdown: path="/README.md"
    
    Note: This tool is designed for text files. Binary files may not display correctly.
    """
    try:
        client = await get_http_client()
        url = get_webdav_url(params.path)
        
        response = await client.get(url)
        
        if response.status_code == 200:
            try:
                content = response.content.decode(params.encoding)
                return truncate_content(content)
            except UnicodeDecodeError:
                return f"Error: Unable to decode file with encoding '{params.encoding}'. The file may be binary or use a different encoding."
        
        elif response.status_code == 404:
            return f"Error: File '{params.path}' not found."
        
        elif response.status_code == 401:
            return "Error: Authentication failed. Please check your credentials."
        
        else:
            return f"Error: Failed to read file (HTTP {response.status_code})"
    
    except Exception as e:
        return f"Error reading file: {str(e)}"


@mcp.tool(
    name="nextcloud_search_files",
    annotations={
        "title": "Search NextCloud Files",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def search_files(params: SearchFilesInput) -> str:
    """
    Search for files in NextCloud by name or content type.
    
    Searches recursively through NextCloud directories to find matching files.
    Supports pattern matching and content type filtering.
    
    Args:
        params: SearchFilesInput with query, base path, and filters
    
    Returns:
        List of matching files in the requested format
    
    Example usage:
        - Search by name: query="report", path="/Documents"
        - Search PDFs: query="*", content_type="application/pdf"
        - Find images: query="photo", content_type="image/"
    """
    try:
        client = await get_http_client()
        base_url = get_webdav_url()
        
        # Build WebDAV SEARCH request
        search_body = f'''<?xml version="1.0" encoding="UTF-8"?>
        <d:searchrequest xmlns:d="DAV:" xmlns:oc="http://owncloud.org/ns">
            <d:basicsearch>
                <d:select>
                    <d:prop>
                        <d:displayname/>
                        <d:getcontentlength/>
                        <d:getcontenttype/>
                        <d:getlastmodified/>
                        <oc:fileid/>
                        <d:resourcetype/>
                    </d:prop>
                </d:select>
                <d:from>
                    <d:scope>
                        <d:href>/files/{get_config().username}{params.path}</d:href>
                        <d:depth>infinity</d:depth>
                    </d:scope>
                </d:from>
                <d:where>
                    <d:like>
                        <d:prop>
                            <d:displayname/>
                        </d:prop>
                        <d:literal>%{params.query}%</d:literal>
                    </d:like>
                </d:where>
            </d:basicsearch>
        </d:searchrequest>'''
        
        response = await client.request(
            'SEARCH',
            base_url,
            content=search_body,
            headers={
                'Content-Type': 'text/xml'
            }
        )
        
        if response.status_code == 207:  # Multi-Status
            items = parse_propfind_response(response.text)
            
            # Filter by content type if specified
            if params.content_type:
                items = [
                    item for item in items
                    if item.get('content_type', '').startswith(params.content_type)
                ]
            
            if params.format == "json":
                return json.dumps({
                    'query': params.query,
                    'path': params.path,
                    'results': items,
                    'count': len(items)
                }, indent=2)
            else:
                if not items:
                    return f"No files found matching '{params.query}' in '{params.path}'"
                
                lines = [f"# Search Results for '{params.query}'\n"]
                lines.append(f"**Base path:** `{params.path}`")
                lines.append(f"**Found:** {len(items)} item(s)\n")
                
                for item in items[:50]:  # Limit to first 50 results
                    name = item['path'].split('/')[-1]
                    size = format_file_size(item['size']) if not item['is_directory'] else "Directory"
                    lines.append(f"- **{name}** ({size}) - `{item['path']}`")
                
                if len(items) > 50:
                    lines.append(f"\n*Showing first 50 of {len(items)} results*")
                
                return '\n'.join(lines)
        
        elif response.status_code == 404:
            return f"Error: Base path '{params.path}' not found."
        
        else:
            return f"Error: Search failed (HTTP {response.status_code})"
    
    except Exception as e:
        return f"Error searching files: {str(e)}"


@mcp.tool(
    name="nextcloud_get_file_info",
    annotations={
        "title": "Get NextCloud File Info",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def get_file_info(params: FileInfoInput) -> str:
    """
    Get detailed information about a file or folder.
    
    Retrieves metadata including size, content type, modification date,
    and NextCloud-specific properties like file ID and ETag.
    
    Args:
        params: FileInfoInput with file/folder path
    
    Returns:
        Detailed file/folder information in JSON format
    """
    try:
        client = await get_http_client()
        url = get_webdav_url(params.path)
        
        propfind_body = '''<?xml version="1.0"?>
        <d:propfind xmlns:d="DAV:" xmlns:oc="http://owncloud.org/ns">
            <d:prop>
                <d:resourcetype/>
                <d:getcontentlength/>
                <d:getlastmodified/>
                <d:getcontenttype/>
                <d:getetag/>
                <oc:fileid/>
                <d:creationdate/>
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
            items = parse_propfind_response(response.text)
            if items:
                item = items[0]
                item['path'] = params.path
                item['type'] = 'directory' if item['is_directory'] else 'file'
                item['size_formatted'] = format_file_size(item['size'])
                
                return json.dumps(item, indent=2)
            else:
                return f"Error: Unable to retrieve information for '{params.path}'"
        
        elif response.status_code == 404:
            return f"Error: Path '{params.path}' not found."
        
        else:
            return f"Error: Failed to get file info (HTTP {response.status_code})"
    
    except Exception as e:
        return f"Error getting file info: {str(e)}"


@mcp.tool(
    name="nextcloud_upload_file",
    annotations={
        "title": "Upload File to NextCloud",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def upload_file(params: UploadFileInput) -> str:
    """
    Upload a file to NextCloud.
    
    Creates or overwrites a file at the specified path. Supports both text
    and binary content (base64-encoded).
    
    Args:
        params: UploadFileInput with destination path and content
    
    Returns:
        Success message with file path
    
    Example usage:
        - Upload text: path="/notes.txt", content="Hello World", is_base64=False
        - Upload binary: path="/image.png", content="<base64 data>", is_base64=True
    
    Warning: This will overwrite existing files at the same path.
    """
    try:
        client = await get_http_client()
        url = get_webdav_url(params.path)
        
        # Prepare content
        if params.is_base64:
            content = base64.b64decode(params.content)
        else:
            content = params.content.encode('utf-8')
        
        response = await client.put(url, content=content)
        
        if response.status_code in [201, 204]:  # 201 Created, 204 No Content
            status = "created" if response.status_code == 201 else "updated"
            return f"✅ File successfully {status} at: {params.path}"
        
        elif response.status_code == 401:
            return "Error: Authentication failed. Check your credentials."
        
        elif response.status_code == 403:
            return f"Error: Permission denied. You don't have write access to '{params.path}'"
        
        else:
            return f"Error: Upload failed (HTTP {response.status_code})"
    
    except Exception as e:
        return f"Error uploading file: {str(e)}"


@mcp.tool(
    name="nextcloud_create_folder",
    annotations={
        "title": "Create NextCloud Folder",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def create_folder(params: CreateFolderInput) -> str:
    """
    Create a new folder in NextCloud.
    
    Creates a folder at the specified path. If parent folders don't exist,
    you'll need to create them first.
    
    Args:
        params: CreateFolderInput with folder path
    
    Returns:
        Success message with folder path
    """
    try:
        client = await get_http_client()
        url = get_webdav_url(params.path)
        
        response = await client.request('MKCOL', url)
        
        if response.status_code == 201:
            return f"✅ Folder created successfully: {params.path}"
        
        elif response.status_code == 405:
            return f"Error: Folder '{params.path}' already exists."
        
        elif response.status_code == 409:
            return f"Error: Parent folder doesn't exist. Create parent folders first."
        
        elif response.status_code == 401:
            return "Error: Authentication failed."
        
        else:
            return f"Error: Failed to create folder (HTTP {response.status_code})"
    
    except Exception as e:
        return f"Error creating folder: {str(e)}"


@mcp.tool(
    name="nextcloud_move_item",
    annotations={
        "title": "Move NextCloud Item",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def move_item(params: MoveItemInput) -> str:
    """
    Move a file or folder in NextCloud.
    
    Moves a file or folder from the source path to the destination path.
    This is equivalent to a rename if staying in the same directory.
    
    Args:
        params: MoveItemInput with source and destination paths
    
    Returns:
        Success message with new path
    """
    try:
        client = await get_http_client()
        source_url = get_webdav_url(params.source)
        dest_url = get_webdav_url(params.destination)
        
        response = await client.request(
            'MOVE',
            source_url,
            headers={
                'Destination': dest_url
            }
        )
        
        if response.status_code in [201, 204]:
            return f"✅ Moved successfully: {params.source} → {params.destination}"
        
        elif response.status_code == 404:
            return f"Error: Source '{params.source}' not found."
        
        elif response.status_code == 412:
            return f"Error: Destination '{params.destination}' already exists."
        
        else:
            return f"Error: Move failed (HTTP {response.status_code})"
    
    except Exception as e:
        return f"Error moving item: {str(e)}"


@mcp.tool(
    name="nextcloud_copy_item",
    annotations={
        "title": "Copy NextCloud Item",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def copy_item(params: CopyItemInput) -> str:
    """
    Copy a file or folder in NextCloud.
    
    Creates a copy of a file or folder at the destination path.
    The original remains unchanged.
    
    Args:
        params: CopyItemInput with source and destination paths
    
    Returns:
        Success message with copied path
    """
    try:
        client = await get_http_client()
        source_url = get_webdav_url(params.source)
        dest_url = get_webdav_url(params.destination)
        
        response = await client.request(
            'COPY',
            source_url,
            headers={
                'Destination': dest_url
            }
        )
        
        if response.status_code in [201, 204]:
            return f"✅ Copied successfully: {params.source} → {params.destination}"
        
        elif response.status_code == 404:
            return f"Error: Source '{params.source}' not found."
        
        elif response.status_code == 412:
            return f"Error: Destination '{params.destination}' already exists."
        
        else:
            return f"Error: Copy failed (HTTP {response.status_code})"
    
    except Exception as e:
        return f"Error copying item: {str(e)}"


@mcp.tool(
    name="nextcloud_delete_item",
    annotations={
        "title": "Delete NextCloud Item",
        "readOnlyHint": False,
        "destructiveHint": True,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def delete_item(params: DeleteItemInput) -> str:
    """
    Delete a file or folder from NextCloud.
    
    WARNING: This permanently deletes the item. Items may be moved to trash
    depending on NextCloud configuration, but should be considered permanent.
    
    Args:
        params: DeleteItemInput with path to delete
    
    Returns:
        Success message confirming deletion
    """
    try:
        client = await get_http_client()
        url = get_webdav_url(params.path)
        
        response = await client.delete(url)
        
        if response.status_code == 204:
            return f"✅ Deleted successfully: {params.path}"
        
        elif response.status_code == 404:
            return f"Error: Path '{params.path}' not found (may already be deleted)."
        
        elif response.status_code == 401:
            return "Error: Authentication failed."
        
        elif response.status_code == 403:
            return f"Error: Permission denied. You don't have permission to delete '{params.path}'"
        
        else:
            return f"Error: Delete failed (HTTP {response.status_code})"
    
    except Exception as e:
        return f"Error deleting item: {str(e)}"


# ============================================================================
# Server Lifecycle
# ============================================================================

if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
