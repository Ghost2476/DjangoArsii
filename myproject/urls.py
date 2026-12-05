from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/login/', permanent=False)),
    path('', include('accounts.urls', namespace='accounts')),
    path('admin-panel/', include('admin_panel.urls', namespace='admin_panel')),
    path('dashboard/', include('user_panel.urls', namespace='user_panel')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
