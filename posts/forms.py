from django import forms
from .models import Comment
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['topic', 'content']
        widgets = {
            'topic': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Тема комментария'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Ваш комментарий',
                'rows': 4
            }),
        }

    def clean_topic(self):
        topic = self.cleaned_data.get('topic')
        if not topic:
            raise forms.ValidationError("Поле темы не может быть пустым")
        if len(topic) > 100:
            raise forms.ValidationError("Тема не может быть длиннее 100 символов")
        return topic

    def clean_content(self):
        content = self.cleaned_data.get('content')
        if not content:
            raise forms.ValidationError("Поле комментария не может быть пустым")
        if len(content) > 500:
            raise forms.ValidationError("Комментарий не может быть длиннее 500 символов")
        return content
