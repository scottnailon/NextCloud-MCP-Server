from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="mcp-nextcloud",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Model Context Protocol server for NextCloud integration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/nextcloud-mcp",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.9",
    install_requires=[
        "mcp>=1.0.0",
        "httpx>=0.27.0",
        "pydantic>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "nextcloud-mcp=nextcloud_mcp:main",
        ],
    },
    keywords="mcp nextcloud webdav claude ai assistant",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/nextcloud-mcp/issues",
        "Source": "https://github.com/yourusername/nextcloud-mcp",
        "Documentation": "https://github.com/yourusername/nextcloud-mcp#readme",
    },
)
