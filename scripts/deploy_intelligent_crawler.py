#!/usr/bin/env python3
"""
Deployment wrapper for ABBH Intelligent Recursive Crawler.
This script is now a convenience wrapper around the main 'hunt' CLI command.

For direct usage, prefer:
    python main.py hunt <domain> [options]

Or for the recursive crawler specifically:
    python main.py recursive-crawl --url <url> [options]
"""
import subprocess
import argparse
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description='Deploy ABBH Intelligent Recursive Crawler (wrapper script)',
        epilog='This is a wrapper. For full options, use: python main.py hunt --help'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config/default.yaml',
        help='Path to crawler configuration file'
    )
    parser.add_argument(
        '--target',
        type=str,
        required=True,
        help='Target URL to crawl'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Run in test mode with limited depth (uses recursive-crawl command)'
    )
    parser.add_argument(
        '--full-hunt',
        action='store_true',
        help='Run full autonomous hunt mode (default: recursive crawl only)'
    )
    
    args = parser.parse_args()
    
    # Build command
    if args.full_hunt:
        # Use the hunt command for full autonomous assessment
        cmd = [
            sys.executable,
            'main.py',
            'hunt',
            args.target,
            '--config', args.config,
        ]
        if args.test:
            cmd.extend(['--steps', '3'])  # Limit steps in test mode
    else:
        # Use recursive-crawl for crawler-only mode
        cmd = [
            sys.executable,
            'main.py',
            'recursive-crawl',
            '--url', args.target,
            '--config', args.config,
        ]
        if args.test:
            cmd.extend(['--max-depth', '2', '--max-pages', '10'])
    
    print(f"Running: {' '.join(cmd)}")
    print()
    
    # Execute the command
    try:
        result = subprocess.run(cmd, check=False)
        sys.exit(result.returncode)
    except KeyboardInterrupt:
        print("\n\nDeployment interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nDeployment failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
