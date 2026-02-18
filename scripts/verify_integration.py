#!/usr/bin/env python3
"""
Verification script to ensure all components properly utilize:
- Configuration system
- Logging framework
- Error handling mechanisms

This script analyzes the codebase to verify integration completeness.
"""

import ast
import os
from pathlib import Path
from typing import Dict, List, Set, Tuple


class ComponentAnalyzer:
    """Analyzes components for proper integration of core systems."""
    
    def __init__(self):
        self.components_with_config = set()
        self.components_with_logging = set()
        self.components_with_error_handling = set()
        self.all_components = set()
        
    def analyze_file(self, file_path: Path) -> Dict[str, any]:
        """Analyze a single Python file for integration patterns."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                tree = ast.parse(content)
        except Exception:
            return {}
        
        file_info = {
            'has_config': False,
            'has_logging': False,
            'has_error_handling': False,
            'classes': [],
            'methods': []
        }
        
        # Look for config usage patterns
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.module and ('config' in node.module.lower() or 'core.config' in node.module):
                    file_info['has_config'] = True
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name and ('config' in alias.name.lower() or 'logging' in alias.name.lower()):
                        if 'config' in alias.name.lower():
                            file_info['has_config'] = True
                        elif 'logging' in alias.name.lower():
                            file_info['has_logging'] = True
            elif isinstance(node, ast.Assign):
                for target in node.targets if isinstance(node.targets, list) else [node.targets]:
                    if isinstance(target, ast.Name) and isinstance(node.value, ast.Call):
                        if isinstance(node.value.func, ast.Name):
                            if 'Config' in node.value.func.id:
                                file_info['has_config'] = True
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    # Check for logging calls
                    if node.func.id in ['get_logger', 'logger', 'logging']:
                        file_info['has_logging'] = True
                    # Check for error handling patterns
                    elif node.func.id in ['init_logging', 'setup_logging']:
                        file_info['has_logging'] = True
                elif isinstance(node.func, ast.Attribute):
                    # Check for logger.method() calls
                    if isinstance(node.func.value, ast.Name) and 'logger' in node.func.value.id.lower():
                        file_info['has_logging'] = True
                    elif 'logger' in node.func.attr.lower():
                        file_info['has_logging'] = True
                    elif node.func.attr in ['error', 'warning', 'info', 'debug']:
                        # Check if it's a logger call
                        if isinstance(node.func.value, ast.Name) and 'logger' in node.func.value.id.lower():
                            file_info['has_logging'] = True
        
        # Look for try/except blocks (error handling)
        for node in ast.walk(tree):
            if isinstance(node, ast.Try):
                # Check if it's meaningful error handling (not just pass)
                has_meaningful_handling = False
                for handler in node.handlers:
                    if isinstance(handler, ast.ExceptHandler):
                        # Check if handler does more than just 'pass'
                        if len(handler.body) > 0:
                            if not (len(handler.body) == 1 and isinstance(handler.body[0], ast.Pass)):
                                has_meaningful_handling = True
                                break
                if has_meaningful_handling:
                    file_info['has_error_handling'] = True
        
        # Extract class names
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                file_info['classes'].append(node.name)
                # Check if class constructor uses config
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name == '__init__':
                        for stmt in ast.walk(item):
                            if isinstance(stmt, ast.Assign):
                                for target in stmt.targets if isinstance(stmt.targets, list) else [stmt.targets]:
                                    if isinstance(target, ast.Name) and isinstance(stmt.value, ast.Call):
                                        if isinstance(stmt.value.func, ast.Name):
                                            if 'Config' in stmt.value.func.id:
                                                file_info['has_config'] = True
                            elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                                if isinstance(stmt.value.func, ast.Attribute):
                                    if 'logger' in stmt.value.func.attr.lower() or stmt.value.func.attr in ['info', 'error', 'warning', 'debug']:
                                        file_info['has_logging'] = True
        
        return file_info
    
    def analyze_directory(self, directory: Path) -> Dict[str, any]:
        """Analyze all Python files in a directory."""
        results = {
            'files_analyzed': 0,
            'components_with_config': 0,
            'components_with_logging': 0,
            'components_with_error_handling': 0,
            'issues': []
        }
        
        for py_file in directory.rglob('*.py'):
            if 'test' not in str(py_file).lower() and 'venv' not in str(py_file).lower():
                file_info = self.analyze_file(py_file)
                
                if file_info:
                    results['files_analyzed'] += 1
                    
                    if file_info['has_config']:
                        results['components_with_config'] += 1
                        self.components_with_config.add(str(py_file))
                    
                    if file_info['has_logging']:
                        results['components_with_logging'] += 1
                        self.components_with_logging.add(str(py_file))
                    
                    if file_info['has_error_handling']:
                        results['components_with_error_handling'] += 1
                        self.components_with_error_handling.add(str(py_file))
                    
                    # Check for components missing any of the three systems
                    if not file_info['has_config'] or not file_info['has_logging'] or not file_info['has_error_handling']:
                        missing = []
                        if not file_info['has_config']:
                            missing.append('config')
                        if not file_info['has_logging']:
                            missing.append('logging')
                        if not file_info['has_error_handling']:
                            missing.append('error_handling')
                        
                        results['issues'].append({
                            'file': str(py_file),
                            'missing': missing,
                            'classes': file_info['classes']
                        })
        
        return results


def main():
    """Main verification function."""
    print("Verifying burp-auto framework integration...")
    print("=" * 60)
    
    analyzer = ComponentAnalyzer()
    project_root = Path(__file__).parent.parent
    
    # Analyze the main abbh package
    abbh_path = project_root / 'abbh'
    results = analyzer.analyze_directory(abbh_path)
    
    print(f"Files analyzed: {results['files_analyzed']}")
    print(f"Components with config: {results['components_with_config']}")
    print(f"Components with logging: {results['components_with_logging']}")
    print(f"Components with error handling: {results['components_with_error_handling']}")
    print()
    
    # Calculate completeness
    total_files = results['files_analyzed']
    if total_files > 0:
        config_pct = (results['components_with_config'] / total_files) * 100
        logging_pct = (results['components_with_logging'] / total_files) * 100
        error_pct = (results['components_with_error_handling'] / total_files) * 100
        
        print(f"Configuration system usage: {config_pct:.1f}%")
        print(f"Logging system usage: {logging_pct:.1f}%")
        print(f"Error handling usage: {error_pct:.1f}%")
        print()
        
        # Overall integration score
        avg_integration = (config_pct + logging_pct + error_pct) / 3
        print(f"Overall integration score: {avg_integration:.1f}%")
        
        if avg_integration >= 90:
            print("✅ Excellent integration coverage!")
        elif avg_integration >= 75:
            print("✅ Good integration coverage with room for improvement")
        elif avg_integration >= 50:
            print("⚠️  Moderate integration coverage - improvements needed")
        else:
            print("❌ Low integration coverage - significant improvements needed")
    
    print("\n" + "=" * 60)
    print("FILES WITH MISSING INTEGRATION:")
    print("=" * 60)
    
    issues = results['issues']
    config_missing = [issue for issue in issues if 'config' in issue['missing']]
    logging_missing = [issue for issue in issues if 'logging' in issue['missing']]
    error_handling_missing = [issue for issue in issues if 'error_handling' in issue['missing']]
    
    if config_missing:
        print(f"\nMissing Configuration System ({len(config_missing)} files):")
        for issue in config_missing[:10]:  # Show first 10
            print(f"  - {issue['file']}")
            if issue['classes']:
                print(f"    Classes: {', '.join(issue['classes'])}")
        if len(config_missing) > 10:
            print(f"  ... and {len(config_missing) - 10} more")
    
    if logging_missing:
        print(f"\nMissing Logging System ({len(logging_missing)} files):")
        for issue in logging_missing[:10]:  # Show first 10
            print(f"  - {issue['file']}")
            if issue['classes']:
                print(f"    Classes: {', '.join(issue['classes'])}")
        if len(logging_missing) > 10:
            print(f"  ... and {len(logging_missing) - 10} more")
    
    if error_handling_missing:
        print(f"\nMissing Error Handling ({len(error_handling_missing)} files):")
        for issue in error_handling_missing[:10]:  # Show first 10
            print(f"  - {issue['file']}")
            if issue['classes']:
                print(f"    Classes: {', '.join(issue['classes'])}")
        if len(error_handling_missing) > 10:
            print(f"  ... and {len(error_handling_missing) - 10} more")
    
    print("\n" + "=" * 60)
    print("INTEGRATION SUMMARY:")
    print("=" * 60)
    
    # Identify well-integrated components
    well_integrated = (
        analyzer.components_with_config 
        & analyzer.components_with_logging 
        & analyzer.components_with_error_handling
    )
    
    print(f"Well-integrated components: {len(well_integrated)}")
    
    # Show some examples of well-integrated components
    if well_integrated:
        print("\nExamples of well-integrated components:")
        for comp in list(well_integrated)[:5]:
            print(f" - {comp}")
    
    print(f"\nComponents needing attention: {len(issues)}")
    
    # Summary assessment
    if results['files_analyzed'] > 0:
        if len(issues) == 0:
            print("\n🎉 All components are properly integrated!")
        elif len(issues) < total_files * 0.1:  # Less than 10% have issues
            print("\n✅ Most components are well integrated with minor gaps.")
        elif len(issues) < total_files * 0.3:  # Less than 30% have issues
            print("\n⚠️  Most components are integrated but some need attention.")
        else:
            print("\n❌ Many components need integration improvements.")


if __name__ == "__main__":
    main()