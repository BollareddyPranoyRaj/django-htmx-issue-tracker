from django import forms
from tracker.models import Issue, Comment

class IssueForm(forms.ModelForm):
    class Meta:
        model = Issue
        fields = ['title', 'description', 'status']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring focus:border-blue-300',
                'placeholder': 'Issue Title',
                'required': 'true'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring focus:border-blue-300',
                'rows': 4,
                'placeholder': 'Describe the issue...',
                'required': 'true'
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring focus:border-blue-300'
            })
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring focus:border-blue-300',
                'rows': 3,
                'placeholder': 'Add a comment...',
                'required': 'true'
            })
        }
