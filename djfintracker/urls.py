from django.contrib import admin
from django.urls import path, include
from finance.views import LogoutView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('finance.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('logout/', LogoutView.as_view(), name='logout'),
]
