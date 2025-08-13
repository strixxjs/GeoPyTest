from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from firms.views import FirmViewSet, list_states, list_boroughs

router = DefaultRouter()
router.register(r'firms', FirmViewSet, basename='firms')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/firms/states/', list_states),
    path('api/firms/boroughs/', list_boroughs),
]
