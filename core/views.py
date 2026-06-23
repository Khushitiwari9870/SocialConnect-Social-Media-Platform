from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .models import User, Profile, Post, Comment, Like, Follow
from .forms import SignUpForm, ProfileForm, PostForm, CommentForm
from django.http import HttpResponseRedirect
from django.conf import settings
import logging
logger = logging.getLogger(__name__)


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Profile is created via post_save signal (core.signals.create_user_profile).
            # Avoid creating it twice which can raise IntegrityError on concurrent requests.
            try:
                login(request, user)
            except Exception:
                # If login fails for any reason, still redirect to feed if user created
                logger.exception('login failed immediately after signup for user=%s', user)
            return redirect('feed')
            return redirect('feed')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


def index(request):
    posts = Post.objects.select_related('user', 'user__profile').prefetch_related('comments', 'likes').all()
    liked_post_ids = []
    if request.user.is_authenticated:
        liked_post_ids = list(Like.objects.filter(user=request.user).values_list('post_id', flat=True))
    return render(request, 'core/feed.html', {'posts': posts, 'liked_post_ids': liked_post_ids})


@login_required(login_url='/login/')
def create_post(request):
    logger.info('create_post called; user=%s authenticated=%s LOGIN_URL=%s', request.user, request.user.is_authenticated, settings.LOGIN_URL)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            return redirect('feed')
    else:
        form = PostForm()
    return render(request, 'core/create_post.html', {'form': form})


@login_required(login_url='/login/')
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('feed')
    else:
        form = PostForm(instance=post)
    return render(request, 'core/edit_post.html', {'form': form, 'post': post})


@login_required(login_url='/login/')
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    if request.method == 'POST':
        post.delete()
        return redirect('feed')
    return render(request, 'core/delete_post.html', {'post': post})


def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = post.comments.select_related('user').all()
    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.post = post
            comment.save()
            return HttpResponseRedirect(reverse('post_detail', args=[post.id]))
    else:
        form = CommentForm()
    liked = False
    if request.user.is_authenticated:
        liked = post.likes.filter(user=request.user).exists()
    return render(request, 'core/post_detail.html', {'post': post, 'comments': comments, 'form': form, 'liked': liked})


@login_required(login_url='/login/')
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
    return redirect('post_detail', post_id=post.id)


@login_required(login_url='/login/')
def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    profile = getattr(user, 'profile', None)
    posts = user.posts.all()
    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(follower=request.user, following=user).exists()
    return render(request, 'core/profile.html', {'profile_user': user, 'profile': profile, 'posts': posts, 'is_following': is_following})


@login_required(login_url='/login/')
def edit_profile(request):
    profile = getattr(request.user, 'profile', None)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'core/edit_profile.html', {'form': form})


@login_required(login_url='/login/')
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    if request.user == target:
        return redirect('profile', username=username)
    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        follow.delete()
    return redirect('profile', username=username)


@login_required(login_url='/login/')
def followers_list(request, username):
    user = get_object_or_404(User, username=username)
    followers = user.followers.select_related('follower').all()
    return render(request, 'core/followers.html', {'profile_user': user, 'followers': followers})


@login_required(login_url='/login/')
def following_list(request, username):
    user = get_object_or_404(User, username=username)
    following = user.following.select_related('following').all()
    return render(request, 'core/following.html', {'profile_user': user, 'following': following})
