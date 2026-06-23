from rest_framework import serializers

from apps.recruiters.models import Company
from .models import Job, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name']


class JobSerializer(serializers.ModelSerializer):
    required_skills = SkillSerializer(many=True, read_only=True)
    required_skill_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Skill.objects.all(), source='required_skills', write_only=True, required=False
    )
    company_name = serializers.CharField(source='company.name', read_only=True)
    recruiter_name = serializers.CharField(source='recruiter.username', read_only=True)
    application_count = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company', 'company_name', 'description', 'required_skills',
            'required_skill_ids', 'experience_required', 'location', 'recruiter',
            'recruiter_name', 'is_active', 'created_at', 'application_count',
        ]
        read_only_fields = ['recruiter', 'created_at']

    def get_application_count(self, obj):
        return obj.applications.count()

    def create(self, validated_data):
        validated_data['recruiter'] = self.context['request'].user
        return super().create(validated_data)


class JobListSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)
    required_skills = SkillSerializer(many=True, read_only=True)
    is_fresher_friendly = serializers.BooleanField(read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company_name', 'location', 'experience_required',
            'is_fresher_friendly', 'required_skills', 'is_active', 'created_at',
        ]
