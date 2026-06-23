from rest_framework import serializers

from apps.jobs.models import Skill
from .models import CandidateProfile, Resume


class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = [
            'id', 'file', 'parsed_text', 'parsed_skills', 'parsed_name', 'parsed_email',
            'parsed_phone', 'parsed_education', 'parsed_experience', 'version',
            'uploaded_at', 'is_active', 'is_processed',
        ]
        read_only_fields = [
            'parsed_text', 'parsed_skills', 'parsed_name', 'parsed_email', 'parsed_phone',
            'parsed_education', 'parsed_experience', 'version', 'uploaded_at', 'is_processed',
        ]


class CandidateProfileSerializer(serializers.ModelSerializer):
    skills = serializers.SlugRelatedField(many=True, slug_field='name', read_only=True)
    skill_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Skill.objects.all(), source='skills', write_only=True, required=False
    )
    resumes = ResumeSerializer(many=True, read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = CandidateProfile
        fields = [
            'id', 'username', 'full_name', 'email', 'phone', 'degree', 'college',
            'experience', 'github_link', 'linkedin_link', 'portfolio_link',
            'skills', 'skill_ids', 'ats_score', 'resumes', 'created_at',
        ]
        read_only_fields = ['ats_score', 'created_at']


class ResumeUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ['file']

    def validate_file(self, value):
        ext = value.name.rsplit('.', 1)[-1].lower()
        allowed = ['pdf', 'docx']
        if ext not in allowed:
            raise serializers.ValidationError('Only PDF and DOCX files are allowed.')
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError('File size must be under 10MB.')
        return value

    def create(self, validated_data):
        candidate = self.context['candidate']
        last = candidate.resumes.order_by('-version').first()
        version = (last.version + 1) if last else 1
        candidate.resumes.update(is_active=False)
        resume = Resume.objects.create(
            candidate=candidate,
            version=version,
            is_active=True,
            **validated_data,
        )
        from apps.candidates.tasks import enqueue_resume_processing
        enqueue_resume_processing(resume.id)
        return resume
