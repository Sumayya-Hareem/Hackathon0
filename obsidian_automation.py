"""
Enhanced Obsidian Vault Automation Script
Manages AI_Employee_Vault with Bronze and Silver tier workflows
"""

import os
import shutil
from datetime import datetime
from pathlib import Path


class ObsidianVaultManager:
    """Manages Obsidian Vault operations and automation"""

    def __init__(self, vault_path="AI_Employee_Vault"):
        self.vault_path = Path(vault_path)

        # Bronze tier folders
        self.inbox = self.vault_path / "Bronze" / "Inbox"
        self.needs_action = self.vault_path / "Bronze" / "Needs_Action"
        self.done = self.vault_path / "Bronze" / "Done"

        # Silver tier folders
        self.pending_approval = self.vault_path / "Silver" / "Pending_Approval"
        self.approved = self.vault_path / "Silver" / "Approved"
        self.rejected = self.vault_path / "Silver" / "Rejected"
        self.plans = self.vault_path / "Silver" / "Plans"
        self.schedulers = self.vault_path / "Silver" / "Schedulers"
        self.mcp_servers = self.vault_path / "Silver" / "MCP_Servers"
        self.watchers = self.vault_path / "Silver" / "Watchers"

        self.dashboard = self.vault_path / "Dashboard.md"

    def create_vault_structure(self):
        """Create complete vault structure with Bronze and Silver tiers"""
        folders = [
            # Bronze tier
            self.inbox,
            self.needs_action,
            self.done,
            # Silver tier
            self.pending_approval,
            self.approved,
            self.rejected,
            self.plans,
            self.schedulers,
            self.mcp_servers,
            self.watchers
        ]

        for folder in folders:
            folder.mkdir(parents=True, exist_ok=True)
            print(f"[OK] Created: {folder}")

    def create_note(self, folder, title, content, tags=None):
        """Create a new note in specified folder"""
        timestamp = datetime.now().strftime("%Y-%m-%d")
        filename = f"{timestamp}_{title.replace(' ', '_')}.md"
        filepath = folder / filename

        note_content = f"# {title}\n\n"
        note_content += f"**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"

        if tags:
            note_content += f"**Tags:** {', '.join(tags)}\n"

        note_content += f"\n---\n\n{content}\n"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(note_content)

        print(f"[OK] Created note: {filename}")
        return filepath

    def move_note(self, source_path, destination_folder):
        """Move note between folders"""
        source = Path(source_path)
        if not source.exists():
            print(f"[ERROR] File not found: {source}")
            return False

        destination = destination_folder / source.name
        shutil.move(str(source), str(destination))
        print(f"[OK] Moved: {source.name} -> {destination_folder.name}")
        return True

    def list_notes(self, folder):
        """List all notes in a folder"""
        folder_path = Path(folder)
        notes = list(folder_path.glob("*.md"))
        notes = [n for n in notes if n.name != "README.md"]
        return sorted(notes, key=lambda x: x.stat().st_mtime, reverse=True)

    def get_vault_stats(self):
        """Get statistics about vault contents"""
        stats = {
            # Bronze tier
            "inbox": len(self.list_notes(self.inbox)),
            "needs_action": len(self.list_notes(self.needs_action)),
            "done": len(self.list_notes(self.done)),
            # Silver tier
            "pending_approval": len(self.list_notes(self.pending_approval)),
            "approved": len(self.list_notes(self.approved)),
            "rejected": len(self.list_notes(self.rejected)),
            "plans": len(self.list_notes(self.plans)),
            "schedulers": len(self.list_notes(self.schedulers)),
            "mcp_servers": len(self.list_notes(self.mcp_servers)),
            "watchers": len(self.list_notes(self.watchers)),
        }
        stats["bronze_total"] = stats["inbox"] + stats["needs_action"] + stats["done"]
        stats["silver_total"] = (stats["pending_approval"] + stats["approved"] +
                                stats["rejected"] + stats["plans"] + stats["schedulers"] +
                                stats["mcp_servers"] + stats["watchers"])
        stats["total"] = stats["bronze_total"] + stats["silver_total"]
        return stats

    def update_dashboard(self):
        """Update dashboard with current statistics"""
        stats = self.get_vault_stats()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

        dashboard_content = f"""# AI Employee Dashboard

**Last Updated:** {timestamp}

## Quick Links

- [[Company_Handbook|Company Handbook]]

### Bronze Tier (Operational)
- [[Bronze/Inbox/|Inbox]] ({stats['inbox']})
- [[Bronze/Needs_Action/|Needs Action]] ({stats['needs_action']})
- [[Bronze/Done/|Done]] ({stats['done']})

### Silver Tier (Strategic)
- [[Silver/Pending_Approval/|Pending Approval]] ({stats['pending_approval']})
- [[Silver/Approved/|Approved]] ({stats['approved']})
- [[Silver/Rejected/|Rejected]] ({stats['rejected']})
- [[Silver/Plans/|Plans]] ({stats['plans']})
- [[Silver/Schedulers/|Schedulers]] ({stats['schedulers']})
- [[Silver/MCP_Servers/|MCP Servers]] ({stats['mcp_servers']})
- [[Silver/Watchers/|Watchers]] ({stats['watchers']})

---

## Metrics Overview

### Bronze Tier (Daily Operations)
| Category | Count |
|----------|-------|
| Inbox Items | {stats['inbox']} |
| Needs Action | {stats['needs_action']} |
| Completed | {stats['done']} |
| **Bronze Total** | **{stats['bronze_total']}** |

### Silver Tier (Strategic Management)
| Category | Count |
|----------|-------|
| Pending Approval | {stats['pending_approval']} |
| Approved | {stats['approved']} |
| Rejected | {stats['rejected']} |
| Plans | {stats['plans']} |
| Schedulers | {stats['schedulers']} |
| MCP Servers | {stats['mcp_servers']} |
| Watchers | {stats['watchers']} |
| **Silver Total** | **{stats['silver_total']}** |

**Grand Total:** {stats['total']} items

---

## Recent Activity

"""

        # Add recent notes from Bronze tier
        dashboard_content += "\n### Bronze Tier\n"
        for folder_name, folder_path in [
            ("Inbox", self.inbox),
            ("Needs Action", self.needs_action),
            ("Done", self.done)
        ]:
            notes = self.list_notes(folder_path)[:3]
            if notes:
                dashboard_content += f"\n**{folder_name}:**\n"
                for note in notes:
                    dashboard_content += f"- [[Bronze/{folder_name.replace(' ', '_')}/{note.name}|{note.stem}]]\n"

        # Add recent notes from Silver tier
        dashboard_content += "\n### Silver Tier\n"
        for folder_name, folder_path in [
            ("Pending Approval", self.pending_approval),
            ("Approved", self.approved),
            ("Plans", self.plans)
        ]:
            notes = self.list_notes(folder_path)[:2]
            if notes:
                dashboard_content += f"\n**{folder_name}:**\n"
                for note in notes:
                    dashboard_content += f"- [[Silver/{folder_name.replace(' ', '_')}/{note.name}|{note.stem}]]\n"

        dashboard_content += """
---

## Workflow Guide

### Bronze Tier (Operational)
```
Inbox → Needs_Action → Done
```
Daily tasks and immediate actions

### Silver Tier (Strategic)
```
Plans → Pending_Approval → Approved → Implementation
                        ↓
                    Rejected
```
Strategic initiatives and automation setup

---

*Dashboard auto-generated by AI Employee System*
"""

        with open(self.dashboard, 'w', encoding='utf-8') as f:
            f.write(dashboard_content)

        print(f"[OK] Dashboard updated at {timestamp}")

    def process_inbox(self):
        """Interactive inbox processing"""
        notes = self.list_notes(self.inbox)

        if not notes:
            print("Inbox is empty!")
            return

        print(f"\nProcessing {len(notes)} inbox items...\n")

        for note in notes:
            print(f"\n{note.name}")
            print("Options: [a]ction, [d]one, [p]ending approval, [s]kip, [q]uit")
            choice = input("Choose: ").lower()

            if choice == 'a':
                self.move_note(note, self.needs_action)
            elif choice == 'd':
                self.move_note(note, self.done)
            elif choice == 'p':
                self.move_note(note, self.pending_approval)
            elif choice == 'q':
                break

        self.update_dashboard()

    def list_all_folders(self):
        """List all folders in the vault"""
        print("\n=== AI Employee Vault Structure ===\n")
        print("BRONZE TIER (Operational):")
        print("  - Bronze/Inbox")
        print("  - Bronze/Needs_Action")
        print("  - Bronze/Done")
        print("\nSILVER TIER (Strategic):")
        print("  - Silver/Pending_Approval")
        print("  - Silver/Approved")
        print("  - Silver/Rejected")
        print("  - Silver/Plans")
        print("  - Silver/Schedulers")
        print("  - Silver/MCP_Servers")
        print("  - Silver/Watchers")
        print("\n===================================")


def main():
    """Main automation workflow"""
    print("=" * 60)
    print("Obsidian Vault Automation - AI Employee System")
    print("Bronze + Silver Tier Management")
    print("=" * 60)

    vault = ObsidianVaultManager()

    while True:
        print("\nMenu:")
        print("1. Create vault structure")
        print("2. Create new note in Inbox")
        print("3. Process inbox items")
        print("4. Move note between folders")
        print("5. View vault statistics")
        print("6. Update dashboard")
        print("7. List notes in folder")
        print("8. List all vault folders")
        print("0. Exit")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            vault.create_vault_structure()

        elif choice == "2":
            title = input("Note title: ")
            content = input("Note content: ")
            tags_input = input("Tags (comma-separated, optional): ")
            tags = [t.strip() for t in tags_input.split(",")] if tags_input else None
            vault.create_note(vault.inbox, title, content, tags)

        elif choice == "3":
            vault.process_inbox()

        elif choice == "4":
            source = input("Source file path: ")
            print("\nDestination folders:")
            print("Bronze: [1] Inbox, [2] Needs Action, [3] Done")
            print("Silver: [4] Pending Approval, [5] Approved, [6] Rejected")
            print("        [7] Plans, [8] Schedulers, [9] MCP Servers, [10] Watchers")
            dest_choice = input("Choose: ")
            dest_map = {
                "1": vault.inbox, "2": vault.needs_action, "3": vault.done,
                "4": vault.pending_approval, "5": vault.approved, "6": vault.rejected,
                "7": vault.plans, "8": vault.schedulers, "9": vault.mcp_servers,
                "10": vault.watchers
            }
            if dest_choice in dest_map:
                vault.move_note(source, dest_map[dest_choice])

        elif choice == "5":
            stats = vault.get_vault_stats()
            print("\nVault Statistics:")
            print("\nBronze Tier:")
            print(f"  Inbox: {stats['inbox']}")
            print(f"  Needs Action: {stats['needs_action']}")
            print(f"  Done: {stats['done']}")
            print(f"  Bronze Total: {stats['bronze_total']}")
            print("\nSilver Tier:")
            print(f"  Pending Approval: {stats['pending_approval']}")
            print(f"  Approved: {stats['approved']}")
            print(f"  Rejected: {stats['rejected']}")
            print(f"  Plans: {stats['plans']}")
            print(f"  Schedulers: {stats['schedulers']}")
            print(f"  MCP Servers: {stats['mcp_servers']}")
            print(f"  Watchers: {stats['watchers']}")
            print(f"  Silver Total: {stats['silver_total']}")
            print(f"\nGrand Total: {stats['total']}")

        elif choice == "6":
            vault.update_dashboard()

        elif choice == "7":
            print("\nBronze: [1] Inbox, [2] Needs Action, [3] Done")
            print("Silver: [4] Pending Approval, [5] Approved, [6] Rejected")
            print("        [7] Plans, [8] Schedulers, [9] MCP Servers, [10] Watchers")
            folder_choice = input("Choose: ")
            folder_map = {
                "1": vault.inbox, "2": vault.needs_action, "3": vault.done,
                "4": vault.pending_approval, "5": vault.approved, "6": vault.rejected,
                "7": vault.plans, "8": vault.schedulers, "9": vault.mcp_servers,
                "10": vault.watchers
            }
            if folder_choice in folder_map:
                notes = vault.list_notes(folder_map[folder_choice])
                print(f"\nNotes ({len(notes)}):")
                for note in notes:
                    print(f"  - {note.name}")

        elif choice == "8":
            vault.list_all_folders()

        elif choice == "0":
            print("\nGoodbye!")
            break

        else:
            print("Invalid option!")


if __name__ == "__main__":
    main()
