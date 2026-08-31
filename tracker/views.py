from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from tracker.models import Project, Issue, Comment
from tracker.forms import IssueForm, CommentForm

def project_list(request):
    projects = Project.objects.all()
    return render(request, 'tracker/project_list.html', {'projects': projects})

def project_board(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    todo_issues = project.issues.filter(status='To Do').order_by('-created_at')
    inprogress_issues = project.issues.filter(status='In Progress').order_by('-created_at')
    done_issues = project.issues.filter(status='Done').order_by('-created_at')
    form = IssueForm()
    return render(request, 'tracker/project_board.html', {
        'project': project,
        'todo_issues': todo_issues,
        'inprogress_issues': inprogress_issues,
        'done_issues': done_issues,
        'form': form
    })

def issue_detail(request, issue_id):
    issue = get_object_or_404(Issue, pk=issue_id)
    comments = issue.comments.all().order_by('created_at')
    comment_form = CommentForm()
    return render(request, 'tracker/issue_detail.html', {
        'issue': issue,
        'comments': comments,
        'comment_form': comment_form
    })

@require_POST
def create_issue(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    form = IssueForm(request.POST)
    if form.is_valid():
        issue = form.save(commit=False)
        issue.project = project
        issue.save()
        return redirect('project_board', project_id=project.id)
    
    # If invalid, re-render the board with the invalid form (which contains validation errors)
    todo_issues = project.issues.filter(status='To Do').order_by('-created_at')
    inprogress_issues = project.issues.filter(status='In Progress').order_by('-created_at')
    done_issues = project.issues.filter(status='Done').order_by('-created_at')
    return render(request, 'tracker/project_board.html', {
        'project': project,
        'todo_issues': todo_issues,
        'inprogress_issues': inprogress_issues,
        'done_issues': done_issues,
        'form': form
    })

@require_POST
def update_issue_status(request, issue_id):
    issue = get_object_or_404(Issue, pk=issue_id)
    status = request.POST.get('status')
    
    if status in ['To Do', 'In Progress', 'Done']:
        issue.status = status
        issue.save()
        
    is_htmx = request.headers.get('HX-Request') == 'true' or request.META.get('HTTP_HX_REQUEST') == 'true'
    
    if is_htmx:
        return render(request, 'tracker/_issue_card.html', {'issue': issue})
    else:
        return redirect('project_board', project_id=issue.project.id)

@require_POST
def add_comment(request, issue_id):
    issue = get_object_or_404(Issue, pk=issue_id)
    form = CommentForm(request.POST)
    
    is_htmx = request.headers.get('HX-Request') == 'true' or request.META.get('HTTP_HX_REQUEST') == 'true'
    
    if form.is_valid():
        comment = form.save(commit=False)
        comment.issue = issue
        comment.save()
        
        if is_htmx:
            return render(request, 'tracker/_comment.html', {'comment': comment})
        else:
            return redirect('issue_detail', issue_id=issue.id)
            
    if is_htmx:
        # Return a bad request or empty response if form is invalid during HTMX submit
        return render(request, 'tracker/_comment_form_errors.html', {'comment_form': form, 'issue': issue}, status=400)
    else:
        comments = issue.comments.all().order_by('created_at')
        return render(request, 'tracker/issue_detail.html', {
            'issue': issue,
            'comments': comments,
            'comment_form': form
        })
