from rest_framework import serializers

from .models import Application


class ApplicationSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source='candidate.full_name', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    company_name = serializers.CharField(source='job.company.name', read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'candidate', 'candidate_name', 'resume', 'job', 'job_title',
            'company_name', 'match_score', 'rank', 'status', 'ats_breakdown',
            'feedback', 'created_at',
        ]
        read_only_fields = ['match_score', 'rank', 'ats_breakdown', 'created_at']


class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ['job', 'resume']

    def validate(self, data):
        candidate = self.context['candidate']
        if Application.objects.filter(candidate=candidate, job=data['job']).exists():
            raise serializers.ValidationError('You have already applied to this job.')
        resume = data.get('resume') or candidate.resumes.filter(is_active=True).first()
        if not resume:
            raise serializers.ValidationError('Please upload a resume before applying.')
        if resume.candidate_id != candidate.id:
            raise serializers.ValidationError('Invalid resume selected.')
        data['resume'] = resume
        return data

    def create(self, validated_data):
        from apps.applications.services import score_application

        application = Application.objects.create(
            candidate=self.context['candidate'],
            **validated_data,
        )
        score_application(application)
        return application
