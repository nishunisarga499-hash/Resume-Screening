from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status, viewsets
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from ai_engine.chatbot import get_chatbot_response
from apps.applications.models import Application
from apps.applications.serializers import ApplicationCreateSerializer, ApplicationSerializer
from apps.candidates.models import CandidateProfile, Resume
from apps.candidates.serializers import ResumeUploadSerializer
from apps.common.permissions import IsCandidate, IsRecruiterOrAdmin
from apps.jobs.models import Job
from apps.jobs.serializers import JobListSerializer, JobSerializer
from apps.notifications.models import Notification
from apps.notifications.serializers import NotificationSerializer
from apps.users.serializers import RegisterSerializer, UserSerializer

User = get_user_model()


class APIRootView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response({
            'name': 'AI Resume Screening System API',
            'version': 'v1',
            'docs': '/api/docs/',
            'endpoints': {
                'register': '/api/register/',
                'login': '/api/login/',
                'jobs': '/api/jobs/',
                'applications': '/api/applications/',
                'resume_upload': '/api/resume/upload/',
                'chatbot': '/api/chatbot/',
                'notifications': '/api/notifications/',
            },
        })


class RegisterAPIView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginAPIView(TokenObtainPairView):
    permission_classes = [permissions.AllowAny]


class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.select_related('company', 'recruiter').prefetch_related('required_skills')
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        if self.action == 'list':
            return JobListSerializer
        return JobSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_authenticated and self.request.user.role == 'recruiter':
            if self.action in ('update', 'partial_update', 'destroy'):
                return qs.filter(recruiter=self.request.user)
        skill = self.request.query_params.get('skill')
        if skill:
            qs = qs.filter(required_skills__name__icontains=skill)
        location = self.request.query_params.get('location')
        if location:
            qs = qs.filter(location__icontains=location)
        if self.request.query_params.get('fresher', '').lower() in ('1', 'true', 'yes'):
            qs = qs.filter(experience_required=0)
        return qs.filter(is_active=True).distinct()

    def perform_create(self, serializer):
        serializer.save(recruiter=self.request.user)


class ApplicationViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationCreateSerializer
        return ApplicationSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Application.objects.select_related(
            'candidate', 'job', 'job__company', 'resume',
        )
        if user.role == 'candidate':
            return qs.filter(candidate__user=user)
        if user.role == 'recruiter':
            return qs.filter(job__recruiter=user)
        return qs

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        if self.request.user.role == 'candidate':
            ctx['candidate'] = CandidateProfile.objects.get(user=self.request.user)
        return ctx

    def create(self, request, *args, **kwargs):
        if request.user.role != 'candidate':
            return Response({'detail': 'Only candidates can apply to jobs.'}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)


class ResumeUploadAPIView(generics.CreateAPIView):
    serializer_class = ResumeUploadSerializer
    permission_classes = [IsCandidate]
    parser_classes = [MultiPartParser, FormParser]

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['candidate'] = CandidateProfile.objects.get(user=self.request.user)
        return ctx

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        resume = serializer.save()
        return Response(ResumeUploadSerializer(resume).data, status=status.HTTP_201_CREATED)


class ChatbotAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        message = request.data.get('message', '')
        response = get_chatbot_response(message)
        return Response({'message': message, 'response': response})


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        notification = self.get_object()
        if 'is_read' in request.data:
            notification.is_read = request.data['is_read']
            notification.save(update_fields=['is_read'])
        return Response(NotificationSerializer(notification).data)
