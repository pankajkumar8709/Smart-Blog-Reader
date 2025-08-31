from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Post, Comment, Like
from .forms import PostForm, CommentForm
from django.contrib.auth.models import User
from django.contrib import messages 
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.conf import settings
import requests

def index(request):
    posts = Post.objects.all().order_by('-created_at')
    url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={settings.NEWS_API_KEY}"
    response = requests.get(url)
    data = response.json()
    
    print("DEBUG:", data)  # 👈 Check the API response in console
    
    articles = data.get("articles", [])
    return render(request, "base/index.html", {"posts": posts,"articles": articles})

# Create your views here.
def loginpage(request):
    page='login'
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        username = request.POST.get('username').lower()  # ✅ capital POST
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, "User not found")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, "Username or password is incorrect")

    return render(request, 'base/login.html', {'page':page})

def logoutuser(request):
    logout(request)
    return redirect('index')

def registerpage(request):
    form=UserCreationForm()
    if request.method=='POST':
        form=UserCreationForm(request.POST)
        if form.is_valid():
            user=form.save(commit=False)
            user.username=user.username.lower()
            user.save()
            login(request,user)
            return redirect('index')
    return render(request,'base/login.html',{'form':form})

@login_required(login_url='login')
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST,request.FILES)  # 👈 handle file uploads
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("index")
    else:
        form = PostForm()
    return render(request, "base/post_form.html", {"form": form})

@login_required(login_url='login')
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.all()
    if request.method == "POST":
        cform = CommentForm(request.POST)
        if cform.is_valid():
            comment = cform.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
            return redirect("post_detail", pk=pk)
    else:
        cform = CommentForm()
    return render(request, "base/post_detail.html", {"post": post, "comments": comments, "cform": cform})

@login_required(login_url='login')
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:  # already liked
        like.delete()
    return redirect("post_detail", pk=pk)

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Post
from .forms import PostForm

@login_required(login_url='login')
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk)

    # Ensure only the author can edit
    if post.author != request.user:
        messages.error(request, "You are not allowed to edit this post.")
        return redirect('post_detail', pk=pk)

    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect('post_detail', pk=pk)
    else:
        form = PostForm(instance=post)

    return render(request, "base/post_form.html", {"form": form})


@login_required(login_url='login')
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)

    # Ensure only the author can delete
    if post.author != request.user:
        messages.error(request, "You are not allowed to delete this post.")
        return redirect('post_detail', pk=pk)

    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted successfully!")
        return redirect('index')

    return render(request, "base/post_confirm_delete.html", {"post": post})


