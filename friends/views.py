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
    # Exclude current user, existing friends, and users with pending requests
    user = request.user
    
    # Get friend IDs (exclude all friends regardless of blocking status)
    friendships = Friendship.objects.filter(
        Q(user1=user) | Q(user2=user)
    )
    friend_ids = {user.id}
    for friendship in friendships:
        if friendship.user1 == user:
            friend_ids.add(friendship.user2.id)
        else:
            friend_ids.add(friendship.user1.id)
    
    # Get users with pending friend requests (sent or received)
    pending_request_ids = set(FriendRequest.objects.filter(
        Q(from_user=user) | Q(to_user=user),
        status__in=['pending', 'accepted']
    ).values_list('from_user_id', flat=True))
    
    pending_request_ids.update(FriendRequest.objects.filter(
        Q(from_user=user) | Q(to_user=user),
        status__in=['pending', 'accepted']
    ).values_list('to_user_id', flat=True))
    
    # Combine all excluded IDs
    excluded_ids = friend_ids | pending_request_ids
    
    # Get only users available to add as friend
    users = User.objects.exclude(id__in=excluded_ids)
    
    # Get posts for each user (limit to 3 most recent posts per user)
    users_with_posts = []
    for user_item in users:
        posts = Post.objects.filter(author=user_item).order_by('-created_at')[:3]
        users_with_posts.append({
            'user': user_item,
            'posts': posts,
            'post_count': Post.objects.filter(author=user_item).count()
        })
    
    # Get received friend requests
    received_requests = FriendRequest.objects.filter(to_user=user, status='pending').select_related('from_user')
    
    context = {
        'users_with_posts': users_with_posts,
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
    ).exclude(Q(blocked_by_user1=True) | Q(blocked_by_user2=True))
    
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
    is_own_profile = (request.user == profile_user)
    
    # Check if they are friends and blocking status
    is_friend = False
    blocked_by_other = False
    i_blocked_other = False
    
    if not is_own_profile:
        friendships = Friendship.objects.filter(
            (Q(user1=request.user) & Q(user2=profile_user)) |
            (Q(user1=profile_user) & Q(user2=request.user))
        ).first()
        
        if friendships:
            is_friend = not friendships.is_blocked()
            
            # Check who blocked whom
            if friendships.user1 == request.user:
                i_blocked_other = friendships.blocked_by_user1
                blocked_by_other = friendships.blocked_by_user2
            else:
                i_blocked_other = friendships.blocked_by_user2
                blocked_by_other = friendships.blocked_by_user1
    
    # Get all posts by this user (exclude if blocked)
    posts = Post.objects.filter(author=profile_user).order_by('-created_at')
    
    # Get user's likes for these posts
    user_likes = set(Like.objects.filter(user=request.user, post__in=posts).values_list('post_id', flat=True))
    
    context = {
        'profile_user': profile_user,
        'posts': posts,
        'user_likes': user_likes,
        'is_own_profile': is_own_profile,
        'is_friend': is_friend,
        'blocked_by_other': blocked_by_other,
        'i_blocked_other': i_blocked_other,
        'post_count': posts.count(),
    }
    return render(request, 'friends/user_profile.html', context)


@login_required
def unfriend_user(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    
    if request.user == other_user:
        messages.error(request, 'You cannot unfriend yourself!')
        return redirect('friends:user_list')
    
    # Find and delete the friendship
    user1, user2 = request.user, other_user
    if user1.id > user2.id:
        user1, user2 = user2, user1
    
    friendship = Friendship.objects.filter(user1=user1, user2=user2).first()
    if friendship:
        friendship.delete()
        messages.success(request, f'You have unfriended {other_user.username}!')
    else:
        messages.error(request, 'You are not friends with this user!')
    
    return redirect('friends:user_profile', user_id=user_id)


@login_required
def block_user(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    
    if request.user == other_user:
        messages.error(request, 'You cannot block yourself!')
        return redirect('friends:user_list')
    
    # Find friendship
    user1, user2 = request.user, other_user
    if user1.id > user2.id:
        user1, user2 = user2, user1
    
    friendship = Friendship.objects.filter(user1=user1, user2=user2).first()
    
    if friendship:
        # Mark as blocked based on which user is blocking
        if friendship.user1 == request.user:
            friendship.blocked_by_user1 = True
        else:
            friendship.blocked_by_user2 = True
        friendship.save()
        messages.success(request, f'You have blocked {other_user.username}!')
    else:
        messages.error(request, 'You are not friends with this user!')
    
    return redirect('friends:user_profile', user_id=user_id)


@login_required
def unblock_user(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    
    if request.user == other_user:
        messages.error(request, 'You cannot unblock yourself!')
        return redirect('friends:user_list')
    
    # Find friendship
    user1, user2 = request.user, other_user
    if user1.id > user2.id:
        user1, user2 = user2, user1
    
    friendship = Friendship.objects.filter(user1=user1, user2=user2).first()
    
    if friendship:
        # Remove block based on which user is unblocking
        if friendship.user1 == request.user:
            friendship.blocked_by_user1 = False
        else:
            friendship.blocked_by_user2 = False
        friendship.save()
        messages.success(request, f'You have unblocked {other_user.username}!')
    else:
        messages.error(request, 'You are not friends with this user!')
    
    return redirect('friends:user_profile', user_id=user_id)


@login_required
def pending_requests(request):
    """View all pending friend requests (sent and received)"""
    user = request.user
    
    # Get sent requests (pending, waiting for response)
    sent_requests = FriendRequest.objects.filter(
        from_user=user,
        status='pending'
    ).select_related('to_user').order_by('-created_at')
    
    # Get received requests (pending, waiting for user to respond)
    received_requests = FriendRequest.objects.filter(
        to_user=user,
        status='pending'
    ).select_related('from_user').order_by('-created_at')
    
    context = {
        'sent_requests': sent_requests,
        'received_requests': received_requests,
    }
    return render(request, 'friends/pending_requests.html', context)
