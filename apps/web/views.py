import json

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from ai_engine.chatbot import get_chatbot_response
from ai_engine.recommender import JobRecommender
from apps.applications.models import Application
from apps.applications.services import score_application
from apps.candidates.models import CandidateProfile, Resume
from apps.candidates.tasks import enqueue_resume_processing
from apps.jobs.models import Job, Skill
from apps.notifications.models import Notification
from apps.recruiters.models import Company, RecruiterProfile
from apps.recruiters.reports import export_applications_csv, export_applications_pdf
from apps.users.models import User

from .decorators import role_required
from .forms import (
    CandidateProfileForm,
    ChatbotForm,
    CompanyForm,
    InterviewForm,
    JobForm,
    LoginForm,
    RegisterForm,
    ResumeUploadForm,
)


def home(request):
    jobs = Job.objects.filter(is_active=True).select_related('company').order_by('-created_at')[:6]
    fresher_jobs = Job.objects.filter(is_active=True, experience_required=0).select_related('company')[:4]
    return render(request, 'web/home.html', {'jobs': jobs, 'fresher_jobs': fresher_jobs})


def about(request):
    return render(request, 'web/about.html')


class UserLoginView(LoginView):
    template_name = 'web/auth/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        user = self.request.user
        if user.role == 'recruiter':
            return reverse_lazy('web:recruiter_dashboard')
        if user.role == 'admin' or user.is_superuser:
            return reverse_lazy('web:admin_dashboard')
        return reverse_lazy('web:candidate_dashboard')


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('web:home')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('web:home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome aboard.')
            if user.role == 'recruiter':
                return redirect('web:recruiter_dashboard')
            return redirect('web:candidate_dashboard')
    else:
        form = RegisterForm()
    return render(request, 'web/auth/register.html', {'form': form})


class CustomPasswordResetView(PasswordResetView):
    template_name = 'web/auth/password_reset.html'
    email_template_name = 'web/auth/password_reset_email.html'
    success_url = reverse_lazy('web:password_reset_done')


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'web/auth/password_reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'web/auth/password_reset_confirm.html'
    success_url = reverse_lazy('web:password_reset_complete')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'web/auth/password_reset_complete.html'


@login_required
@role_required('candidate')
def candidate_dashboard(request):
    profile = get_object_or_404(CandidateProfile, user=request.user)
    active_resume = profile.resumes.filter(is_active=True).first()
    applications = profile.applications.select_related('job', 'job__company').order_by('-created_at')[:10]
    notifications = request.user.notifications.filter(is_read=False)[:5]

    jobs_qs = Job.objects.filter(is_active=True).select_related('company').prefetch_related('required_skills')
    jobs_data = []
    for job in jobs_qs:
        jobs_data.append({
            'id': job.id,
            'title': job.title,
            'company': job.company.name,
            'location': job.location,
            'required_skills': list(job.required_skills.values_list('name', flat=True)),
        })
    skills = list(profile.skills.values_list('name', flat=True))
    if active_resume and active_resume.parsed_skills:
        skills = list(set(skills + active_resume.parsed_skills))

    recommender = JobRecommender()
    recommendations = recommender.recommend_jobs(skills, jobs_data, top_n=5)

    ats_breakdown = {}
    tips = []
    if active_resume and active_resume.is_processed:
        from ai_engine import ATSScorer
        scorer = ATSScorer()
        ats_breakdown = scorer.score(
            {
                'parsed_text': active_resume.parsed_text,
                'parsed_skills': active_resume.parsed_skills,
                'parsed_education': active_resume.parsed_education,
                'parsed_experience': active_resume.parsed_experience,
            },
            profile_data={
                'email': profile.email,
                'phone': profile.phone,
                'degree': profile.degree,
                'college': profile.college,
                'experience': profile.experience,
                'linkedin_link': profile.linkedin_link,
                'github_link': profile.github_link,
                'portfolio_link': profile.portfolio_link,
                'skills': skills,
            },
        )
        tips = recommender.resume_improvement_tips(
            {'parsed_text': active_resume.parsed_text},
            ats_breakdown,
        )

    return render(request, 'web/candidate/dashboard.html', {
        'profile': profile,
        'active_resume': active_resume,
        'applications': applications,
        'notifications': notifications,
        'recommendations': recommendations,
        'ats_breakdown': ats_breakdown,
        'ats_breakdown_json': json.dumps(ats_breakdown),
        'tips': tips,
        'unread_count': request.user.notifications.filter(is_read=False).count(),
    })


@login_required
@role_required('candidate')
def candidate_profile(request):
    profile = get_object_or_404(CandidateProfile, user=request.user)
    if request.method == 'POST':
        form = CandidateProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('web:candidate_profile')
    else:
        form = CandidateProfileForm(instance=profile)
    return render(request, 'web/candidate/profile.html', {'form': form, 'profile': profile})


@login_required
@role_required('candidate')
def resume_upload(request):
    profile = get_object_or_404(CandidateProfile, user=request.user)
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            last = profile.resumes.order_by('-version').first()
            version = (last.version + 1) if last else 1
            profile.resumes.update(is_active=False)
            resume = form.save(commit=False)
            resume.candidate = profile
            resume.version = version
            resume.is_active = True
            resume.save()
            enqueue_resume_processing(resume.id)
            messages.success(request, f'Resume v{version} uploaded. Processing started.')
            return redirect('web:resume_history')
    else:
        form = ResumeUploadForm()
    return render(request, 'web/candidate/resume_upload.html', {'form': form})


@login_required
@role_required('candidate')
def resume_history(request):
    profile = get_object_or_404(CandidateProfile, user=request.user)
    resumes = profile.resumes.order_by('-uploaded_at')
    return render(request, 'web/candidate/resume_history.html', {'resumes': resumes})


@login_required
@role_required('candidate')
def apply_job(request, job_id):
    profile = get_object_or_404(CandidateProfile, user=request.user)
    job = get_object_or_404(Job, pk=job_id, is_active=True)
    resume = profile.resumes.filter(is_active=True).first()
    if not resume:
        messages.error(request, 'Please upload a resume first.')
        return redirect('web:resume_upload')
    if Application.objects.filter(candidate=profile, job=job).exists():
        messages.warning(request, 'You have already applied to this job.')
    else:
        app = Application.objects.create(candidate=profile, job=job, resume=resume)
        score_application(app)
        messages.success(request, f'Applied to {job.title}! Match score: {app.match_score}%.')
    return redirect('web:candidate_applications')


@login_required
@role_required('candidate')
def candidate_applications(request):
    profile = get_object_or_404(CandidateProfile, user=request.user)
    applications = profile.applications.select_related('job', 'job__company').order_by('-created_at')
    return render(request, 'web/candidate/applications.html', {'applications': applications})


@login_required
@role_required('candidate')
def candidate_jobs(request):
    jobs = Job.objects.filter(is_active=True).select_related('company').prefetch_related('required_skills')
    skill_filter = request.GET.get('skill', '')
    fresher_filter = request.GET.get('fresher', '')
    if skill_filter:
        jobs = jobs.filter(required_skills__name__icontains=skill_filter)
    if fresher_filter == '1':
        jobs = jobs.filter(experience_required=0)
    jobs = jobs.order_by('experience_required', '-created_at')
    return render(request, 'web/candidate/jobs.html', {
        'jobs': jobs,
        'skill_filter': skill_filter,
        'fresher_filter': fresher_filter,
    })


@login_required
@role_required('candidate')
def chatbot_view(request):
    profile = get_object_or_404(CandidateProfile, user=request.user)
    response_text = None
    if request.method == 'POST':
        form = ChatbotForm(request.POST)
        if form.is_valid():
            response_text = get_chatbot_response(form.cleaned_data['message'])
    else:
        form = ChatbotForm()
    return render(request, 'web/candidate/chatbot.html', {'form': form, 'response_text': response_text})


@login_required
@role_required('candidate')
def notifications_view(request):
    notifications = request.user.notifications.order_by('-created_at')
    if request.method == 'POST':
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        messages.success(request, 'All notifications marked as read.')
        return redirect('web:notifications')
    return render(request, 'web/notifications.html', {'notifications': notifications})


@login_required
@role_required('recruiter')
def recruiter_dashboard(request):
    profile = get_object_or_404(RecruiterProfile, user=request.user)
    jobs = Job.objects.filter(recruiter=request.user).annotate(
        app_count=Count('applications'),
    )
    applications = Application.objects.filter(job__recruiter=request.user).select_related(
        'candidate', 'job',
    ).order_by('-match_score')[:20]

    funnel = {
        'pending': Application.objects.filter(job__recruiter=request.user, status='pending').count(),
        'reviewed': Application.objects.filter(job__recruiter=request.user, status='reviewed').count(),
        'shortlisted': Application.objects.filter(job__recruiter=request.user, status='shortlisted').count(),
        'interview': Application.objects.filter(job__recruiter=request.user, status='interview').count(),
        'hired': Application.objects.filter(job__recruiter=request.user, status='hired').count(),
        'rejected': Application.objects.filter(job__recruiter=request.user, status='rejected').count(),
    }

    skill_dist = (
        Skill.objects.filter(jobs__recruiter=request.user)
        .annotate(job_count=Count('jobs'))
        .order_by('-job_count')[:10]
    )

    return render(request, 'web/recruiter/dashboard.html', {
        'profile': profile,
        'jobs': jobs,
        'applications': applications,
        'funnel': funnel,
        'funnel_json': json.dumps(list(funnel.values())),
        'skill_dist': skill_dist,
        'skill_labels_json': json.dumps([s.name for s in skill_dist]),
        'skill_data_json': json.dumps([s.job_count for s in skill_dist]),
        'job_labels_json': json.dumps([j.title[:20] for j in jobs]),
        'job_app_json': json.dumps([j.app_count for j in jobs]),
    })


@login_required
@role_required('recruiter')
def recruiter_company(request):
    profile = get_object_or_404(RecruiterProfile, user=request.user)
    if request.method == 'POST':
        if profile.company:
            form = CompanyForm(request.POST, instance=profile.company)
        else:
            form = CompanyForm(request.POST)
        if form.is_valid():
            company = form.save()
            profile.company = company
            profile.save()
            messages.success(request, 'Company profile saved.')
            return redirect('web:recruiter_company')
    else:
        form = CompanyForm(instance=profile.company) if profile.company else CompanyForm()
    return render(request, 'web/recruiter/company.html', {'form': form, 'profile': profile})


@login_required
@role_required('recruiter')
def job_list(request):
    jobs = Job.objects.filter(recruiter=request.user).select_related('company')
    return render(request, 'web/recruiter/job_list.html', {'jobs': jobs})


@login_required
@role_required('recruiter')
def job_create(request):
    profile = get_object_or_404(RecruiterProfile, user=request.user)
    if not profile.company:
        messages.warning(request, 'Please set up your company profile first.')
        return redirect('web:recruiter_company')
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            form.save_m2m()
            messages.success(request, 'Job created successfully.')
            return redirect('web:job_list')
    else:
        form = JobForm(initial={'company': profile.company})
        form.fields['company'].queryset = Company.objects.filter(pk=profile.company_id)
    return render(request, 'web/recruiter/job_form.html', {'form': form, 'title': 'Create Job'})


@login_required
@role_required('recruiter')
def job_edit(request, pk):
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated.')
            return redirect('web:job_list')
    else:
        form = JobForm(instance=job)
    return render(request, 'web/recruiter/job_form.html', {'form': form, 'title': 'Edit Job', 'job': job})


@login_required
@role_required('recruiter')
def job_delete(request, pk):
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted.')
        return redirect('web:job_list')
    return render(request, 'web/recruiter/job_confirm_delete.html', {'job': job})


@login_required
@role_required('recruiter')
def applicants_view(request, job_id=None):
    if job_id:
        job = get_object_or_404(Job, pk=job_id, recruiter=request.user)
        applications = job.applications.select_related('candidate', 'resume').order_by('rank', '-match_score')
        skill_filter = request.GET.get('skill', '')
        if skill_filter:
            applications = applications.filter(
                Q(candidate__skills__name__icontains=skill_filter)
                | Q(resume__parsed_skills__icontains=skill_filter)
            )
        return render(request, 'web/recruiter/applicants.html', {
            'job': job,
            'applications': applications,
            'skill_filter': skill_filter,
        })
    jobs = Job.objects.filter(recruiter=request.user)
    return render(request, 'web/recruiter/applicants_jobs.html', {'jobs': jobs})


@login_required
@role_required('recruiter')
def schedule_interview(request, application_id):
    application = get_object_or_404(
        Application, pk=application_id, job__recruiter=request.user,
    )
    if request.method == 'POST':
        form = InterviewForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.save()
            application.status = Application.STATUS_INTERVIEW
            application.save(update_fields=['status'])
            Notification.objects.create(
                user=application.candidate.user,
                title='Interview Scheduled',
                message=f'Interview scheduled for {application.job.title} on {interview.date_time}.',
            )
            messages.success(request, 'Interview scheduled.')
            return redirect('web:applicants', job_id=application.job_id)
    else:
        form = InterviewForm()
    return render(request, 'web/recruiter/schedule_interview.html', {
        'form': form,
        'application': application,
    })


@login_required
@role_required('recruiter')
def export_report(request, format_type):
    applications = Application.objects.filter(
        job__recruiter=request.user,
    ).select_related('candidate', 'job', 'job__company').order_by('-match_score')
    job_id = request.GET.get('job')
    if job_id:
        applications = applications.filter(job_id=job_id)
    if format_type == 'csv':
        return export_applications_csv(applications)
    return export_applications_pdf(applications)


@login_required
@role_required('admin')
def admin_dashboard(request):
    stats = {
        'total_users': User.objects.count(),
        'total_recruiters': User.objects.filter(role='recruiter').count(),
        'total_candidates': User.objects.filter(role='candidate').count(),
        'total_jobs': Job.objects.count(),
        'total_applications': Application.objects.count(),
        'total_skills': Skill.objects.count(),
    }
    recent_users = User.objects.order_by('-created_at')[:10]
    return render(request, 'web/admin/dashboard.html', {
        'stats': stats,
        'stats_json': json.dumps(list(stats.values())[:5]),
        'recent_users': recent_users,
    })


@login_required
@role_required('admin')
def admin_users(request):
    users = User.objects.order_by('-created_at')
    role_filter = request.GET.get('role', '')
    if role_filter:
        users = users.filter(role=role_filter)
    return render(request, 'web/admin/users.html', {'users': users, 'role_filter': role_filter})


@login_required
@role_required('admin')
def admin_skills(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            Skill.objects.get_or_create(name=name)
            messages.success(request, f'Skill "{name}" added.')
        return redirect('web:admin_skills')
    skills = Skill.objects.annotate(candidate_count=Count('candidates')).order_by('name')
    return render(request, 'web/admin/skills.html', {'skills': skills})


@login_required
@role_required('admin')
def admin_jobs(request):
    jobs = Job.objects.select_related('company', 'recruiter').order_by('-created_at')
    return render(request, 'web/admin/jobs.html', {'jobs': jobs})


@login_required
@role_required('admin')
def admin_notifications(request):
    notifications = Notification.objects.select_related('user').order_by('-created_at')[:50]
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        title = request.POST.get('title', '').strip()
        message = request.POST.get('message', '').strip()
        if user_id and title and message:
            user = get_object_or_404(User, pk=user_id)
            Notification.objects.create(user=user, title=title, message=message)
            messages.success(request, 'Notification sent.')
        return redirect('web:admin_notifications')
    users = User.objects.filter(is_active=True)
    return render(request, 'web/admin/notifications.html', {
        'notifications': notifications,
        'users': users,
    })
