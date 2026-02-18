#!/usr/bin/env python3
"""
Initialize Advanced Features for ABBH
This script sets up the database, creates model directories, and validates configuration.
"""

import asyncio
import logging
import sys
from pathlib import Path
import yaml

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from abbh.persistence.database import DatabaseManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def initialize_database(config):
    """Initialize database schema"""
    logger.info("Initializing database...")
    
    db_manager = DatabaseManager(config)
    await db_manager.initialize()
    
    # Get statistics
    stats = await db_manager.get_statistics()
    logger.info(f"Database initialized. Statistics: {stats}")
    
    return db_manager


def create_model_directories():
    """Create directories for ML models"""
    logger.info("Creating model directories...")
    
    model_dir = Path(__file__).parent.parent / 'models'
    model_dir.mkdir(exist_ok=True)
    
    # Create subdirectories
    subdirs = [
        'cnn_vuln_classifier',
        'lstm_vuln_classifier',
        'mutation_generator',
        'crypto_vuln_detector',
        'memory_corruption_detector',
        'transition_predictor'
    ]
    
    for subdir in subdirs:
        (model_dir / subdir).mkdir(exist_ok=True)
    
    logger.info(f"Model directories created at {model_dir}")
    
    # Create placeholder README
    readme_path = model_dir / 'README.md'
    if not readme_path.exists():
        readme_path.write_text("""# ABBH ML Models

This directory contains trained ML models for advanced features.

## Available Models

1. **cnn_vuln_classifier**: CNN-based vulnerability classifier
2. **lstm_vuln_classifier**: LSTM sequence classifier
3. **mutation_generator**: ML-guided payload mutation generator
4. **crypto_vuln_detector**: Cryptographic vulnerability detector
5. **memory_corruption_detector**: Memory corruption pattern detector
6. **transition_predictor**: Protocol state transition predictor

## Training

To train models, use the scripts in `scripts/train_models/`.
Pre-trained models will be available for download separately.

## Model Format

Models are saved in PyTorch format (.pt files) or scikit-learn pickle format.
""")
    
    return model_dir


def create_template_directories():
    """Create directories for report templates"""
    logger.info("Creating template directories...")
    
    template_dir = Path(__file__).parent.parent / 'templates'
    template_dir.mkdir(exist_ok=True)
    
    # Create HTML template
    html_template = template_dir / 'report.html'
    if not html_template.exists():
        html_template.write_text("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>ABBH Security Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        h1 { color: #333; }
        .vulnerability { border: 1px solid #ddd; padding: 15px; margin: 10px 0; }
        .critical { border-left: 5px solid #d32f2f; }
        .high { border-left: 5px solid #f57c00; }
        .medium { border-left: 5px solid #fbc02d; }
        .low { border-left: 5px solid #388e3c; }
    </style>
</head>
<body>
    <h1>Security Assessment Report</h1>
    <p><strong>Target:</strong> {{ target }}</p>
    <p><strong>Date:</strong> {{ date }}</p>
    
    <h2>Executive Summary</h2>
    <p>{{ executive_summary }}</p>
    
    <h2>Findings</h2>
    {% for vuln in vulnerabilities %}
    <div class="vulnerability {{ vuln.severity }}">
        <h3>{{ vuln.type }} - {{ vuln.severity }}</h3>
        <p><strong>URL:</strong> {{ vuln.url }}</p>
        <p><strong>Confidence:</strong> {{ vuln.confidence }}%</p>
        <p>{{ vuln.description }}</p>
    </div>
    {% endfor %}
</body>
</html>
""")
    
    # Create Markdown template
    md_template = template_dir / 'report.md'
    if not md_template.exists():
        md_template.write_text("""# Security Assessment Report

**Target:** {{ target }}
**Date:** {{ date }}

## Executive Summary

{{ executive_summary }}

## Findings

{% for vuln in vulnerabilities %}
### {{ vuln.type }} - {{ vuln.severity }}

- **URL:** {{ vuln.url }}
- **Confidence:** {{ vuln.confidence }}%
- **CWE:** {{ vuln.cwe_ids | join(', ') }}
- **CVSS:** {{ vuln.cvss_score }}

{{ vuln.description }}

**Remediation:**
{% for remedy in vuln.remediation %}
- {{ remedy }}
{% endfor %}

---
{% endfor %}
""")
    
    logger.info(f"Template directories created at {template_dir}")
    
    return template_dir


def validate_configuration(config):
    """Validate configuration for advanced features"""
    logger.info("Validating configuration...")
    
    issues = []
    
    # Check hardware configuration
    if 'hardware' not in config:
        issues.append("Missing 'hardware' section in configuration")
    
    # Check persistence configuration
    if 'persistence' not in config:
        issues.append("Missing 'persistence' section in configuration")
    elif config.get('persistence', {}).get('enabled'):
        db_path = config.get('persistence', {}).get('sqlite', {}).get('path')
        if not db_path:
            issues.append("Persistence enabled but database path not specified")
    
    # Check ML feature configurations
    ml_features = [
        'vulnerability_classification',
        'attack_surface_mapping',
        'payload_mutation'
    ]
    
    for feature in ml_features:
        if feature not in config:
            issues.append(f"Missing '{feature}' configuration")
    
    if issues:
        logger.warning("Configuration issues found:")
        for issue in issues:
            logger.warning(f"  - {issue}")
        return False
    
    logger.info("Configuration validated successfully")
    return True


def check_dependencies():
    """Check if required dependencies are installed"""
    logger.info("Checking dependencies...")
    
    dependencies = {
        'torch': 'PyTorch (for ML models)',
        'sklearn': 'scikit-learn (for ML algorithms)',
        'numpy': 'NumPy (for numerical operations)',
        'aiosqlite': 'aiosqlite (for async database)',
    }
    
    missing = []
    optional_missing = []
    
    for module, description in dependencies.items():
        try:
            __import__(module)
            logger.info(f"✓ {description}")
        except ImportError:
            if module in ['torch', 'sklearn']:
                optional_missing.append(f"{description} (optional for ML features)")
            else:
                missing.append(description)
    
    if missing:
        logger.error("Missing required dependencies:")
        for dep in missing:
            logger.error(f"  - {dep}")
        return False
    
    if optional_missing:
        logger.warning("Missing optional dependencies:")
        for dep in optional_missing:
            logger.warning(f"  - {dep}")
        logger.warning("Some ML features may be disabled")
    
    logger.info("All required dependencies are installed")
    return True


def display_summary():
    """Display summary and next steps"""
    logger.info("""
================================================================================
ABBH Advanced Features Initialization Complete!
================================================================================

Next Steps:
1. Review the configuration in config/default.yaml
2. Train or download ML models (see models/README.md)
3. If using distributed fuzzing, start Redis: redis-server
4. Run ABBH with advanced features enabled

Testing:
  pytest tests/enhanced/ -v

Running:
  python main.py hunt <target>

Documentation:
  See docs/ADVANCED_ENHANCEMENTS_IMPLEMENTATION_GUIDE.md

================================================================================
""")


async def main():
    """Main initialization function"""
    logger.info("Starting ABBH Advanced Features Initialization...")
    
    # Load configuration
    config_path = Path(__file__).parent.parent / 'config' / 'default.yaml'
    
    if not config_path.exists():
        logger.error(f"Configuration file not found: {config_path}")
        return 1
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Check dependencies
    if not check_dependencies():
        logger.error("Dependency check failed")
        return 1
    
    # Validate configuration
    if not validate_configuration(config):
        logger.warning("Configuration validation failed, but continuing...")
    
    # Initialize database
    try:
        db_manager = await initialize_database(config)
        logger.info("Database initialization successful")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return 1
    
    # Create model directories
    try:
        model_dir = create_model_directories()
        logger.info(f"Model directories created: {model_dir}")
    except Exception as e:
        logger.error(f"Failed to create model directories: {e}")
        return 1
    
    # Create template directories
    try:
        template_dir = create_template_directories()
        logger.info(f"Template directories created: {template_dir}")
    except Exception as e:
        logger.error(f"Failed to create template directories: {e}")
        return 1
    
    # Display summary
    display_summary()
    
    return 0


if __name__ == '__main__':
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
