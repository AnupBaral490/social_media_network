from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.conversation_list, name='conversation_list'),
    path('conversation/<int:user_id>/', views.conversation_detail, name='conversation_detail'),
    path('start/<int:user_id>/', views.start_chat, name='start_chat'),
    path('call/start/<int:user_id>/', views.start_call, name='start_call'),
    path('call/end/<int:call_id>/', views.end_call, name='end_call'),
    path('call/token/', views.get_agora_token, name='get_agora_token'),
    path('test/', views.test_call_setup, name='test_call_setup'),
]
