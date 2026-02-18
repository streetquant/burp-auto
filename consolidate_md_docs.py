#!/usr/bin/env python3
"""
Script to consolidate all Markdown documentation files in the repository.
"""
import os
from pathlib import Path

def find_md_files():
    """Find all Markdown files in the repository, excluding virtual environments."""
    md_files = []
    for root, dirs, files in os.walk('.'):
        # Exclude virtual environments and other non-project directories
        dirs[:] = [d for d in dirs if d not in ['.venv', '.pytest_cache']]
        for file in files:
            if file.lower().endswith('.md'):
                full_path = os.path.join(root, file)
                # Also filter out site-packages references that might slip through
                if 'site-packages' not in full_path:
                    md_files.append(full_path)
    return sorted(md_files)

def read_file_content(file_path):
    """Read the content of a file, handling potential encoding issues."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        # If UTF-8 fails, try with latin-1 encoding
        with open(file_path, 'r', encoding='latin-1') as f:
            return f.read()

def consolidate_docs():
    """Consolidate all Markdown files into a single file."""
    md_files = find_md_files()
    print(f"Found {len(md_files)} Markdown files to consolidate")
    
    consolidated_content = []
    
    for file_path in md_files:
        print(f"Processing: {file_path}")
        
        # Add separator before each file
        separator_start = f"\n--- START OF {file_path} ---\n"
        consolidated_content.append(separator_start)
        
        # Read and add file content
        try:
            content = read_file_content(file_path)
            consolidated_content.append(content)
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            # Add error message in place of content
            consolidated_content.append(f"[ERROR: Could not read content - {e}]")
        
        # Add separator after each file
        separator_end = f"\n--- END OF {file_path} ---\n"
        consolidated_content.append(separator_end)
    
    # Write consolidated content to docs/consolidated_docs.md
    output_path = "docs/consolidated_docs.md"
    
    # Create docs directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as output_file:
        output_file.write("".join(consolidated_content))
    
    print(f"\nConsolidated documentation created at: {output_path}")
    print(f"Total files consolidated: {len(md_files)}")
    
    return output_path, len(md_files)

if __name__ == "__main__":
    consolidate_docs()