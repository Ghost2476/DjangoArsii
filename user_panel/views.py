from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from .models import Member, Event, Collaboration, MediaFile

@login_required
def home(request):
    from django.db.models import Sum
    return render(request, 'user_panel/home.html', {
        'event_count':    Event.objects.count(),
        'member_count':   Member.objects.filter(status='active').count(),
        'collab_count':   Collaboration.objects.count(),
        'total_budget':   Event.objects.aggregate(t=Sum('budget'))['t'] or 0,
        'recent_events':  Event.objects.order_by('-date')[:5],
        'recent_members': Member.objects.order_by('-id')[:5],
    })

@login_required
def events_list(request):
    return render(request, 'user_panel/events.html', {
        'events': Event.objects.order_by('-date')
    })

@login_required
def members_list(request):
    return render(request, 'user_panel/members.html', {
        'members': Member.objects.order_by('last_name')
    })

@login_required
def collabs_list(request):
    return render(request, 'user_panel/collabs.html', {
        'collabs': Collaboration.objects.select_related('event').order_by('-date')
    })

@login_required
def budget_view(request):
    qs = Event.objects.order_by('date')
    return render(request, 'user_panel/budget.html', {
        'events': qs,
        'total_budget': qs.aggregate(t=Sum('budget'))['t'] or 0,
    })

@login_required
def media_list(request):
    return render(request, 'user_panel/media.html', {
        'media_files': MediaFile.objects.order_by('-date')
    })

@login_required
def media_upload(request):
    if request.method == 'POST':
        p = request.POST
        event_id = p.get('event')
        media = MediaFile(
            type=p.get('type'),
            date=p.get('date'),
            event=get_object_or_404(Event, pk=event_id) if event_id else None,
        )
        if request.FILES.get('file'):
            media.file     = request.FILES['file']
            media.filename = request.FILES['file'].name
        else:
            media.filename = p.get('filename', '')
        media.save()
        messages.success(request, 'Media uploaded successfully.')
        return redirect('user_panel:media_list')
    return render(request, 'user_panel/media_upload.html', {
        'events': Event.objects.all()
    })

@login_required
def media_detail(request, pk):
    return render(request, 'user_panel/media_detail.html', {
        'media': get_object_or_404(MediaFile, pk=pk)
    })

@login_required
def planning(request):
    return render(request, 'user_panel/planning.html', {
        'events': Event.objects.order_by('date')
    })

@login_required
def forms_view(request):
    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'member':
            Member.objects.create(
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
                role=request.POST.get('role', ''),
                email=request.POST.get('email', ''),
                department=request.POST.get('department', ''),
                status=request.POST.get('status', 'active'),
            )
            messages.success(request, 'Member added.')

        elif form_type == 'event':
            Event.objects.create(
                title=request.POST.get('title'),
                date=request.POST.get('date'),
                budget=request.POST.get('budget') or 0,
                type=request.POST.get('type'),
                status=request.POST.get('status'),
                description=request.POST.get('description', ''),
            )
            messages.success(request, 'Event created.')

        elif form_type == 'collab':
            event_id = request.POST.get('event')
            Collaboration.objects.create(
                event=get_object_or_404(Event, pk=event_id),
                partner_club=request.POST.get('partner_club'),
                type=request.POST.get('collab_type'),
                date=request.POST.get('collab_date'),
            )
            messages.success(request, 'Collaboration logged.')

        elif form_type == 'media':
            event_id = request.POST.get('media_event')
            media = MediaFile(
                type=request.POST.get('media_type'),
                date=request.POST.get('media_date'),
                event=get_object_or_404(Event, pk=event_id) if event_id else None,
            )
            if request.FILES.get('file'):
                media.file     = request.FILES['file']
                media.filename = request.FILES['file'].name
            media.save()
            messages.success(request, 'Media uploaded.')

        return redirect('user_panel:forms')

    return render(request, 'user_panel/forms.html', {
        'events':  Event.objects.all(),
        'members': Member.objects.all(),
    })

@login_required
def profile(request):
    if request.method == 'POST':
        u = request.user
        u.first_name = request.POST.get('first_name', u.first_name)
        u.last_name  = request.POST.get('last_name',  u.last_name)
        u.email      = request.POST.get('email',      u.email)
        u.save()
        messages.success(request, 'Profile updated.')
        return redirect('user_panel:profile')
    return render(request, 'user_panel/profile.html')

@login_required
def settings_view(request):
    if request.method == 'POST':
        u = request.user
        p1, p2 = request.POST.get('password1',''), request.POST.get('password2','')
        if p1 and p1 == p2:
            u.set_password(p1)
            u.save()
            messages.success(request, 'Password updated. Please log in again.')
            return redirect('accounts:login')
        else:
            messages.error(request, 'Passwords do not match.')
    return render(request, 'user_panel/settings.html')
