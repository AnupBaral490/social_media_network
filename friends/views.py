from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth import get_user_model
from .models import FriendRequest, Friendship
from posts.models import Post, Like

User = get_user_model()


@login_required
def user_list(request):
    # Exclude current user and existing friends
    user = request.user
    friendships = Friendship.objects.filter(
        Q(user1=user) | Q(user2=user)
    )
    friend_ids = {user.id}
    for friendship in friendships:
        if friendship.user1 == user:
            friend_ids.add(friendship.user2.id)
        else:
            friend_ids.add(friendship.user1.id)
    
    users = User.objects.exclude(id__in=friend_ids)
    
    # Get pending requests
    sent_requests = set(FriendRequest.objects.filter(from_user=user, status='pending').values_list('to_user_id', flat=True))
    received_requests = FriendRequest.objects.filter(to_user=user, status='pending').select_related('from_user')
    
    # Get posts for each user (limit to 3 most recent posts per user)
    users_with_posts = []
    for user_item in users:
        posts = Post.objects.filter(author=user_item).order_by('-created_at')[:3]
        users_with_posts.append({
            'user': user_item,
            'posts': posts,
            'post_count': Post.objects.filter(author=user_item).count()
        })
    
    context = {
        'users_with_posts': users_with_posts,
        'sent_requests': sent_requests,
        'received_requests': received_requests,
    }
    return render(request, 'friends/user_list.html', context)


@login_required
def send_friend_request(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    
    if request.user == to_user:
        messages.error(request, 'You cannot send a friend request to yourself!')
        return redirect('friends:user_list')
    
    # Check if request already exists
    existing_request = FriendRequest.objects.filter(
        Q(from_user=request.user, to_user=to_user) | Q(from_user=to_user, to_user=request.user)
    ).first()
    
    if existing_request:
        if existing_request.status == 'pending':
            messages.info(request, 'Friend request already sent!')
        elif existing_request.status == 'accepted':
            messages.info(request, 'You are already friends!')
    else:
        FriendRequest.objects.create(from_user=request.user, to_user=to_user)
        messages.success(request, f'Friend request sent to {to_user.username}!')
    
    return redirect('friends:user_list')


@login_required
def accept_friend_request(request, request_id):
    friend_request = get_object_or_404(FriendRequest, id=request_id, to_user=request.user, status='pending')
    friend_request.status = 'accepted'
    friend_request.save()
    
    # Create friendship (ensure user1.id < user2.id for consistency)
    user1, user2 = friend_request.from_user, friend_request.to_user
    if user1.id > user2.id:
        user1, user2 = user2, user1
    Friendship.objects.get_or_create(
        user1=user1,
        user2=user2
    )
    
    messages.success(request, f'You are now friends with {friend_request.from_user.username}!')
    return redirect('friends:user_list')


@login_required
def reject_friend_request(request, request_id):
    friend_request = get_object_or_404(FriendRequest, id=request_id, to_user=request.user, status='pending')
    friend_request.status = 'rejected'
    friend_request.save()
    messages.info(request, 'Friend request rejected.')
    return redirect('friends:user_list')


@login_required
def friend_list(request):
    user = request.user
    friendships = Friendship.objects.filter(
        Q(user1=user) | Q(user2=user)
    )
    
    friends = []
    for friendship in friendships:
        if friendship.user1 == user:
            friends.append(friendship.user2)
        else:
            friends.append(friendship.user1)
    
    context = {
        'friends': friends,
    }
    return render(request, 'friends/friend_list.html', context)


@login_required
def user_profile(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)
    
    # Check if they are friends or if it's the current user's profile
    is_friend = False
    is_own_profile = (request.user == profile_user)
    
    if not is_own_profile:
        friendships = Friendship.objects.filter(
            (Q(user1=request.user) & Q(user2=profile_user)) |
            (Q(user1=profile_user) & Q(user2=request.user))
        )
        is_friend = friendships.exists()
        
        # If not friends, redirect to user list
        if not is_friend:
            messages.warning(request, 'You can only view profiles of your friends.')
            return redirect('friends:user_list')
    
    # Get all posts by this user
    posts = Post.objects.filter(author=profile_user).order_by('-created_at')
    
    # Get user's likes for these posts
    user_likes = set(Like.objects.filter(user=request.user, post__in=posts).values_list('post_id', flat=True))
    
    context = {
        'profile_user': profile_user,
        'posts': posts,
        'user_likes': user_likes,
        'is_own_profile': is_own_profile,
        'post_count': posts.count(),
    }
    return render(request, 'friends/user_profile.html', context)
