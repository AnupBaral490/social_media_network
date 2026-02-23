from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Post, Like, Comment
from .forms import PostForm, CommentForm
from friends.models import Friendship


@login_required
def home(request):
    # Get all posts from user and their friends
    user = request.user
    friendships = Friendship.objects.filter(
        Q(user1=user) | Q(user2=user)
    )
    friend_ids = set()
    for friendship in friendships:
        if friendship.user1 == user:
            friend_ids.add(friendship.user2.id)
        else:
            friend_ids.add(friendship.user1.id)
    friend_ids.add(user.id)
    
    posts = Post.objects.filter(author__id__in=friend_ids).select_related('author').prefetch_related('likes', 'comments')
    
    # Get user's likes
    user_likes = set(Like.objects.filter(user=user).values_list('post_id', flat=True))
    
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = user
            post.save()
            messages.success(request, 'Post created successfully!')
            return redirect('posts:home')
    else:
        form = PostForm()
    
    context = {
        'posts': posts,
        'form': form,
        'user_likes': user_likes,
    }
    return render(request, 'posts/home.html', context)


@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user_liked = Like.objects.filter(post=post, user=request.user).exists()
    
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added!')
            return redirect('posts:detail', pk=post.pk)
    else:
        comment_form = CommentForm()
    
    comments = post.comments.all()
    
    context = {
        'post': post,
        'user_liked': user_liked,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'posts/post_detail.html', context)


@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    
    if not created:
        like.delete()
        messages.info(request, 'Post unliked')
    else:
        messages.success(request, 'Post liked!')
    
    return redirect(request.META.get('HTTP_REFERER', 'posts:home'))


@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author == request.user:
        post.delete()
        messages.success(request, 'Post deleted!')
    else:
        messages.error(request, 'You can only delete your own posts!')
    return redirect('posts:home')
