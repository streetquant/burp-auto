#!/usr/bin/env python3
"""
Syntax check for the Intelligent Recursive Crawler Agent
"""
import ast
import sys
from pathlib import Path

def check_syntax(file_path):
    """Check Python syntax of a file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse the AST to check for syntax errors
        ast.parse(content)
        print(f"✓ Syntax OK: {file_path}")
        return True
    except SyntaxError as e:
        print(f"✗ Syntax Error in {file_path}:")
        print(f"  Line {e.lineno}: {e.text.strip() if e.text else ''}")
        print(f"  {' ' * (e.offset - 1)}^")
        print(f"  {e.msg}")
        return False
    except Exception as e:
        print(f"✗ Error reading {file_path}: {str(e)}")
        return False

def main():
    # Check the crawler agent file
    crawler_file = Path("abbh/agents/recon/intelligent_recursive_crawler_agent.py")
    
    if not crawler_file.exists():
        print(f"File not found: {crawler_file}")
        return 1
    
    success = check_syntax(crawler_file)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())