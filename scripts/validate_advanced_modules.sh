#!/bin/bash
# Validation script for advanced ABBH enhancement modules

set -e

echo "=================================================="
echo "ABBH Advanced Modules Validation Script"
echo "=================================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Change to project directory
cd "$(dirname "$0")/.."
PROJECT_DIR=$(pwd)

echo "Project Directory: $PROJECT_DIR"
echo ""

# Step 1: Check Python version
echo "Step 1: Checking Python version..."
python3 --version
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Python 3 available${NC}"
else
    echo -e "${RED}✗ Python 3 not found${NC}"
    exit 1
fi
echo ""

# Step 2: Check virtual environment
echo "Step 2: Checking virtual environment..."
if [ -d "venv" ]; then
    echo -e "${GREEN}✓ Virtual environment exists${NC}"
    source venv/bin/activate
    echo -e "${GREEN}✓ Virtual environment activated${NC}"
else
    echo -e "${YELLOW}⚠ Virtual environment not found${NC}"
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
fi
echo ""

# Step 3: Validate module imports
echo "Step 3: Validating module imports..."
python3 << 'PYEOF'
import sys
sys.path.insert(0, '.')

modules = [
    ('abbh.classification.advanced_vulnerability_classifier', 'AdvancedVulnerabilityClassifier'),
    ('abbh.mapping.attack_surface_mapper', 'AttackSurfaceMapper'),
    ('abbh.evasion.advanced_waf_evasion', 'AdvancedWAFEvasionSystem'),
    ('abbh.mutation.advanced_mutation_engine', 'AdvancedPayloadMutationEngine')
]

all_ok = True
for module_path, class_name in modules:
    try:
        module = __import__(module_path, fromlist=[class_name])
        cls = getattr(module, class_name)
        print(f"✓ {class_name} imported successfully")
    except Exception as e:
        print(f"✗ {class_name} import failed: {e}")
        all_ok = False

if all_ok:
    print("\n✓ All modules imported successfully!")
    sys.exit(0)
else:
    print("\n✗ Some modules failed to import")
    sys.exit(1)
PYEOF

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ All module imports validated${NC}"
else
    echo -e "${RED}✗ Module import validation failed${NC}"
    exit 1
fi
echo ""

# Step 4: Check configuration file
echo "Step 4: Checking configuration file..."
if [ -f "config/default.yaml" ]; then
    echo -e "${GREEN}✓ Configuration file exists${NC}"
    
    # Check for new configuration sections
    sections=("vulnerability_classification" "attack_surface_mapping" "waf_evasion" "payload_mutation")
    for section in "${sections[@]}"; do
        if grep -q "$section:" config/default.yaml; then
            echo -e "${GREEN}  ✓ $section section found${NC}"
        else
            echo -e "${YELLOW}  ⚠ $section section not found${NC}"
        fi
    done
else
    echo -e "${RED}✗ Configuration file not found${NC}"
    exit 1
fi
echo ""

# Step 5: Check directory structure
echo "Step 5: Checking directory structure..."
dirs=("abbh/classification" "abbh/mapping" "abbh/evasion" "abbh/mutation")
for dir in "${dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo -e "${GREEN}  ✓ $dir exists${NC}"
    else
        echo -e "${RED}  ✗ $dir missing${NC}"
        exit 1
    fi
done
echo ""

# Step 6: Check documentation
echo "Step 6: Checking documentation..."
docs=("docs/ADVANCED_ENHANCEMENTS_IMPLEMENTATION.md" "docs/QUICK_START_ADVANCED_FEATURES.md" "IMPLEMENTATION_SUMMARY.md")
for doc in "${docs[@]}"; do
    if [ -f "$doc" ]; then
        echo -e "${GREEN}  ✓ $doc exists${NC}"
    else
        echo -e "${YELLOW}  ⚠ $doc not found${NC}"
    fi
done
echo ""

# Step 7: Run basic functionality test
echo "Step 7: Running basic functionality tests..."
python3 << 'PYEOF'
import sys
import asyncio
sys.path.insert(0, '.')

async def test_basic_functionality():
    """Test basic module functionality"""
    
    # Test 1: Vulnerability Classifier
    try:
        from abbh.classification.advanced_vulnerability_classifier import AdvancedVulnerabilityClassifier
        config = {'vulnerability_classification': {'enabled': True, 'cpu_only': True}}
        classifier = AdvancedVulnerabilityClassifier(config)
        
        evidence = {'type': 'sqli', 'confidence': 0.8}
        result = await classifier.classify_vulnerability(evidence, {})
        
        assert result.vulnerability_type == 'sqli'
        assert result.severity in ['critical', 'high', 'medium', 'low']
        print("✓ Vulnerability Classifier functional test passed")
    except Exception as e:
        print(f"✗ Vulnerability Classifier test failed: {e}")
        return False
    
    # Test 2: Attack Surface Mapper
    try:
        from abbh.mapping.attack_surface_mapper import AttackSurfaceMapper
        config = {'attack_surface_mapping': {'enabled': True}}
        mapper = AttackSurfaceMapper(config)
        
        assets = [{'url': 'https://example.com/test', 'type': 'endpoint', 'has_parameters': True}]
        result = await mapper.map_attack_surface('https://example.com', assets)
        
        assert 'total_nodes' in result
        print("✓ Attack Surface Mapper functional test passed")
    except Exception as e:
        print(f"✗ Attack Surface Mapper test failed: {e}")
        return False
    
    # Test 3: WAF Evasion
    try:
        from abbh.evasion.advanced_waf_evasion import AdvancedWAFEvasionSystem
        config = {'waf_evasion': {'enabled': True}}
        evasion = AdvancedWAFEvasionSystem(config)
        
        variants = await evasion.evade_waf("' OR 1=1 --", {'url': 'https://example.com', 'headers': {}}, {})
        
        assert len(variants) > 0
        print("✓ WAF Evasion functional test passed")
    except Exception as e:
        print(f"✗ WAF Evasion test failed: {e}")
        return False
    
    # Test 4: Mutation Engine
    try:
        from abbh.mutation.advanced_mutation_engine import AdvancedPayloadMutationEngine
        config = {'payload_mutation': {'enabled': True}}
        engine = AdvancedPayloadMutationEngine(config)
        
        mutations = await engine.mutate_payload("' OR 1=1 --", {'payload_type': 'sqli'}, {})
        
        assert len(mutations) > 0
        print("✓ Mutation Engine functional test passed")
    except Exception as e:
        print(f"✗ Mutation Engine test failed: {e}")
        return False
    
    return True

# Run async tests
result = asyncio.run(test_basic_functionality())
sys.exit(0 if result else 1)
PYEOF

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ All functional tests passed${NC}"
else
    echo -e "${RED}✗ Some functional tests failed${NC}"
    exit 1
fi
echo ""

# Summary
echo "=================================================="
echo -e "${GREEN}✓ VALIDATION COMPLETE${NC}"
echo "=================================================="
echo ""
echo "All advanced modules are properly installed and functional!"
echo ""
echo "Next steps:"
echo "  1. Run autonomous hunt: python -m abbh.cli.hunt https://target.example.com"
echo "  2. Check logs: tail -f logs/abbh.log"
echo "  3. Review documentation: docs/QUICK_START_ADVANCED_FEATURES.md"
echo ""
echo "Advanced features enabled:"
echo "  • Advanced Vulnerability Classifier"
echo "  • Attack Surface Mapper"
echo "  • WAF Evasion System"
echo "  • Payload Mutation Engine"
echo ""
