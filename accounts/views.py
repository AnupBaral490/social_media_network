from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import User
from .forms import SignUpForm
from posts.models import Post, Like


class SignUpView(CreateView):
    model = User
    form_class = SignUpForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('posts:home')

    def form_valid(self, form):
        response = super().form_valid(form)
        username = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password1')
        user = authenticate(username=username, password=password)
        if user:
            login(self.request, user)
            messages.success(self.request, f'Welcome, {username}!')
        return response


def login_view(request):
    if request.user.is_authenticated:
        return redirect('posts:home')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('posts:home')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully!')
    return redirect('accounts:login')


@login_required
def profile(request):
    user = request.user
    posts = Post.objects.filter(author=user).order_by('-created_at')
    user_likes = set(Like.objects.filter(user=user).values_list('post_id', flat=True))
    
    # Get statistics
    total_posts = posts.count()
    total_likes = Like.objects.filter(post__author=user).count()
    total_friends = 0
    
    from friends.models import Friendship
    from django.db.models import Q
    friendships = Friendship.objects.filter(Q(user1=user) | Q(user2=user))
    total_friends = friendships.count()
    
    if request.method == 'POST':
        from .forms import ProfileUpdateForm
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=user)
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        from .forms import ProfileUpdateForm
        profile_form = ProfileUpdateForm(instance=user)
    
    context = {
        'user': user,
        'posts': posts,
        'user_likes': user_likes,
        'total_posts': total_posts,
        'total_likes': total_likes,
        'total_friends': total_friends,
        'profile_form': profile_form,
    }
    return render(request, 'accounts/profile.html', context)


def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('accounts:login')
