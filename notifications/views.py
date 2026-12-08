from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from .models import Notification


@login_required(login_url='login')
def notification_list(request):
    """
    Dedicated notifications center page.
    Supports filtering by status: 'all', 'unread', 'read'.
    """
    status_filter = request.GET.get('status', 'all')
    queryset = Notification.objects.filter(user=request.user)

    if status_filter == 'unread':
        queryset = queryset.filter(is_read=False)
    elif status_filter == 'read':
        queryset = queryset.filter(is_read=True)

    notifications = queryset.order_by('-created_at')
    total_count = Notification.objects.filter(user=request.user).count()
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()

    context = {
        'notifications': notifications,
        'status_filter': status_filter,
        'total_count': total_count,
        'unread_count': unread_count,
    }
    return render(request, 'notifications/notification_list.html', context)


@login_required(login_url='login')
def mark_as_read(request, pk):
    """Marks a single notification as read (supports regular HTTP redirect or AJAX/JSON)."""
    notif = get_object_or_404(Notification, id=pk, user=request.user)
    notif.is_read = True
    notif.save()

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or 'application/json' in request.headers.get('Accept', '')
    if is_ajax:
        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
        return JsonResponse({'status': 'success', 'unread_count': unread_count})

    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or 'dashboard'
    return redirect(next_url)


@login_required(login_url='login')
def mark_all_as_read(request):
    """Marks all notifications for the user as read."""
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or 'application/json' in request.headers.get('Accept', '')
    if is_ajax:
        return JsonResponse({'status': 'success', 'unread_count': 0})

    messages.success(request, 'All notifications marked as read.')
    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or 'dashboard'
    return redirect(next_url)


@login_required(login_url='login')
def delete_notification(request, pk):
    """Deletes a single notification."""
    notif = get_object_or_404(Notification, id=pk, user=request.user)
    notif.delete()

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or 'application/json' in request.headers.get('Accept', '')
    if is_ajax:
        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
        return JsonResponse({'status': 'success', 'unread_count': unread_count})

    messages.success(request, 'Notification deleted.')
    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or 'dashboard'
    return redirect(next_url)


@login_required(login_url='login')
def clear_all_read(request):
    """Deletes all already-read notifications for the user."""
    Notification.objects.filter(user=request.user, is_read=True).delete()
    messages.success(request, 'Cleared all read notifications.')
    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or 'dashboard'
    return redirect(next_url)
