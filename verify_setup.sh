#!/bin/bash
echo "=========================================="
echo "AI Employee Automation - Setup Verification"
echo "=========================================="
echo ""

echo "[1/5] Checking Python..."
python --version || echo "ERROR: Python not found"
echo ""

echo "[2/5] Checking project files..."
for file in main.py obsidian_automation.py test_vault.py; do
    if [ -f "$file" ]; then
        echo "  [OK] $file"
    else
        echo "  [MISSING] $file"
    fi
done
echo ""

echo "[3/5] Checking documentation..."
for file in README.md OBSIDIAN_GUIDE.md VAULT_STRUCTURE.md PROJECT_SUMMARY.md; do
    if [ -f "$file" ]; then
        echo "  [OK] $file"
    else
        echo "  [MISSING] $file"
    fi
done
echo ""

echo "[4/5] Checking vault structure..."
if [ -d "AI_Employee_Vault" ]; then
    echo "  [OK] AI_Employee_Vault exists"
    echo "  Bronze folders: $(find AI_Employee_Vault/Bronze -type d | wc -l)"
    echo "  Silver folders: $(find AI_Employee_Vault/Silver -type d | wc -l)"
    echo "  Total files: $(find AI_Employee_Vault -type f -name "*.md" | wc -l)"
else
    echo "  [MISSING] AI_Employee_Vault"
fi
echo ""

echo "[5/5] Running vault test..."
python test_vault.py
echo ""

echo "=========================================="
echo "Setup verification complete!"
echo "=========================================="
