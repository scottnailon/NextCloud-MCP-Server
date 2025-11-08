# Publishing Guide: NextCloud MCP Server

This guide walks you through sharing your NextCloud MCP server with the community.

## Step 1: Prepare Your Repository

### 1.1 Create GitHub Repository

```bash
# Initialize git repository
git init
git add .
git commit -m "Initial commit: NextCloud MCP server"

# Create repository on GitHub (via web interface or CLI)
gh repo create nextcloud-mcp --public --source=. --remote=origin

# Push to GitHub
git push -u origin main
```

### 1.2 Add Essential Files

Ensure your repository has:
- [x] `nextcloud_mcp.py` - Main server implementation
- [x] `README.md` - Comprehensive documentation
- [x] `requirements.txt` - Python dependencies  
- [x] `setup.py` - Package setup
- [x] `pyproject.toml` - Modern Python packaging
- [x] `.env.example` - Configuration template
- [x] `EVALUATION_GUIDE.md` - Evaluation instructions
- [ ] `LICENSE` - License file (MIT recommended)
- [ ] `.gitignore` - Git ignore file

### 1.3 Create LICENSE File

Create a `LICENSE` file with MIT License:

```
MIT License

Copyright (c) 2024 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 1.4 Create .gitignore

Create a `.gitignore` file:

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
ENV/
env/

# Environment variables
.env
.env.local

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Testing
.pytest_cache/
.coverage
htmlcov/

# Distribution
dist/
build/
```

## Step 2: Publish to PyPI

### 2.1 Create PyPI Account

1. Go to https://pypi.org/account/register/
2. Create an account and verify your email
3. Enable 2FA (recommended)

### 2.2 Install Build Tools

```bash
pip install build twine
```

### 2.3 Build the Package

```bash
# Clean previous builds
rm -rf dist/ build/ *.egg-info

# Build the package
python -m build
```

This creates:
- `dist/mcp-nextcloud-1.0.0.tar.gz` - Source distribution
- `dist/mcp_nextcloud-1.0.0-py3-none-any.whl` - Wheel distribution

### 2.4 Test Upload to TestPyPI (Optional but Recommended)

```bash
# Upload to TestPyPI first
python -m twine upload --repository testpypi dist/*

# Test installation from TestPyPI
pip install --index-url https://test.pypi.org/simple/ mcp-nextcloud
```

### 2.5 Upload to PyPI

```bash
# Upload to PyPI
python -m twine upload dist/*

# You'll be prompted for:
# Username: __token__
# Password: pypi-... (your API token)
```

### 2.6 Verify Installation

```bash
# Test installation from PyPI
pip install mcp-nextcloud

# Verify it works
python -c "import nextcloud_mcp; print('Success!')"
```

## Step 3: Submit to MCP Registry

The MCP Registry is the official directory where community members discover MCP servers.

### 3.1 Prepare Your Submission

Create `mcp-registry-entry.json`:

```json
{
  "name": "nextcloud",
  "displayName": "NextCloud",
  "description": "Connect to your NextCloud instance to browse, search, read, and manage files via WebDAV",
  "repository": "https://github.com/yourusername/nextcloud-mcp",
  "homepage": "https://github.com/yourusername/nextcloud-mcp",
  "author": {
    "name": "Your Name",
    "url": "https://github.com/yourusername"
  },
  "license": "MIT",
  "categories": ["productivity", "file-management", "storage"],
  "runtime": "python",
  "configuration": {
    "command": "python",
    "args": ["path/to/nextcloud_mcp.py"],
    "env": {
      "NEXTCLOUD_URL": {
        "description": "Your NextCloud instance URL",
        "required": true,
        "example": "https://cloud.example.com"
      },
      "NEXTCLOUD_USERNAME": {
        "description": "Your NextCloud username",
        "required": true,
        "example": "john.doe"
      },
      "NEXTCLOUD_PASSWORD": {
        "description": "Your NextCloud app password (recommended) or user password",
        "required": true,
        "sensitive": true
      }
    }
  },
  "features": [
    "List files and directories",
    "Search files by name and type",
    "Read file contents",
    "Upload files",
    "Create folders",
    "Move and copy files",
    "Delete files and folders"
  ],
  "version": "1.0.0"
}
```

### 3.2 Submit Pull Request

1. Fork the MCP Registry repository:
   ```bash
   gh repo fork modelcontextprotocol/registry --clone
   cd registry
   ```

2. Add your server entry:
   ```bash
   # Add your JSON file to the servers directory
   cp mcp-registry-entry.json servers/nextcloud.json
   
   # Commit and push
   git add servers/nextcloud.json
   git commit -m "Add NextCloud MCP server"
   git push origin main
   ```

3. Create Pull Request:
   ```bash
   gh pr create --title "Add NextCloud MCP Server" \
                --body "Adds NextCloud integration via WebDAV API"
   ```

### 3.3 Registry Requirements

Ensure your submission meets these requirements:
- [ ] Comprehensive README with setup instructions
- [ ] Clear configuration documentation
- [ ] Example usage scenarios
- [ ] Error handling and troubleshooting guide
- [ ] Evaluation tests (optional but recommended)
- [ ] Open source license
- [ ] Active maintenance commitment

## Step 4: Promote in the Community

### 4.1 Share on Social Media

**Twitter/X Post Template:**
```
🚀 Just released a NextCloud MCP server! 

Connect @AnthropicAI Claude to your NextCloud to:
✅ Browse files
✅ Search content  
✅ Read documents
✅ Manage storage

Install: pip install mcp-nextcloud

GitHub: [your-repo-url]

#MCP #AI #NextCloud
```

**LinkedIn Post Template:**
```
I'm excited to share my latest project: a Model Context Protocol (MCP) server for NextCloud!

This integration enables AI assistants like Claude to interact with your NextCloud storage:
• Browse and search files
• Read document contents
• Upload and organize files
• Manage your cloud storage

The MCP makes it seamless to connect AI to your data while maintaining security and control.

Check it out on GitHub: [your-repo-url]
Install: pip install mcp-nextcloud

#AI #OpenSource #Productivity #NextCloud
```

### 4.2 Community Channels

Share in relevant communities:

**Reddit:**
- r/selfhosted
- r/nextcloud
- r/Python
- r/artificial

**Discord:**
- MCP Discord server
- NextCloud Discord
- Python Discord

**Forums:**
- NextCloud Community Forum
- Hacker News (Show HN: NextCloud MCP Server)
- Dev.to blog post

### 4.3 Write a Blog Post

Create a comprehensive blog post covering:
1. **Introduction**: What problem does this solve?
2. **Setup Guide**: Step-by-step installation
3. **Use Cases**: Real-world examples
4. **Technical Deep Dive**: How it works
5. **Future Plans**: What's coming next

Publish on:
- Medium
- Dev.to
- Hashnode
- Your personal blog

### 4.4 Create Video Tutorial

Make a YouTube video showing:
- Installation and setup (5 min)
- Basic usage examples (10 min)
- Advanced features (5 min)
- Q&A and tips (5 min)

## Step 5: Maintain and Improve

### 5.1 Monitor Issues

Set up GitHub notifications:
```bash
# Watch your repository
gh repo set-default yourusername/nextcloud-mcp
gh repo set-default --view web
```

Respond to:
- Bug reports within 48 hours
- Feature requests within 1 week
- Pull requests within 1 week

### 5.2 Release Updates

When releasing new versions:

```bash
# Update version in pyproject.toml and setup.py
# Commit changes
git add pyproject.toml setup.py
git commit -m "Bump version to 1.1.0"
git tag v1.1.0
git push origin main --tags

# Build and upload to PyPI
rm -rf dist/ build/ *.egg-info
python -m build
python -m twine upload dist/*
```

### 5.3 Gather Feedback

Create a feedback form or issue template:

**Feature Request Template** (`.github/ISSUE_TEMPLATE/feature_request.md`):
```markdown
---
name: Feature Request
about: Suggest an idea for this project
title: '[FEATURE] '
labels: enhancement
assignees: ''
---

**Is your feature request related to a problem?**
A clear description of the problem.

**Describe the solution you'd like**
What you want to happen.

**Additional context**
Any other context or screenshots.
```

**Bug Report Template** (`.github/ISSUE_TEMPLATE/bug_report.md`):
```markdown
---
name: Bug Report
about: Create a report to help us improve
title: '[BUG] '
labels: bug
assignees: ''
---

**Describe the bug**
Clear and concise description.

**To Reproduce**
Steps to reproduce the behavior.

**Expected behavior**
What should have happened.

**Environment:**
- OS: [e.g., macOS 14.1]
- Python version: [e.g., 3.11]
- NextCloud version: [e.g., 27.1.4]
```

## Step 6: Metrics and Success

Track your project's impact:

### GitHub Metrics
- Stars and forks
- Issues and PRs
- Contributors
- Traffic and clones

### PyPI Metrics
- Download statistics: https://pypistats.org/packages/mcp-nextcloud
- Version adoption rates

### Community Engagement
- Reddit upvotes and comments
- Twitter/LinkedIn engagement
- Blog post views
- Video watch time

## Checklist for Launch

- [ ] Code reviewed and tested
- [ ] README is comprehensive
- [ ] LICENSE file added
- [ ] .gitignore configured
- [ ] Published to GitHub
- [ ] Uploaded to PyPI
- [ ] Submitted to MCP Registry
- [ ] Shared on social media
- [ ] Posted in relevant communities
- [ ] Blog post published
- [ ] Issue templates configured
- [ ] Documentation is clear
- [ ] Examples are working

## Resources

- **MCP Documentation**: https://modelcontextprotocol.io
- **MCP Registry**: https://github.com/modelcontextprotocol/registry
- **PyPI Publishing Guide**: https://packaging.python.org/tutorials/packaging-projects/
- **NextCloud API Docs**: https://docs.nextcloud.com/server/latest/developer_manual/

## Support

If you need help:
- MCP Discord: [invite link]
- GitHub Discussions: Create discussions in your repo
- Stack Overflow: Tag with `mcp` and `nextcloud`

## Congratulations!

You've successfully built and shared an MCP server with the community! 🎉

Remember to:
- Respond to issues promptly
- Update documentation regularly
- Release fixes and features
- Engage with users
- Keep improving based on feedback

Happy coding! 🚀
