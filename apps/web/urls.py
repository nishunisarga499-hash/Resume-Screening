from django.urls import path

from . import views

app_name = 'web'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('register/', views.register_view, name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('password-reset/', views.CustomPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', views.CustomPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', views.CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', views.CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),

    # Candidate
    path('candidate/', views.candidate_dashboard, name='candidate_dashboard'),
    path('candidate/profile/', views.candidate_profile, name='candidate_profile'),
    path('candidate/resume/upload/', views.resume_upload, name='resume_upload'),
    path('candidate/resume/history/', views.resume_history, name='resume_history'),
    path('candidate/jobs/', views.candidate_jobs, name='candidate_jobs'),
    path('candidate/jobs/<int:job_id>/apply/', views.apply_job, name='apply_job'),
    path('candidate/applications/', views.candidate_applications, name='candidate_applications'),
    path('candidate/chatbot/', views.chatbot_view, name='chatbot'),
    path('notifications/', views.notifications_view, name='notifications'),

    # Recruiter
    path('recruiter/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('recruiter/company/', views.recruiter_company, name='recruiter_company'),
    path('recruiter/jobs/', views.job_list, name='job_list'),
    path('recruiter/jobs/create/', views.job_create, name='job_create'),
    path('recruiter/jobs/<int:pk>/edit/', views.job_edit, name='job_edit'),
    path('recruiter/jobs/<int:pk>/delete/', views.job_delete, name='job_delete'),
    path('recruiter/applicants/', views.applicants_view, name='applicants_all'),
    path('recruiter/applicants/<int:job_id>/', views.applicants_view, name='applicants'),
    path('recruiter/interview/<int:application_id>/', views.schedule_interview, name='schedule_interview'),
    path('recruiter/export/<str:format_type>/', views.export_report, name='export_report'),

    # Admin
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/admin/users/', views.admin_users, name='admin_users'),
    path('dashboard/admin/skills/', views.admin_skills, name='admin_skills'),
    path('dashboard/admin/jobs/', views.admin_jobs, name='admin_jobs'),
    path('dashboard/admin/notifications/', views.admin_notifications, name='admin_notifications'),
]
