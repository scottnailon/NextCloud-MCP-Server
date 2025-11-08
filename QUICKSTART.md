# ⚡ NextCloud MCP Server - Quick Start (5 Minutes)

Get up and running with NextCloud + Claude in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- A NextCloud account
- Claude Desktop installed

## Step 1: Install Dependencies (1 minute)

```bash
pip install mcp httpx pydantic
```

## Step 2: Get Your NextCloud App Password (2 minutes)

1. Log into NextCloud web interface
2. Click your profile picture → **Settings**
3. Go to **Security** in the left sidebar
4. Scroll down to **Devices & sessions**
5. Under "App passwords", enter a name like `Claude MCP`
6. Click **Create new app password**
7. **Copy the generated password** (you'll need it next)

## Step 3: Configure Environment Variables (1 minute)

### Option A: Create .env file (Recommended)

Create a file called `.env`:

```bash
NEXTCLOUD_URL=https://your-nextcloud-instance.com
NEXTCLOUD_USERNAME=your_username
NEXTCLOUD_PASSWORD=your-app-password-here
```

### Option B: Export variables

```bash
export NEXTCLOUD_URL="https://your-nextcloud-instance.com"
export NEXTCLOUD_USERNAME="your_username"
export NEXTCLOUD_PASSWORD="your-app-password-here"
```

## Step 4: Test Connection (30 seconds)

```bash
python test_connection.py
```

You should see:
```
✨ All tests passed! Your NextCloud MCP server is ready!
```

## Step 5: Configure Claude Desktop (1 minute)

### Find your config file:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

### Add this configuration:

```json
{
  "mcpServers": {
    "nextcloud": {
      "command": "python",
      "args": ["/absolute/path/to/nextcloud_mcp.py"],
      "env": {
        "NEXTCLOUD_URL": "https://your-nextcloud-instance.com",
        "NEXTCLOUD_USERNAME": "your_username",
        "NEXTCLOUD_PASSWORD": "your-app-password-here"
      }
    }
  }
}
```

**Important**: Replace `/absolute/path/to/nextcloud_mcp.py` with the actual path!

To find the absolute path:
```bash
# Run this in the directory where nextcloud_mcp.py is located
pwd
# Then append /nextcloud_mcp.py to that path
```

## Step 6: Restart Claude Desktop

1. Completely quit Claude Desktop
2. Start it again
3. Open a new conversation

## Step 7: Test It! (30 seconds)

Try these commands in Claude:

```
Show me my NextCloud files
```

```
List what's in my Documents folder on NextCloud
```

```
Search my NextCloud for PDF files
```

## ✅ Success!

If Claude responds with your files, you're all set! 🎉

## Common Issues

### "Authentication failed"
- ✅ Double-check your username (not email)
- ✅ Use the app password, not your main password
- ✅ Verify NEXTCLOUD_URL is correct (include https://)

### "Path not found"
- ✅ Ensure paths start with `/`
- ✅ Check spelling and case sensitivity

### "Connection timeout"
- ✅ Verify NextCloud is accessible from your network
- ✅ Check firewall settings

### Claude doesn't see the tools
- ✅ Verify config file location is correct
- ✅ Check JSON syntax is valid
- ✅ Use absolute path for nextcloud_mcp.py
- ✅ Restart Claude Desktop completely

## What's Next?

### Try These Commands:

**Browse and search:**
```
What folders do I have in NextCloud?
Find all my presentation files
Show me recent documents
```

**Read files:**
```
Read my /Documents/notes.txt file
What's in /meeting-notes.md?
```

**Create and organize:**
```
Create a new file in NextCloud at /todo.md with this content: [content]
Create a folder called /Projects/NewProject
Move /temp/file.pdf to /Documents/
```

### Learn More:

- **Full documentation**: See `README.md`
- **Usage examples**: See `PROJECT_SUMMARY.md`
- **Sharing**: See `PUBLISHING_GUIDE.md`

## Pro Tips

1. **Use app passwords**: Never use your main password
2. **Start simple**: Begin with read-only operations
3. **Be specific**: Use full paths like `/Documents/file.txt`
4. **Check errors**: Error messages guide you to solutions

## Need Help?

1. Check `README.md` for detailed troubleshooting
2. Run `python test_connection.py` to diagnose issues
3. Verify your NextCloud is accessible in a web browser
4. Check Claude Desktop logs

## Enjoy!

You now have Claude connected to your NextCloud! Ask Claude to help manage your files, search documents, and organize your cloud storage.

**Time from start to finish: ~5 minutes** ⚡

---

**Questions?** Check the comprehensive README.md or open an issue on GitHub.
