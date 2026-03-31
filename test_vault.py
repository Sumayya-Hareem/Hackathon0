"""
Quick test script to verify Obsidian Vault automation
"""

from obsidian_automation import ObsidianVaultManager

def test_vault():
    print("Testing Obsidian Vault Manager...")
    print("=" * 50)

    # Initialize
    vault = ObsidianVaultManager()

    # Get statistics
    stats = vault.get_vault_stats()

    print("\n[TEST] Vault Statistics:")
    print(f"  Bronze Total: {stats['bronze_total']}")
    print(f"  Silver Total: {stats['silver_total']}")
    print(f"  Grand Total: {stats['total']}")

    # List folders
    print("\n[TEST] Folder Structure:")
    vault.list_all_folders()

    # Update dashboard
    print("\n[TEST] Updating dashboard...")
    vault.update_dashboard()

    print("\n[SUCCESS] All tests passed!")
    print("=" * 50)

if __name__ == "__main__":
    test_vault()
