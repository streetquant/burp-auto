#!/usr/bin/env python3
"""
Setup script for the Burp Auto Framework Enhanced Edition.

This script helps users set up the enhanced system by:
- Installing required dependencies
- Setting up configuration files
- Initializing databases
- Downloading ML models
- Setting up browser automation
"""
import os
import sys
import subprocess
import argparse
import shutil
from pathlib import Path
import yaml
import json
import requests
from typing import Optional, Dict, Any


class EnhancedSetup:
    """Setup manager for the enhanced Burp Auto Framework."""
    
    def __init__(self, project_root: Optional[str] = None):
        self.project_root = Path(project_root) if project_root else Path.cwd()
        self.config_dir = self.project_root / "config"
        self.models_dir = self.project_root / "models"
        self.data_dir = self.project_root / "data"
        self.logs_dir = self.project_root / "logs"
        self.output_dir = self.project_root / "output"
        self.templates_dir = self.project_root / "templates"
        
        # Create required directories
        self._create_directories()
    
    def _create_directories(self):
        """Create all required directories."""
        directories = [
            self.config_dir,
            self.models_dir,
            self.data_dir,
            self.logs_dir,
            self.output_dir,
            self.templates_dir
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"Created directory: {directory}")
    
    def install_dependencies(self, upgrade: bool = False) -> bool:
        """Install required dependencies."""
        try:
            print("Installing Python dependencies...")
            
            # Install core dependencies
            cmd = [sys.executable, "-m", "pip", "install"]
            if upgrade:
                cmd.append("--upgrade")
            
            cmd.extend(["-r", str(self.project_root / "requirements-enhanced.txt")])
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"Error installing dependencies: {result.stderr}")
                return False
            
            print("Dependencies installed successfully!")
            return True
            
        except Exception as e:
            print(f"Error installing dependencies: {str(e)}")
            return False
    
    def setup_playwright(self) -> bool:
        """Set up Playwright for browser automation."""
        try:
            print("Setting up Playwright browsers...")
            
            # Install Playwright browsers
            cmd = [sys.executable, "-m", "playwright", "install-deps"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Warning: Could not install Playwright system dependencies: {result.stderr}")
            
            # Install browsers
            cmd = [sys.executable, "-m", "playwright", "install", "chromium", "firefox", "webkit"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Warning: Could not install Playwright browsers: {result.stderr}")
                return False
            
            print("Playwright setup completed successfully!")
            return True
            
        except Exception as e:
            print(f"Error setting up Playwright: {str(e)}")
            return False
    
    def setup_configuration(self, config_template: Optional[str] = None) -> bool:
        """Set up configuration files."""
        try:
            print("Setting up configuration files...")
            
            # Copy enhanced default configuration
            enhanced_config_src = self.project_root / "config" / "enhanced_default.yaml"
            enhanced_config_dst = self.config_dir / "default.yaml"
            
            if enhanced_config_src.exists():
                shutil.copy2(enhanced_config_src, enhanced_config_dst)
                print(f"Copied enhanced configuration to {enhanced_config_dst}")
            else:
                print("Warning: Enhanced configuration template not found")
                return False
            
            # Create environment file
            env_file = self.project_root / ".env"
            if not env_file.exists():
                with open(env_file, "w") as f:
                    f.write("# Environment variables for Burp Auto Framework\n")
                    f.write("GEMINI_API_KEY=\n")
                    f.write("OPENAI_API_KEY=\n")
                    f.write("REDIS_URL=redis://localhost:6379/0\n")
                    f.write("DATABASE_URL=postgresql://abbh:abbh@localhost:5432/abbh\n")
                print(f"Created environment file: {env_file}")
            
            print("Configuration setup completed successfully!")
            return True
            
        except Exception as e:
            print(f"Error setting up configuration: {str(e)}")
            return False
    
    def download_sample_data(self) -> bool:
        """Download sample data for testing."""
        try:
            print("Downloading sample data...")
            
            # Create sample CVE data
            sample_cves = [
                {
                    "id": "CVE-2023-12345",
                    "description": "Sample SQL Injection vulnerability",
                    "severity": "HIGH",
                    "cvss_score": 7.5
                },
                {
                    "id": "CVE-2023-12346",
                    "description": "Sample Cross-Site Scripting vulnerability",
                    "severity": "MEDIUM",
                    "cvss_score": 6.1
                }
            ]
            
            cve_file = self.data_dir / "sample_cves.jsonl"
            with open(cve_file, "w") as f:
                for cve in sample_cves:
                    f.write(json.dumps(cve) + "\n")
            
            print(f"Sample CVE data saved to {cve_file}")
            
            # Create sample vulnerability data
            sample_vulns = [
                {
                    "type": "SQL_INJECTION",
                    "url": "http://example.com/login",
                    "parameter": "username",
                    "severity": "HIGH",
                    "confidence": "HIGH"
                },
                {
                    "type": "CROSS_SITE_SCRIPTING",
                    "url": "http://example.com/search",
                    "parameter": "q",
                    "severity": "MEDIUM",
                    "confidence": "MEDIUM"
                }
            ]
            
            vuln_file = self.data_dir / "sample_vulnerabilities.jsonl"
            with open(vuln_file, "w") as f:
                for vuln in sample_vulns:
                    f.write(json.dumps(vuln) + "\n")
            
            print(f"Sample vulnerability data saved to {vuln_file}")
            
            print("Sample data download completed successfully!")
            return True
            
        except Exception as e:
            print(f"Error downloading sample data: {str(e)}")
            return False
    
    def initialize_database(self) -> bool:
        """Initialize the database."""
        try:
            print("Initializing database...")
            
            # This would typically involve:
            # 1. Checking if database connection works
            # 2. Creating tables if they don't exist
            # 3. Loading initial data
            
            # For now, we'll just create a placeholder
            db_init_file = self.data_dir / "database_initialized"
            with open(db_init_file, "w") as f:
                f.write("Database initialization placeholder\n")
                f.write("In a real implementation, this would initialize the actual database\n")
            
            print(f"Database initialization placeholder created at {db_init_file}")
            print("Note: Actual database setup requires PostgreSQL and proper configuration")
            
            return True
            
        except Exception as e:
            print(f"Error initializing database: {str(e)}")
            return False
    
    def setup_models(self) -> bool:
        """Set up ML models."""
        try:
            print("Setting up ML models...")
            
            # Create placeholder model files
            model_files = [
                "cnn_vuln_classifier.pt",
                "lstm_vuln_classifier.pt",
                "mutation_generator.pt",
                "transition_predictor.pt",
                "memory_corruption_detector.pt",
                "crypto_vuln_detector.pt"
            ]
            
            for model_file in model_files:
                model_path = self.models_dir / model_file
                if not model_path.exists():
                    with open(model_path, "w") as f:
                        f.write(f"# Placeholder for {model_file}\n")
                        f.write("# In a real implementation, this would be a trained ML model\n")
                    print(f"Created placeholder model: {model_path}")
            
            print("ML model setup completed successfully!")
            print("Note: Actual models need to be trained separately or downloaded")
            
            return True
            
        except Exception as e:
            print(f"Error setting up ML models: {str(e)}")
            return False
    
    def create_report_templates(self) -> bool:
        """Create report templates."""
        try:
            print("Creating report templates...")
            
            # Create HTML report template
            html_template = """<!DOCTYPE html>
<html>
<head>
    <title>Security Assessment Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .header { background-color: #f0f0f0; padding: 20px; border-radius: 5px; }
        .section { margin: 20px 0; }
        .finding { border: 1px solid #eee; margin: 10px 0; padding: 15px; }
        .severity-high { background-color: #ffebee; }
        .severity-medium { background-color: #fff3e0; }
        .severity-low { background-color: #e8f5e8; }
    </style>
</head>
<body>
    <div class="header">
        <h1>{{ report_title }}</h1>
        <h2>{{ report_subtitle }}</h2>
        <p>Generated at: {{ generated_at }}</p>
    </div>
    
    <div class="section">
        <h2>Executive Summary</h2>
        <p>{{ executive_summary }}</p>
    </div>
    
    <div class="section">
        <h2>Findings</h2>
        {% for finding in findings %}
        <div class="finding severity-{{ finding.severity|lower }}">
            <h3>{{ finding.title }}</h3>
            <p><strong>Severity:</strong> {{ finding.severity }}</p>
            <p><strong>URL:</strong> {{ finding.url }}</p>
            <p><strong>Description:</strong> {{ finding.description }}</p>
        </div>
        {% endfor %}
    </div>
</body>
</html>"""
            
            html_template_path = self.templates_dir / "report.html"
            with open(html_template_path, "w") as f:
                f.write(html_template)
            
            print(f"Created HTML report template: {html_template_path}")
            
            # Create Markdown report template
            md_template = """# {{ report_title }}

## Executive Summary

{{ executive_summary }}

## Findings

{% for finding in findings %}
### {{ finding.title }}

- **Severity**: {{ finding.severity }}
- **URL**: {{ finding.url }}
- **Description**: {{ finding.description }}

{% endfor %}"""
            
            md_template_path = self.templates_dir / "report.md"
            with open(md_template_path, "w") as f:
                f.write(md_template)
            
            print(f"Created Markdown report template: {md_template_path}")
            
            print("Report templates created successfully!")
            return True
            
        except Exception as e:
            print(f"Error creating report templates: {str(e)}")
            return False
    
    def run_full_setup(self, skip_browser_setup: bool = False) -> bool:
        """Run the full setup process."""
        print("=" * 60)
        print("Burp Auto Framework Enhanced Edition - Full Setup")
        print("=" * 60)
        
        steps = [
            ("Installing dependencies", self.install_dependencies),
            ("Setting up configuration", self.setup_configuration),
            ("Setting up Playwright", self.setup_playwright),
            ("Downloading sample data", self.download_sample_data),
            ("Initializing database", self.initialize_database),
            ("Setting up ML models", self.setup_models),
            ("Creating report templates", self.create_report_templates)
        ]
        
        success_count = 0
        for step_name, step_func in steps:
            if step_name == "Setting up Playwright" and skip_browser_setup:
                print(f"Skipping {step_name}...")
                continue
                
            print(f"\n[{success_count + 1}/{len(steps)}] {step_name}...")
            
            try:
                if step_func():
                    success_count += 1
                    print(f"✓ {step_name} completed successfully")
                else:
                    print(f"✗ {step_name} failed")
            except Exception as e:
                print(f"✗ {step_name} failed with error: {str(e)}")
        
        print("\n" + "=" * 60)
        print(f"Setup completed: {success_count}/{len(steps)} steps successful")
        print("=" * 60)
        
        if success_count == len(steps):
            print("\n🎉 Setup completed successfully!")
            print("\nNext steps:")
            print("1. Configure your API keys in the .env file")
            print("2. Set up your database (if using PostgreSQL)")
            print("3. Train or download ML models (if needed)")
            print("4. Run a test scan: python main.py scan http://testphp.vulnweb.com/")
            return True
        else:
            print("\n⚠️  Setup completed with some issues.")
            print("Please check the output above for details.")
            return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Setup script for Burp Auto Framework Enhanced Edition")
    parser.add_argument("--project-root", help="Project root directory")
    parser.add_argument("--skip-browser-setup", action="store_true", help="Skip browser automation setup")
    parser.add_argument("--config-only", action="store_true", help="Setup configuration only")
    parser.add_argument("--upgrade", action="store_true", help="Upgrade existing dependencies")
    
    args = parser.parse_args()
    
    # Create setup manager
    setup = EnhancedSetup(args.project_root)
    
    if args.config_only:
        # Setup configuration only
        success = setup.setup_configuration()
        if success:
            print("Configuration setup completed successfully!")
        else:
            print("Configuration setup failed!")
        return 0 if success else 1
    
    # Run full setup
    success = setup.run_full_setup(args.skip_browser_setup)
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)