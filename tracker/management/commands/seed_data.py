from django.core.management.base import BaseCommand
from tracker.models import Project, Issue, Comment

class Command(BaseCommand):
    help = 'Seeds initial data for projects, issues, and comments'

    def handle(self, *args, **options):
        # Check if data already exists
        if Project.objects.exists():
            self.stdout.write("Database already seeded. Skipping...")
            return

        self.stdout.write("Seeding database...")

        # Create Projects
        proj1 = Project.objects.create(
            name="Alpha Portal Development",
            description="Developing the next-generation client portal with modern design and API integration."
        )
        proj2 = Project.objects.create(
            name="Beta Mobile App",
            description="Rebuilding the legacy mobile application using React Native and Django backend."
        )
        proj3 = Project.objects.create(
            name="Cloud Infrastructure Migration",
            description="Migrating our local servers and legacy databases to AWS cloud services."
        )

        # Create Issues for Project 1 (Alpha Portal Development)
        Issue.objects.create(
            title="Design landing page mockup",
            description="Create Figma mockups for the main homepage and client landing page.",
            status="Done",
            project=proj1
        )
        issue1_2 = Issue.objects.create(
            title="Setup Django project boilerplate",
            description="Setup repository, django settings, PostgreSQL database, and initial Docker config.",
            status="Done",
            project=proj1
        )
        issue1_3 = Issue.objects.create(
            title="Implement User Authentication",
            description="Setup Django auth, custom user model, login/logout views, and password reset flow.",
            status="In Progress",
            project=proj1
        )
        Issue.objects.create(
            title="Configure HTMX client-side swapping",
            description="Integrate HTMX package and test dynamic HTML fragment rendering for tabs.",
            status="To Do",
            project=proj1
        )

        # Create Comments for issue1_2
        Comment.objects.create(
            content="Boilerplate setup is complete. Committed settings.py and docker-compose.yml.",
            issue=issue1_2
        )
        Comment.objects.create(
            content="Merged to main. Ready for auth implementation.",
            issue=issue1_2
        )

        # Create Comments for issue1_3
        Comment.objects.create(
            content="Working on custom user authentication model right now.",
            issue=issue1_3
        )

        # Create Issues for Project 2 (Beta Mobile App)
        Issue.objects.create(
            title="Setup React Native navigation structure",
            description="Configure React Navigation container, stack/tab navigators, and theme options.",
            status="In Progress",
            project=proj2
        )
        Issue.objects.create(
            title="Design mobile login interface",
            description="Create clean UI layout for username/password inputs and social logins.",
            status="To Do",
            project=proj2
        )
        Issue.objects.create(
            title="Connect login API endpoints",
            description="Integrate backend authentication API endpoints with mobile client state.",
            status="To Do",
            project=proj2
        )

        # Create Issues for Project 3 (Cloud Infrastructure Migration)
        Issue.objects.create(
            title="Audit current on-premise hardware resource usage",
            description="Analyze storage, RAM, and CPU logs from on-premise server clusters to size cloud instances.",
            status="Done",
            project=proj3
        )

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))
