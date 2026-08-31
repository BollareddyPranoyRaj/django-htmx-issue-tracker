from django.test import TestCase
from django.urls import reverse
from tracker.models import Project, Issue, Comment

class TrackerViewTests(TestCase):

    def setUp(self):
        # Create test project
        self.project = Project.objects.create(
            name="Test Project",
            description="A project used for unit testing views."
        )
        # Create test issue
        self.issue = Issue.objects.create(
            title="Test Issue Title",
            description="Detailed test description.",
            status="To Do",
            project=self.project
        )
        # Create test comment
        self.comment = Comment.objects.create(
            content="Test Comment Content",
            issue=self.issue
        )

    def test_project_list_view(self):
        """Standard GET request to project list view returns 200 and uses correct template."""
        response = self.client.get(reverse('project_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/project_list.html')
        self.assertContains(response, "<html")
        self.assertContains(response, self.project.name)

    def test_project_board_view(self):
        """Standard GET request to project board view returns 200 and groups issues."""
        response = self.client.get(reverse('project_board', args=[self.project.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/project_board.html')
        self.assertContains(response, "<html")
        self.assertContains(response, self.issue.title)
        
        # Verify group categorization inside context
        todo_issues = list(response.context['todo_issues'])
        self.assertIn(self.issue, todo_issues)

    def test_issue_detail_view(self):
        """Standard GET request to issue detail view displays details and comments."""
        response = self.client.get(reverse('issue_detail', args=[self.issue.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/issue_detail.html')
        self.assertContains(response, "<html")
        self.assertContains(response, self.issue.title)
        self.assertContains(response, self.comment.content)

    def test_create_issue_standard(self):
        """Standard POST submission to create an issue redirects and creates database record."""
        initial_count = Issue.objects.filter(project=self.project).count()
        response = self.client.post(
            reverse('create_issue', args=[self.project.id]),
            {
                'title': 'New Issue Title',
                'description': 'Description for new issue',
                'status': 'In Progress'
            }
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('project_board', args=[self.project.id]))
        
        new_count = Issue.objects.filter(project=self.project).count()
        self.assertEqual(new_count, initial_count + 1)
        
        new_issue = Issue.objects.get(title='New Issue Title')
        self.assertEqual(new_issue.status, 'In Progress')
        self.assertEqual(new_issue.project, self.project)

    def test_update_issue_status_standard(self):
        """Standard POST status update redirects to board and updates issue status."""
        self.assertEqual(self.issue.status, 'To Do')
        response = self.client.post(
            reverse('update_issue_status', args=[self.issue.id]),
            {'status': 'In Progress'}
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('project_board', args=[self.issue.project.id]))
        
        # Verify db update
        self.issue.refresh_from_db()
        self.assertEqual(self.issue.status, 'In Progress')

    def test_update_issue_status_htmx(self):
        """HTMX POST status update returns 200, uses partial card template, and updates status in db."""
        self.assertEqual(self.issue.status, 'To Do')
        response = self.client.post(
            reverse('update_issue_status', args=[self.issue.id]),
            {'status': 'Done'},
            HTTP_HX_REQUEST='true'  # Simulates HX-Request header
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/_issue_card.html')
        self.assertNotContains(response, "<html>")
        self.assertNotContains(response, "<body>")
        self.assertContains(response, "Done")
        
        # Verify db update
        self.issue.refresh_from_db()
        self.assertEqual(self.issue.status, 'Done')

    def test_add_comment_standard(self):
        """Standard POST comment addition redirects to issue detail and creates comment in db."""
        initial_comments_count = Comment.objects.filter(issue=self.issue).count()
        response = self.client.post(
            reverse('add_comment', args=[self.issue.id]),
            {'content': 'This is a new test comment.'}
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('issue_detail', args=[self.issue.id]))
        
        # Verify db count
        new_comments_count = Comment.objects.filter(issue=self.issue).count()
        self.assertEqual(new_comments_count, initial_comments_count + 1)

    def test_add_comment_htmx(self):
        """HTMX POST comment addition returns 200, uses partial template, and creates comment in db."""
        initial_comments_count = Comment.objects.filter(issue=self.issue).count()
        response = self.client.post(
            reverse('add_comment', args=[self.issue.id]),
            {'content': 'This is an HTMX comments test.'},
            HTTP_HX_REQUEST='true'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/_comment.html')
        self.assertNotContains(response, "<html>")
        self.assertNotContains(response, "<body>")
        self.assertContains(response, "This is an HTMX comments test.")
        
        # Verify db count
        new_comments_count = Comment.objects.filter(issue=self.issue).count()
        self.assertEqual(new_comments_count, initial_comments_count + 1)
