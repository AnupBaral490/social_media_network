from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class AudioCall(models.Model):
    """Model to track audio calls between users"""
    CALL_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('ended', 'Ended'),
        ('rejected', 'Rejected'),
        ('missed', 'Missed'),
    ]
    
    caller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='calls_made')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='calls_received')
    status = models.CharField(max_length=10, choices=CALL_STATUS_CHOICES, default='pending')
    duration = models.IntegerField(default=0, help_text='Call duration in seconds')
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    conversation = models.ForeignKey('chat.Conversation', on_delete=models.CASCADE, related_name='calls', null=True, blank=True)
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        return f"Call: {self.caller.username} → {self.receiver.username} ({self.status})"
