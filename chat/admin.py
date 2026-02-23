from django.contrib import admin
from .models import Conversation, Message, AudioCall


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'participants_display', 'created_at', 'updated_at']
    filter_horizontal = ['participants']
    
    def participants_display(self, obj):
        return ', '.join([user.username for user in obj.participants.all()])
    participants_display.short_description = 'Participants'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'sender', 'conversation', 'created_at', 'is_read']
    list_filter = ['is_read', 'created_at']
    search_fields = ['sender__username', 'content']
    readonly_fields = ['created_at']


@admin.register(AudioCall)
class AudioCallAdmin(admin.ModelAdmin):
    list_display = ['id', 'caller', 'receiver', 'status', 'duration', 'started_at']
    list_filter = ['status', 'started_at']
    search_fields = ['caller__username', 'receiver__username']
    readonly_fields = ['started_at', 'ended_at']
    
    fieldsets = (
        ('Call Info', {'fields': ('caller', 'receiver', 'conversation')}),
        ('Status', {'fields': ('status', 'duration')}),
        ('Timestamps', {'fields': ('started_at', 'ended_at')}),
    )
