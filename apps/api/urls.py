from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    APIRootView,
    ApplicationViewSet,
    ChatbotAPIView,
    JobViewSet,
    LoginAPIView,
    NotificationViewSet,
    RegisterAPIView,
    ResumeUploadAPIView,
)

router = DefaultRouter()
router.register(r'jobs', JobViewSet, basename='job')
router.register(r'applications', ApplicationViewSet, basename='application')
router.register(r'notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    path('', APIRootView.as_view(), name='api-root'),
    path('register/', RegisterAPIView.as_view(), name='api-register'),
    path('login/', LoginAPIView.as_view(), name='api-login'),
    path('resume/upload/', ResumeUploadAPIView.as_view(), name='api-resume-upload'),
    path('chatbot/', ChatbotAPIView.as_view(), name='api-chatbot'),
    path('', include(router.urls)),
]
