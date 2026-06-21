from django.contrib import admin
from django.urls import include, path

from monitoring.views import dashboard_detail, dashboard_list

urlpatterns = [
    path('', dashboard_list, name='dashboard'),
    path('endpoints/<int:pk>/', dashboard_detail, name='endpoint-detail'),
    path('admin/', admin.site.urls),
    path('api/', include('monitoring.urls')),
]
