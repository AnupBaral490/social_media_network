from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import Conversation, Message

User = get_user_model()


@login_required
def conversation_list(request):
    """View all conversations for the logged-in user"""
    user = request.user
    conversations = Conversation.objects.filter(participants=user)
    
    # Get conversation data with unread counts
    conversations_data = []
    for conv in conversations:
        unread_count = conv.messages.filter(is_read=False).exclude(sender=user).count()
        other_participant = conv.participants.exclude(id=user.id).first()
        conversations_data.append({
            'conversation': conv,
            'other_participant': other_participant,
            'unread_count': unread_count,
            'last_message': conv.messages.last(),
        })
    
    context = {
        'conversations_data': conversations_data,
    }
    return render(request, 'chat/conversation_list.html', context)


@login_required
def conversation_detail(request, user_id):
    """View a specific conversation and send messages"""
    user = request.user
    other_user = get_object_or_404(User, id=user_id)
    
    # Prevent user from chatting with themselves
    if user == other_user:
        messages.error(request, 'You cannot chat with yourself!')
        return redirect('chat:conversation_list')
    
    # Check if users are friends
    from friends.models import Friendship
    friendship = Friendship.objects.filter(
        Q(user1=user, user2=other_user) | Q(user1=other_user, user2=user)
    ).first()
    
    if not friendship:
        messages.error(request, 'You can only chat with friends!')
        return redirect('chat:conversation_list')
    
    # Get or create conversation
    conversation = Conversation.get_or_create_conversation(user, other_user)
    
    # Mark messages as read
    conversation.messages.filter(sender=other_user, is_read=False).update(is_read=True)
    
    # Handle message sending
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                conversation=conversation,
                sender=user,
                content=content
            )
            return redirect('chat:conversation_detail', user_id=user_id)
    
    messages_list = conversation.messages.all()
    
    context = {
        'conversation': conversation,
        'other_user': other_user,
        'messages': messages_list,
    }
    return render(request, 'chat/conversation_detail.html', context)


@login_required
def start_chat(request, user_id):
    """Start a new chat with a user"""
    user = request.user
    other_user = get_object_or_404(User, id=user_id)
    
    # Check if users are friends
    from friends.models import Friendship
    friendship = Friendship.objects.filter(
        Q(user1=user, user2=other_user) | Q(user1=other_user, user2=user)
    ).first()
    
    if not friendship:
        messages.error(request, 'You can only chat with friends!')
        return redirect('friends:user_list')
    
    # Get or create conversation
    conversation = Conversation.get_or_create_conversation(user, other_user)
    
    return redirect('chat:conversation_detail', user_id=user_id)
