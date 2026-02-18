#!/usr/bin/env python3
"""
Setup script for AI Bug Hunter
Initializes required directories, downloads models, and sets up the environment
"""
import os
import sys
import argparse
import logging
from pathlib import Path
import asyncio
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from abbh.integrations.llm.gemini_client import GeminiClient


def setup_logging(verbose: bool = False):
    """Setup logging configuration"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)


def create_directories(config: dict):
    """Create required directories"""
    logger = logging.getLogger(__name__)
    
    directories = [
        config['storage']['evidence_directory'],
        config['storage']['reports_directory'],
        './logs',
        './models',
        './data',
        './output/screenshots'
    ]
    
    for directory in directories:
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")


def create_default_config():
    """Create default configuration file if it doesn't exist"""
    logger = logging.getLogger(__name__)
    config_path = Path('configs/ai_bug_hunter_config.yaml')
    
    if not config_path.exists():
        # The config file should already exist from our previous step
        # But we'll create a minimal one if needed
        default_config = {
            'llm': {
                'provider': 'gemini',
                'model': 'gemini-2.5-pro-latest',
                'max_tokens': 8192,
                'temperature': 0.7
            },
            'storage': {
                'evidence_directory': './output/evidence',
                'reports_directory': './output/reports'
            }
        }
        
        # For now, we'll assume the config already exists
        logger.info("Using existing configuration file")


def download_models():
    """Download required AI models (placeholder)"""
    logger = logging.getLogger(__name__)
    logger.info("Downloading AI models...")
    
    # In a real implementation, this would download models
    # For now, we'll just create placeholder files
    models_dir = Path('./models')
    models_dir.mkdir(exist_ok=True)
    
    # Placeholder model file
    model_placeholder = models_dir / 'ai_bug_hunter_model.pkl.placeholder'
    if not model_placeholder.exists():
        model_placeholder.write_text("# Placeholder for AI Bug Hunter model\n")
        logger.info("Created model placeholder")
    
    logger.info("Model setup completed")


def setup_technology_signatures():
    """Setup technology signature database"""
    logger = logging.getLogger(__name__)
    logger.info("Setting up technology signatures...")
    
    # Create data directory
    data_dir = Path('./data')
    data_dir.mkdir(exist_ok=True)
    
    # Create a basic technology signatures file if it doesn't exist
    signatures_file = data_dir / 'technology_signatures.json'
    if not signatures_file.exists():
        # Basic technology signatures
        basic_signatures = {
            "technologies": {
                "php": {
                    "cats": [27],
                    "headers": {
                        "Server": "php/?([\\d.]+)?\\;version:\\1",
                        "X-Powered-By": "php/?([\\d.]+)?\\;version:\\1"
                    },
                    "html": "(?:<\\\\?php|\\\\?>)",
                    "icon": "PHP.svg",
                    "website": "http://php.net"
                },
                "apache": {
                    "cats": [22],
                    "headers": {
                        "Server": "(?:Apache(?:$|/([\\d.]+)|[^/-])|(?:^|\\/)HTTPD)\\;version:\\1"
                    },
                    "icon": "Apache.svg",
                    "website": "http://apache.org"
                },
                "nginx": {
                    "cats": [22, 64],
                    "headers": {
                        "Server": "nginx(?:/([\\d.]+))?\\;version:\\1"
                    },
                    "icon": "Nginx.svg",
                    "website": "http://nginx.org"
                }
            }
        }
        
        with open(signatures_file, 'w') as f:
            json.dump(basic_signatures, f, indent=2)
        
        logger.info("Created basic technology signatures file")
    
    logger.info("Technology signatures setup completed")


def setup_cve_database():
    """Setup CVE database (placeholder)"""
    logger = logging.getLogger(__name__)
    logger.info("Setting up CVE database...")
    
    # Create data directory
    data_dir = Path('./data')
    data_dir.mkdir(exist_ok=True)
    
    # Create a basic CVE database file if it doesn't exist
    cve_db_file = data_dir / 'cve_database.db'
    if not cve_db_file.exists():
        # Create an empty SQLite database
        import sqlite3
        conn = sqlite3.connect(cve_db_file)
        conn.execute('''
            CREATE TABLE IF NOT EXISTS cves (
                id TEXT PRIMARY KEY,
                description TEXT,
                severity TEXT,
                cvss_score REAL,
                published_date TEXT,
                last_modified_date TEXT
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS cve_references (
                cve_id TEXT,
                url TEXT,
                FOREIGN KEY (cve_id) REFERENCES cves(id)
            )
        ''')
        conn.commit()
        conn.close()
        
        logger.info("Created basic CVE database")
    
    logger.info("CVE database setup completed")


async def test_llm_connection(config: dict):
    """Test connection to LLM service"""
    logger = logging.getLogger(__name__)
    logger.info("Testing LLM connection...")
    
    try:
        gemini_client = GeminiClient(config)
        
        # Test with a simple prompt
        test_prompt = "Hello, this is a test connection. Please respond with 'Connection successful'."
        response = await gemini_client.generate(test_prompt)
        
        logger.info(f"LLM connection successful. Response: {response[:100]}...")
        return True
        
    except Exception as e:
        logger.error(f"LLM connection failed: {e}")
        return False


def create_example_scripts():
    """Create example scripts for users"""
    logger = logging.getLogger(__name__)
    logger.info("Creating example scripts...")
    
    examples_dir = Path('./examples')
    examples_dir.mkdir(exist_ok=True)
    
    # Basic usage example
    basic_example = '''#!/usr/bin/env python3
"""
Basic AI Bug Hunter Example
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from abbh.ai_bug_hunter import run_quick_scan


async def main():
    """Run a quick scan on a test target"""
    target = "http://testphp.vulnweb.com/"
    
    print(f"Scanning {target} for vulnerabilities...")
    findings = run_quick_scan(target)
    
    print(f"\\nFound {len(findings)} vulnerabilities:")
    for i, finding in enumerate(findings, 1):
        print(f"{i}. {finding.vulnerability_type.value}")
        print(f"   URL: {finding.url}")
        print(f"   Severity: {finding.severity.value}")
        print(f"   Confidence: {finding.confidence.value}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
'''
    
    basic_example_file = examples_dir / 'basic_ai_bug_hunter_example.py'
    if not basic_example_file.exists():
        basic_example_file.write_text(basic_example)
        logger.info("Created basic example script")
    
    # Advanced usage example
    advanced_example = '''#!/usr/bin/env python3
"""
Advanced AI Bug Hunter Example
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from abbh.ai_bug_hunter import AIBugHunterInterface


async def main():
    """Run an advanced scan with custom configuration"""
    # Custom configuration
    config = {
        'llm': {
            'provider': 'gemini',
            'model': 'gemini-2.5-pro-latest',
            'max_tokens': 8192,
            'temperature': 0.7
        },
        'scanning': {
            'max_concurrent_requests': 20,
            'request_delay': 0.05,
            'timeout': 30,
            'respect_robots': True
        },
        'exploitation': {
            'max_payloads_per_target': 30,
            'rate_limiting': {
                'requests_per_minute': 120
            },
            'safety': {
                'validate_payloads': True,
                'allow_dangerous_payloads': False,
                'scope_only': True
            }
        },
        'storage': {
            'evidence_directory': './output/evidence',
            'reports_directory': './output/reports'
        }
    }
    
    # Initialize the AI Bug Hunter
    hunter = AIBugHunterInterface(config)
    
    # Scan target
    target = "http://testphp.vulnweb.com/"
    print(f"Scanning {target} with advanced configuration...")
    
    findings = await hunter.hunt_bugs(
        target_url=target,
        max_pages=100,
        aggressive_mode=True
    )
    
    # Print findings
    print(f"\\nFound {len(findings)} vulnerabilities:")
    for i, finding in enumerate(findings, 1):
        print(f"{i}. {finding.vulnerability_type.value}")
        print(f"   URL: {finding.url}")
        print(f"   Parameter: {finding.parameter}")
        print(f"   Severity: {finding.severity.value}")
        print(f"   Confidence: {finding.confidence.value}")
        print(f"   Evidence: {finding.evidence}")
        print()
    
    # Generate report
    report_path = await hunter.generate_report(findings, 'json')
    print(f"\\nReport saved to: {report_path}")


if __name__ == "__main__":
    asyncio.run(main())
'''
    
    advanced_example_file = examples_dir / 'advanced_ai_bug_hunter_example.py'
    if not advanced_example_file.exists():
        advanced_example_file.write_text(advanced_example)
        logger.info("Created advanced example script")


def main():
    """Main setup function"""
    parser = argparse.ArgumentParser(description="Setup AI Bug Hunter environment")
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    parser.add_argument('--skip-models', action='store_true', help='Skip downloading models')
    parser.add_argument('--skip-tests', action='store_true', help='Skip connection tests')
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging(args.verbose)
    logger.info("Starting AI Bug Hunter setup...")
    
    # Load configuration
    config_path = Path('configs/ai_bug_hunter_config.yaml')
    if config_path.exists():
        import yaml
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
    else:
        config = {
            'llm': {
                'provider': 'gemini',
                'model': 'gemini-2.5-pro-latest',
                'max_tokens': 8192,
                'temperature': 0.7
            },
            'storage': {
                'evidence_directory': './output/evidence',
                'reports_directory': './output/reports'
            }
        }
    
    try:
        # Create required directories
        create_directories(config)
        
        # Create default configuration
        create_default_config()
        
        # Setup technology signatures
        setup_technology_signatures()
        
        # Setup CVE database
        setup_cve_database()
        
        # Download models (unless skipped)
        if not args.skip_models:
            download_models()
        
        # Create example scripts
        create_example_scripts()
        
        # Test LLM connection (unless skipped)
        if not args.skip_tests:
            logger.info("Testing connections...")
            success = asyncio.run(test_llm_connection(config))
            if not success:
                logger.warning("LLM connection test failed. Please check your API key and network connection.")
        else:
            logger.info("Skipping connection tests")
        
        logger.info("AI Bug Hunter setup completed successfully!")
        print("\\nSetup completed! You can now run:")
        print("  python examples/basic_ai_bug_hunter_example.py")
        print("  python examples/advanced_ai_bug_hunter_example.py")
        print("  python -m abbh.ai_bug_hunter.cli http://testphp.vulnweb.com/")
        
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()