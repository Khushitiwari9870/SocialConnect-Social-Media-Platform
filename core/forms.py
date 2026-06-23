from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Profile, Post, Comment


class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('bio', 'image')


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('content', 'image')


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('content',)
