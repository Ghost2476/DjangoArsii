from django.urls import path
from . import views

app_name = 'user_panel'

urlpatterns = [
    path('',                     views.home,          name='home'),
    path('events/',              views.events_list,   name='events_list'),
    path('members/',             views.members_list,  name='members_list'),
    path('collabs/',             views.collabs_list,  name='collabs_list'),
    path('budget/',              views.budget_view,   name='budget'),
    path('media/',               views.media_list,    name='media_list'),
    path('media/upload/',        views.media_upload,  name='media_upload'),
    path('media/<int:pk>/',      views.media_detail,  name='media_detail'),
    path('planning/',            views.planning,      name='planning'),
    path('forms/',               views.forms_view,    name='forms'),
    path('profile/',             views.profile,       name='profile'),
    path('settings/',            views.settings_view, name='settings'),
]
