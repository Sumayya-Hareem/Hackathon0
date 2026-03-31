"""
AI Employee - LinkedIn Post Generator
Creates professional LinkedIn posts from vault activity
"""

from datetime import datetime
from pathlib import Path
from obsidian_automation import ObsidianVaultManager


class LinkedInPostGenerator:
    """Generates LinkedIn posts from vault activity"""

    def __init__(self):
        self.vault = ObsidianVaultManager()

    def generate_weekly_summary(self):
        """Generate weekly accomplishment post"""
        stats = self.vault.get_vault_stats()
        done_files = self.vault.list_notes(self.vault.done)[:5]

        post = f"""Weekly Productivity Update

This week's accomplishments powered by AI automation:

[COMPLETED] Tasks: {stats['done']}
[ACTIVE] Projects: {stats['needs_action']}
[TOTAL] Items Managed: {stats['total']}

Key Highlights:
"""

        if done_files:
            for i, file in enumerate(done_files, 1):
                # Clean up filename for display
                title = file.stem.replace('2026-03-31_', '').replace('_', ' ')
                post += f"\n{i}. {title}"
        else:
            post += "\n• Focused on strategic planning and optimization"

        post += """

Leveraging AI and automation to stay productive and focused on what matters most.

#Productivity #AIAutomation #WorkSmart #Efficiency #ProfessionalDevelopment
"""

        return post

    def generate_milestone_post(self, milestone_count=10):
        """Generate milestone achievement post"""
        stats = self.vault.get_vault_stats()

        post = f"""Milestone Achieved!

Just completed my {milestone_count}th task using AI-powered workflow automation!

Current Stats:
- {stats['done']} tasks completed
- {stats['needs_action']} in progress
- {stats['total']} total items managed

The secret? Smart automation + focused execution.

Key learnings:
> Automate repetitive tasks
> Prioritize ruthlessly
> Track everything systematically

What's your productivity game-changer?

#Automation #ProductivityHacks #AITools #WorkflowOptimization #GrowthMindset
"""

        return post

    def generate_insight_post(self):
        """Generate insights from vault patterns"""
        stats = self.vault.get_vault_stats()
        needs_action = self.vault.list_notes(self.vault.needs_action)
        done = self.vault.list_notes(self.vault.done)

        completion_rate = (stats['done'] / stats['total'] * 100) if stats['total'] > 0 else 0

        post = f"""Productivity Insights from My AI Workflow

After analyzing my task management data:

[STATS] Completion Rate: {completion_rate:.0f}%
[STATS] Active Tasks: {stats['needs_action']}
[STATS] Completed: {stats['done']}

What I've learned:
- Clear categorization = faster execution
- Automated tracking = better visibility
- Regular reviews = consistent progress

The combination of AI automation and structured workflows has transformed how I manage work.

Are you using automation in your workflow? What tools work best for you?

#ProductivityTips #AIAutomation #WorkflowManagement #ContinuousImprovement #TechTools
"""

        return post

    def generate_task_showcase(self):
        """Generate post showcasing specific completed tasks"""
        done_files = self.vault.list_notes(self.vault.done)[:3]

        post = """This Week's Wins

Sharing some highlights from my AI-automated workflow:

"""

        if done_files:
            for i, file in enumerate(done_files, 1):
                title = file.stem.replace('2026-03-31_', '').replace('_', ' ')
                post += f"\n[DONE] {title}"
        else:
            post += "[DONE] Optimized workflow processes\n[DONE] Enhanced automation systems\n[DONE] Improved task management"

        post += """

Each task tracked, categorized, and completed with AI assistance.

The future of work isn't about working harder—it's about working smarter with the right tools.

#WorkSmarter #AIProductivity #TaskManagement #ProfessionalGrowth #Innovation
"""

        return post

    def generate_motivation_post(self):
        """Generate motivational post with stats"""
        stats = self.vault.get_vault_stats()

        post = f"""Consistency Compounds

{stats['done']} tasks completed.
{stats['needs_action']} in progress.
{stats['total']} items managed systematically.

Every task completed is progress.
Every system optimized is leverage.
Every day consistent is growth.

Using AI automation to maintain momentum and focus on high-impact work.

What's one system you've automated recently?

#Motivation #Consistency #AIAutomation #ProductivityJourney #GrowthMindset
"""

        return post

    def generate_custom_post(self, theme, highlights):
        """Generate custom post with specific theme and highlights"""
        stats = self.vault.get_vault_stats()
        timestamp = datetime.now().strftime("%B %Y")

        post = f"""{theme}

{timestamp} Update:

"""

        for highlight in highlights:
            post += f"- {highlight}\n"

        post += f"""
Current workflow stats:
[DONE] {stats['done']} completed | [ACTIVE] {stats['needs_action']} active | [TOTAL] {stats['total']} total

Powered by AI automation and systematic execution.

#Productivity #AITools #WorkflowAutomation #ProfessionalDevelopment
"""

        return post

    def save_post(self, post_content, filename=None):
        """Save post to vault for review"""
        if not filename:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
            filename = f"LinkedIn_Post_{timestamp}.md"

        filepath = self.vault.vault_path / "Silver" / "Pending_Approval" / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# LinkedIn Post\n\n")
            f.write(f"**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
            f.write(f"**Status:** Pending Review\n\n")
            f.write("---\n\n")
            f.write(post_content)

        print(f"[OK] Post saved: {filename}")
        return filepath


def main():
    """Main LinkedIn post generator"""
    print("=" * 60)
    print("AI Employee - LinkedIn Post Generator")
    print("=" * 60)

    generator = LinkedInPostGenerator()

    print("\nPost Templates:")
    print("1. Weekly Summary (accomplishments)")
    print("2. Milestone Achievement")
    print("3. Productivity Insights")
    print("4. Task Showcase")
    print("5. Motivation Post")
    print("6. Custom Post")
    print("0. Exit")

    choice = input("\nSelect template: ").strip()

    post_content = None

    if choice == "1":
        post_content = generator.generate_weekly_summary()

    elif choice == "2":
        count = input("Milestone number (default 10): ").strip()
        count = int(count) if count else 10
        post_content = generator.generate_milestone_post(count)

    elif choice == "3":
        post_content = generator.generate_insight_post()

    elif choice == "4":
        post_content = generator.generate_task_showcase()

    elif choice == "5":
        post_content = generator.generate_motivation_post()

    elif choice == "6":
        theme = input("Post theme: ").strip()
        print("Enter highlights (one per line, empty line to finish):")
        highlights = []
        while True:
            line = input("  • ").strip()
            if not line:
                break
            highlights.append(line)
        post_content = generator.generate_custom_post(theme, highlights)

    elif choice == "0":
        print("\nGoodbye!")
        return

    else:
        print("Invalid option!")
        return

    if post_content:
        print("\n" + "=" * 60)
        print("GENERATED POST:")
        print("=" * 60)
        print(post_content)
        print("=" * 60)

        save = input("\nSave to vault for review? (y/n): ").strip().lower()
        if save == 'y':
            generator.save_post(post_content)
            print("\n[OK] Post saved to Silver/Pending_Approval/")
            print("Review and approve before posting to LinkedIn")


if __name__ == "__main__":
    main()
