from django.contrib import admin
from django.urls import path, include, re_path
from core import views as core_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    re_path(r'^media/(?P<path>.*)$', core_views.serve_media, name='serve_media'),
]
