from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.http import JsonResponse
from django.template.loader import render_to_string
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
    
    # Check if blocked
    if (friendship.user1 == user and friendship.blocked_by_user1) or (friendship.user2 == user and friendship.blocked_by_user2):
        messages.error(request, 'You have blocked this user!')
        return redirect('chat:conversation_list')
    
    if (friendship.user1 == user and friendship.blocked_by_user2) or (friendship.user2 == user and friendship.blocked_by_user1):
        messages.error(request, 'This user has blocked you!')
        return redirect('chat:conversation_list')
    
    # Get or create conversation
    conversation = Conversation.get_or_create_conversation(user, other_user)
    
    # Mark messages as read
    conversation.messages.filter(sender=other_user, is_read=False).update(is_read=True)
    
    # Handle AJAX request for fetching new messages
    if request.GET.get('ajax') == '1':
        last_id = request.GET.get('last_id', 0)
        try:
            last_id = int(last_id)
        except ValueError:
            last_id = 0
        
        new_messages = Message.objects.filter(
            conversation=conversation,
            id__gt=last_id
        ).order_by('created_at')
        
        messages_data = []
        for msg in new_messages:
            # Render individual message HTML
            if msg.sender == user:
                msg_html = f'''
                <div class="mb-3 d-flex justify-content-end" data-message-id="{msg.id}">
                    <div style="background: linear-gradient(135deg, #14b8a6 0%, #8b5cf6 100%); color: white; padding: 12px 16px; border-radius: 15px 15px 0 15px; max-width: 70%;">
                        <p class="mb-1" style="word-wrap: break-word;">{msg.content}</p>
                        <small style="opacity: 0.8;"><i class="bi bi-clock"></i> {msg.created_at.strftime("%H:%M")}</small>
                    </div>
                </div>
                '''
            else:
                msg_html = f'''
                <div class="mb-3 d-flex justify-content-start" data-message-id="{msg.id}">
                    <div style="background-color: #f0f0f0; color: #333; padding: 12px 16px; border-radius: 15px 15px 15px 0; max-width: 70%;">
                        <p class="mb-1" style="word-wrap: break-word;">{msg.content}</p>
                        <small class="text-muted"><i class="bi bi-clock"></i> {msg.created_at.strftime("%H:%M")}</small>
                    </div>
                </div>
                '''
            
            messages_data.append({
                'id': msg.id,
                'html': msg_html
            })
        
        return JsonResponse({'messages': messages_data})
    
    # Handle message sending
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                conversation=conversation,
                sender=user,
                content=content
            )
            messages.success(request, 'Message sent!')
            return redirect('chat:conversation_detail', user_id=user_id)
        else:
            messages.error(request, 'Message cannot be empty!')
    
    messages_list = conversation.messages.all()
    
    # Get Agora app ID from settings
    from django.conf import settings
    agora_app_id = getattr(settings, 'AGORA_APP_ID', 'NOT_SET')
    
    context = {
        'conversation': conversation,
        'other_user': other_user,
        'messages': messages_list,
        'agora_app_id': agora_app_id,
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


@login_required
def start_call(request, user_id):
    """Initiate an audio call with another user"""
    from django.conf import settings
    from .models import AudioCall
    
    user = request.user
    other_user = get_object_or_404(User, id=user_id)
    
    # Prevent calling yourself
    if user == other_user:
        return JsonResponse({'error': 'You cannot call yourself'}, status=400)
    
    # Check if users are friends
    from friends.models import Friendship
    friendship = Friendship.objects.filter(
        Q(user1=user, user2=other_user) | Q(user1=other_user, user2=user)
    ).first()
    
    if not friendship:
        return JsonResponse({'error': 'You can only call friends'}, status=403)
    
    # Get conversation
    conversation = Conversation.get_or_create_conversation(user, other_user)
    
    # Create call record
    call = AudioCall.objects.create(
        caller=user,
        receiver=other_user,
        conversation=conversation,
        status='pending'
    )
    
    return JsonResponse({
        'success': True,
        'call_id': call.id,
        'channel': f'chat_{conversation.id}',
        'app_id': settings.AGORA_APP_ID,
        'other_user': {
            'id': other_user.id,
            'username': other_user.username,
        }
    })


@login_required
def end_call(request, call_id):
    """End an audio call"""
    from .models import AudioCall
    from datetime import datetime
    
    call = get_object_or_404(AudioCall, id=call_id)
    
    # Verify user is part of the call
    if request.user not in [call.caller, call.receiver]:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # Update call status
    call.status = 'ended'
    call.ended_at = datetime.now()
    call.duration = int((call.ended_at - call.started_at).total_seconds())
    call.save()
    
    return JsonResponse({'success': True, 'duration': call.duration})


@login_required
def get_agora_token(request):
    """Generate Agora token for calling"""
    from django.conf import settings
    import time
    from hashlib import sha256
    
    if not request.GET.get('channel_id'):
        return JsonResponse({'error': 'Channel ID required'}, status=400)
    
    channel_id = request.GET.get('channel_id')
    agora_app_id = getattr(settings, 'AGORA_APP_ID', 'NOT_SET')
    
    return JsonResponse({
        'app_id': agora_app_id,
        'channel': channel_id,
        'timestamp': int(time.time()),
        'is_configured': agora_app_id != 'NOT_SET' and agora_app_id != 'YOUR_AGORA_APP_ID',
    })


def test_call_setup(request):
    """Test endpoint to verify call setup - for debugging only"""
    from django.conf import settings
    
    agora_app_id = getattr(settings, 'AGORA_APP_ID', 'NOT_SET')
    is_configured = agora_app_id != 'NOT_SET' and agora_app_id != 'YOUR_AGORA_APP_ID'
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Audio Call Setup Diagnostic</title>
        <style>
            body {{ font-family: Arial; margin: 20px; background: #f5f5f5; }}
            .card {{ background: white; padding: 20px; margin: 10px 0; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
            .success {{ color: green; font-weight: bold; }}
            .error {{ color: red; font-weight: bold; }}
            .warning {{ color: orange; font-weight: bold; }}
            pre {{ background: #f0f0f0; padding: 10px; overflow-x: auto; }}
        </style>
    </head>
    <body>
        <h1>🔧 Audio Call Setup Diagnostic</h1>
        
        <div class="card">
            <h2>1. Backend Configuration</h2>
            <p>Agora App ID Configured: <span class="{'success' if is_configured else 'error'}">
                {'✓ YES' if is_configured else '✗ NO'}
            </span></p>
            <p>App ID: <code>{agora_app_id if is_configured else 'NOT SET'}</code></p>
        </div>
        
        <div class="card">
            <h2>2. Frontend SDK Loading Test</h2>
            <p>Open browser console (F12) and copy-paste to test:</p>
            <pre>
// Test 1: Check if SDK loads
fetch('https://cdn-cdn.agora.io/sdk/web/AgoraRTCSDK-4.latest.js')
  .then(r => r.status === 200 ? 'CDN 1 OK ✓' : 'CDN 1 Failed ✗')
  .then(m => console.log(m))
  .catch(e => console.log('CDN 1 Error:', e.message))

// Test 2: Alternative CDN
fetch('https://cdn.jsdelivr.net/npm/agora-rtc-sdk-ng@4.x/AgoraRTCSDK-4.latest.js')
  .then(r => r.status === 200 ? 'CDN 2 OK ✓' : 'CDN 2 Failed ✗')
  .then(m => console.log(m))
  .catch(e => console.log('CDN 2 Error:', e.message))

// Test 3: Check microphone
navigator.mediaDevices.enumerateDevices()
  .then(devices => {{
    const microphones = devices.filter(d => d.kind === 'audioinput');
    console.log('Microphones found:', microphones.length, microphones);
  }})
            </pre>
        </div>
        
        <div class="card">
            <h2>3. Browser Permissions</h2>
            <p>Make sure your browser has permission to use:</p>
            <ul>
                <li>✓ Microphone</li>
                <li>✓ Camera (optional)</li>
            </ul>
            <p>Check settings: Settings → Privacy & Security → Microphone</p>
        </div>
        
        <div class="card">
            <h2>4. Internet Connection</h2>
            <p>Agora CDNs might be blocked by:</p>
            <ul>
                <li>Firewall or antivirus</li>
                <li>VPN</li>
                <li>Corporate proxy</li>
                <li>ISP blocking</li>
            </ul>
            <p><a href="https://httpstat.us/200" target="_blank">Test internet connectivity</a></p>
        </div>
        
        <div class="card">
            <h2>5. Quick Fix Steps</h2>
            <ol>
                <li>Open browser console: Press F12</li>
                <li>Go to Network tab</li>
                <li>Click Call button</li>
                <li>Look for failed requests (red text)</li>
                <li>Screenshot and share the error</li>
            </ol>
        </div>
        
        <div class="card">
            <h2>6. Status Summary</h2>
            <p><strong>Backend:</strong> <span class="{'success' if is_configured else 'error'}">
                {'Ready ✓' if is_configured else 'Not configured ✗'}
            </span></p>
            <p><strong>Frontend SDK:</strong> <span class="warning">Need to check browser console</span></p>
        </div>
    </body>
    </html>
    """
    
    from django.http import HttpResponse
    return HttpResponse(html)


