from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('',                              views.dashboard,        name='dashboard'),
    path('users/',                        views.users_list,       name='users_list'),
    path('users/create/',                 views.user_create,      name='user_create'),
    path('users/<int:pk>/',               views.user_detail,      name='user_detail'),
    path('users/<int:pk>/toggle/',        views.user_toggle,      name='user_toggle'),
    path('users/<int:pk>/password/',      views.user_password,    name='user_password'),
    path('events/',                       views.events_list,      name='events_list'),
    path('events/create/',                views.event_create,     name='event_create'),
    path('events/<int:pk>/',              views.event_detail,     name='event_detail'),
    path('events/<int:pk>/delete/',       views.event_delete,     name='event_delete'),
    path('members/',                      views.members_list,     name='members_list'),
    path('members/create/',               views.member_create,    name='member_create'),
    path('collabs/',                      views.collabs_list,     name='collabs_list'),
    path('collabs/create/',               views.collab_create,    name='collab_create'),
    path('media/',                        views.media_list,       name='media_list'),
    path('media/create/',                 views.media_create,     name='media_create'),
    path('media/<int:pk>/',               views.media_detail,     name='media_detail'),
    path('media/<int:pk>/edit/',          views.media_edit,       name='media_edit'),
    path('media/<int:pk>/delete/',        views.media_delete,     name='media_delete'),
    path('budget/',                       views.budget_overview,  name='budget_overview'),
    path('settings/',                     views.settings_view,    name='settings'),
]
