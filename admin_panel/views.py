from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Sum
from user_panel.models import Member, Event, Collaboration, MediaFile
import json
User = get_user_model()
is_admin = user_passes_test(lambda u: u.is_staff, login_url='accounts:login')

@login_required
@is_admin
def dashboard(request):
    events = Event.objects.order_by('-date')
    labels  = list(events.values_list('title', flat=True)[:6])
    budgets = list(events.values_list('budget', flat=True)[:6])
    return render(request, 'admin_panel/dashboard.html', {
        'event_count':       Event.objects.count(),
        'member_count':      Member.objects.filter(status='active').count(),
        'collab_count':      Collaboration.objects.count(),
        'total_budget':      Event.objects.aggregate(t=Sum('budget'))['t'] or 0,
        'recent_events':     events[:5],
        'recent_users':      User.objects.order_by('-date_joined')[:5],
        'chart_labels':      json.dumps(labels),
        'chart_budgets':     json.dumps([float(b) for b in budgets]),
        'status_planned':    Event.objects.filter(status='planned').count(),
        'status_inprogress': Event.objects.filter(status='in_progress').count(),
        'status_completed':  Event.objects.filter(status='completed').count(),
    })

@login_required
@is_admin
def users_list(request):
    return render(request, 'admin_panel/users_list.html', {'users': User.objects.order_by('-date_joined')})

@login_required
@is_admin
def user_create(request):
    if request.method == 'POST':
        u = request.POST
        if u.get('password1') != u.get('password2'):
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=u.get('username')).exists():
            messages.error(request, 'Username already taken.')
        else:
            user = User.objects.create_user(
                username=u.get('username'), password=u.get('password1'),
                email=u.get('email', ''), first_name=u.get('first_name', ''),
                last_name=u.get('last_name', ''),
            )
            user.is_staff = u.get('is_staff') == '1'
            user.save()
            messages.success(request, 'User created.')
            return redirect('admin_panel:users_list')
    return render(request, 'admin_panel/user_create.html')

@login_required
@is_admin
def user_detail(request, pk):
    return render(request, 'admin_panel/user_detail.html', {'viewed_user': get_object_or_404(User, pk=pk)})

@login_required
@is_admin
def user_toggle(request, pk):
    if request.method == 'POST':
        u = get_object_or_404(User, pk=pk)
        u.is_active = not u.is_active
        u.save()
        messages.success(request, f"User {'activated' if u.is_active else 'deactivated'}.")
    return redirect('admin_panel:user_detail', pk=pk)

@login_required
@is_admin
def user_password(request, pk):
    if request.method == 'POST':
        u = get_object_or_404(User, pk=pk)
        p1, p2 = request.POST.get('password1', ''), request.POST.get('password2', '')
        if p1 and p1 == p2:
            u.set_password(p1)
            u.save()
            messages.success(request, 'Password updated.')
        else:
            messages.error(request, 'Passwords do not match.')
    return redirect('admin_panel:user_detail', pk=pk)

@login_required
@is_admin
def events_list(request):
    return render(request, 'admin_panel/events_list.html', {'events': Event.objects.order_by('-date')})

@login_required
@is_admin
def event_create(request):
    if request.method == 'POST':
        p = request.POST
        Event.objects.create(
            title=p.get('title'), date=p.get('date'),
            budget=p.get('budget') or 0, type=p.get('type'),
            status=p.get('status'), description=p.get('description', ''),
        )
        messages.success(request, 'Event created.')
        return redirect('admin_panel:events_list')
    return render(request, 'admin_panel/event_create.html')

@login_required
@is_admin
def event_detail(request, pk):
    return render(request, 'admin_panel/event_detail.html', {'event': get_object_or_404(Event, pk=pk)})

@login_required
@is_admin
def event_delete(request, pk):
    if request.method == 'POST':
        get_object_or_404(Event, pk=pk).delete()
        messages.success(request, 'Event deleted.')
    return redirect('admin_panel:events_list')

@login_required
@is_admin
def members_list(request):
    return render(request, 'admin_panel/members_list.html', {'members': Member.objects.order_by('last_name')})

@login_required
@is_admin
def member_create(request):
    if request.method == 'POST':
        p = request.POST
        Member.objects.create(
            first_name=p.get('first_name'), last_name=p.get('last_name'),
            role=p.get('role', ''), email=p.get('email', ''),
            department=p.get('department', ''), status=p.get('status', 'active'),
        )
        messages.success(request, 'Member added.')
        return redirect('admin_panel:members_list')
    return render(request, 'admin_panel/member_create.html')

@login_required
@is_admin
def collabs_list(request):
    return render(request, 'admin_panel/collabs_list.html', {
        'collabs': Collaboration.objects.select_related('event').order_by('-date')
    })

@login_required
@is_admin
def collab_create(request):
    if request.method == 'POST':
        p = request.POST
        Collaboration.objects.create(
            event=get_object_or_404(Event, pk=p.get('event')),
            partner_club=p.get('partner_club'),
            type=p.get('type'), date=p.get('date'),
        )
        messages.success(request, 'Collaboration logged.')
        return redirect('admin_panel:collabs_list')
    return render(request, 'admin_panel/collab_create.html', {'events': Event.objects.all()})

@login_required
@is_admin
def media_list(request):
    return render(request, 'admin_panel/media_list.html', {'media_files': MediaFile.objects.order_by('-date')})

@login_required
@is_admin
def media_create(request):
    if request.method == 'POST':
        p = request.POST
        event_id = p.get('event')
        media = MediaFile(
            type=p.get('type'),
            date=p.get('date'),
            event=get_object_or_404(Event, pk=event_id) if event_id else None,
        )
        if request.FILES.get('file'):
            media.file = request.FILES['file']
            media.filename = request.FILES['file'].name
        else:
            media.filename = p.get('filename', '')
        media.save()
        messages.success(request, 'Media uploaded.')
        return redirect('admin_panel:media_list')
    return render(request, 'admin_panel/media_create.html', {'events': Event.objects.all()})
@login_required
@is_admin
def media_detail(request, pk):
    return render(request, 'admin_panel/media_detail.html', {
        'media': get_object_or_404(MediaFile, pk=pk),
        'events': Event.objects.all(),
    })

@login_required
@is_admin
def media_edit(request, pk):
    media = get_object_or_404(MediaFile, pk=pk)
    if request.method == 'POST':
        p = request.POST
        event_id = p.get('event')
        media.type  = p.get('type', media.type)
        media.date  = p.get('date', media.date)
        media.event = get_object_or_404(Event, pk=event_id) if event_id else None
        if request.FILES.get('file'):
            media.file     = request.FILES['file']
            media.filename = request.FILES['file'].name
        media.save()
        messages.success(request, 'Media updated.')
        return redirect('admin_panel:media_detail', pk=pk)
    return render(request, 'admin_panel/media_edit.html', {
        'media': media,
        'events': Event.objects.all(),
    })

@login_required
@is_admin
def media_delete(request, pk):
    media = get_object_or_404(MediaFile, pk=pk)
    if request.method == 'POST':
        if media.file:
            media.file.delete(save=False)  # delete actual file from disk
        media.delete()
        messages.success(request, 'Media deleted.')
        return redirect('admin_panel:media_list')
    return render(request, 'admin_panel/media_confirm_delete.html', {'media': media})
@login_required
@is_admin
def budget_overview(request):
    qs = Event.objects.order_by('date')
    return render(request, 'admin_panel/budget_overview.html', {
        'events': qs,
        'total_budget': qs.aggregate(t=Sum('budget'))['t'] or 0,
    })

@login_required
@is_admin
def settings_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        u = request.user
        if action == 'profile':
            u.first_name = request.POST.get('first_name', u.first_name)
            u.last_name  = request.POST.get('last_name',  u.last_name)
            u.email      = request.POST.get('email',      u.email)
            u.save()
            messages.success(request, 'Profile updated.')
        elif action == 'password':
            p1, p2 = request.POST.get('password1',''), request.POST.get('password2','')
            if p1 and p1 == p2:
                u.set_password(p1)
                u.save()
                messages.success(request, 'Password updated. Please log in again.')
                return redirect('accounts:login')
            else:
                messages.error(request, 'Passwords do not match.')
        return redirect('admin_panel:settings')
    return render(request, 'admin_panel/settings.html')
