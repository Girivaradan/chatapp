from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.http import JsonResponse
from .models import CustomUser, Message
from .forms import RegisterForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('user_list')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.last_seen = timezone.now()
            user.save()
            login(request, user)
            return redirect('user_list')
    else:
        form = RegisterForm()
    return render(request, 'chat/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('user_list')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            user.last_seen = timezone.now()
            user.save()
            login(request, user)
            return redirect('user_list')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'chat/login.html')


@login_required
def logout_view(request):
    request.user.is_online = False
    request.user.last_seen = timezone.now()
    request.user.save()
    logout(request)
    return redirect('login')


@login_required
def user_list_view(request):
    # Only update last_seen, NOT is_online (online = only in chat)
    CustomUser.objects.filter(id=request.user.id).update(
        last_seen=timezone.now()
    )
    users = CustomUser.objects.exclude(id=request.user.id).order_by('username')
    return render(request, 'chat/user_list.html', {'users': users})


@login_required
def user_list_api(request):
    users = CustomUser.objects.exclude(id=request.user.id).order_by('username')
    data = []
    for u in users:
        if u.is_online:
            status = 'Online'
        else:
            from .templatetags.chat_filters import time_ago
            status = 'Last seen ' + time_ago(u.last_seen)
        data.append({
            'id': u.id,
            'username': u.username,
            'initial': u.username[0].upper() if u.username else '?',
            'is_online': u.is_online,
            'status': status,
        })
    return JsonResponse({'users': data})


@login_required
def user_status_api(request, user_id):
    u = get_object_or_404(CustomUser, id=user_id)
    if u.is_online:
        status = 'Online'
    else:
        from .templatetags.chat_filters import time_ago
        status = 'Last seen ' + time_ago(u.last_seen)
    return JsonResponse({
        'is_online': u.is_online,
        'status': status,
    })


@login_required
def chat_view(request, user_id):
    other_user = get_object_or_404(CustomUser, id=user_id)
    if other_user == request.user:
        return redirect('user_list')

    # get all messages between these two users
    chat_messages = Message.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).order_by('timestamp')

    # mark incoming unread msgs as read
    Message.objects.filter(
        sender=other_user, receiver=request.user, is_read=False
    ).update(is_read=True)

    context = {
        'other_user': other_user,
        'chat_messages': chat_messages,
    }
    return render(request, 'chat/chat.html', context)
