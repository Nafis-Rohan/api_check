from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CheckResultViewSet, MonitoredEndpointViewSet, RunChecksView

router = DefaultRouter()
router.register(r'endpoints', MonitoredEndpointViewSet)
router.register(r'checks', CheckResultViewSet)

urlpatterns = [
    path('run-checks/', RunChecksView.as_view(), name='run-checks'),
    path('', include(router.urls)),
]
