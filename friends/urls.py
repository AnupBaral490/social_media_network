from django.urls import path
from . import views

app_name = 'friends'

urlpatterns = [
    path('users/', views.user_list, name='user_list'),
    path('send_request/<int:user_id>/', views.send_friend_request, name='send_request'),
    path('accept_request/<int:request_id>/', views.accept_friend_request, name='accept_request'),
    path('reject_request/<int:request_id>/', views.reject_friend_request, name='reject_request'),
    path('friends/', views.friend_list, name='friend_list'),
    path('profile/<int:user_id>/', views.user_profile, name='user_profile'),
]


