# NextCloud MCP Server - Evaluation Guide

## Overview

To properly evaluate the NextCloud MCP server, you need to create questions based on **YOUR ACTUAL NextCloud data**. The evaluation questions must use real files, folders, and content that exist in your NextCloud instance.

## Creating Your Evaluation Questions

Follow these steps to create effective evaluation questions:

### Step 1: Explore Your NextCloud Content

Use the READ-ONLY tools to understand what data is available:

```python
# List your root directory
nextcloud_list_files(path="/")

# Explore specific folders
nextcloud_list_files(path="/Documents")
nextcloud_list_files(path="/Photos")

# Search for files
nextcloud_search_files(query="report", path="/")

# Get file details
nextcloud_get_file_info(path="/Documents/important.pdf")
```

### Step 2: Identify Stable Content

Look for:
- **Old files** that won't change (e.g., archived reports from 2023)
- **Completed projects** with final deliverables
- **Historical photos** with specific dates
- **Specific document** content you can verify

### Step 3: Create Complex Questions

Questions should:
- Require multiple tool calls (3-10+ calls)
- Combine different operations (search, list, read, get info)
- Test edge cases (large directories, nested folders, specific file types)
- Have a single, verifiable answer

## Example Evaluation Template

Here's a template showing the types of questions to create. **Replace these with questions based on YOUR NextCloud data:**

```xml
<evaluation>
  <!-- Example 1: Search and count -->
  <qa_pair>
    <question>How many PDF files are in the /Documents/Reports/2023 folder?</question>
    <answer>7</answer>
  </qa_pair>

  <!-- Example 2: Find specific file -->
  <qa_pair>
    <question>What is the exact filename (including extension) of the quarterly report from Q4 2023 in the /Documents/Reports folder?</question>
    <answer>Q4-2023-Report.pdf</answer>
  </qa_pair>

  <!-- Example 3: File properties -->
  <qa_pair>
    <question>What is the file size in bytes of /Photos/Vacation/beach.jpg?</question>
    <answer>2547392</answer>
  </qa_pair>

  <!-- Example 4: Content search -->
  <qa_pair>
    <question>How many text files in /Documents contain the word "budget" in their filename?</question>
    <answer>3</answer>
  </qa_pair>

  <!-- Example 5: Date comparison -->
  <qa_pair>
    <question>Which file in /Projects was last modified most recently: project-a.docx or project-b.docx? Answer with just the filename.</question>
    <answer>project-b.docx</answer>
  </qa_pair>

  <!-- Example 6: Nested navigation -->
  <qa_pair>
    <question>In the /Photos directory, which subfolder contains the most image files (jpg, png, gif)? Answer with just the folder name.</question>
    <answer>Summer2023</answer>
  </qa_pair>

  <!-- Example 7: Size comparison -->
  <qa_pair>
    <question>What is the combined size in MB of all PDF files in /Documents/Contracts? Round to the nearest whole number.</question>
    <answer>45</answer>
  </qa_pair>

  <!-- Example 8: Complex search -->
  <qa_pair>
    <question>Find all files in /Work that are larger than 1MB and have "presentation" in their filename. How many files match these criteria?</question>
    <answer>4</answer>
  </qa_pair>

  <!-- Example 9: Content verification -->
  <qa_pair>
    <question>What is the exact file ID (fileid) of /README.md in your root directory?</question>
    <answer>12345678</answer>
  </qa_pair>

  <!-- Example 10: Multi-step query -->
  <qa_pair>
    <question>In the folder that contains the most subfolders, what is the name of the oldest file (by last modified date)? Answer with just the filename.</question>
    <answer>archive-2020.zip</answer>
  </qa_pair>
</evaluation>
```

## Question Design Patterns

### Pattern 1: Counting and Filtering
```
"How many [file type] are in [specific folder] that [meet condition]?"
```

### Pattern 2: Property Extraction
```
"What is the [property] of [specific file]?"
```

### Pattern 3: Comparison
```
"Which [item] has the [highest/lowest] [property]?"
```

### Pattern 4: Multi-step Navigation
```
"In the folder with [condition], find the file that [condition]."
```

### Pattern 5: Search and Analyze
```
"Find all files that [match criteria] and [perform calculation]."
```

## Creating Your Evaluation File

1. **Explore your NextCloud** using the tools
2. **Identify stable content** (old files, archived data)
3. **Manually verify answers** by checking each one yourself
4. **Write questions** that test multiple tool capabilities
5. **Save as XML** in the format shown above
6. **Name the file** `nextcloud_evaluation.xml`

## Evaluation Requirements Checklist

- [ ] All questions use ONLY read-only operations
- [ ] Each question is independent (doesn't depend on others)
- [ ] Questions require 3-10+ tool calls to answer
- [ ] Answers are single, verifiable values
- [ ] Answers won't change over time
- [ ] Questions test different tool combinations
- [ ] Questions reflect realistic use cases
- [ ] You've manually verified each answer

## Running Evaluations

Once you have your evaluation file:

```bash
# Install evaluation dependencies
pip install anthropic mcp

# Run the evaluation
python evaluate.py nextcloud_evaluation.xml
```

## Tips for Good Evaluations

1. **Use specific paths**: Don't use `/` for everything - use actual folder paths
2. **Verify manually first**: Check each answer yourself before adding to evaluation
3. **Test edge cases**: Large directories, empty folders, binary files
4. **Mix complexity levels**: Some easy (1-2 calls), some hard (10+ calls)
5. **Be specific in questions**: Include units, formats, and exact specifications

## Example: Creating Your First Question

Let's walk through creating one question:

1. **Explore**: `nextcloud_list_files(path="/Documents")`
2. **Find stable content**: See `Annual_Report_2023.pdf`
3. **Get details**: `nextcloud_get_file_info(path="/Documents/Annual_Report_2023.pdf")`
4. **Verify answer**: File size is 3,421,889 bytes
5. **Write question**: "What is the file size in bytes of /Documents/Annual_Report_2023.pdf?"
6. **Add to XML**: 
```xml
<qa_pair>
  <question>What is the file size in bytes of /Documents/Annual_Report_2023.pdf?</question>
  <answer>3421889</answer>
</qa_pair>
```

## Need Help?

If you're unsure about creating evaluations:
1. Start with simple questions (file counts, sizes)
2. Gradually add complexity (multi-folder searches)
3. Test each question manually before adding
4. Refer to the evaluation examples in this guide

---

**Remember**: The goal is to test if an LLM can effectively use the MCP server tools to answer realistic questions about YOUR NextCloud content.
