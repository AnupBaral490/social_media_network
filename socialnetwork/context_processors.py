from chat.models import Message

def unread_messages(request):
    """Context processor to add unread message count to all templates."""
    unread_count = 0
    
    if request.user.is_authenticated:
        # Count unread messages for the current user
        unread_count = Message.objects.filter(
            conversation__participants=request.user,
            is_read=False
        ).exclude(sender=request.user).count()
    
    return {'unread_message_count': unread_count}
