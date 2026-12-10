from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('contas/', include('contas.urls')),
    path('contas/', include('django.contrib.auth.urls')),  # login, logout, etc.
    path('', include('vocabulario.urls')),
]
