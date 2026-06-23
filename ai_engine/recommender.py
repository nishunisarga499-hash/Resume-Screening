class JobRecommender:
    """Job recommendations, missing skills, and resume improvement tips."""

    CERTIFICATION_MAP = {
        'python': ['Python Institute PCAP', 'Google IT Automation with Python'],
        'aws': ['AWS Solutions Architect', 'AWS Developer Associate'],
        'azure': ['Azure Fundamentals AZ-900', 'Azure Administrator AZ-104'],
        'docker': ['Docker Certified Associate'],
        'kubernetes': ['CKA - Certified Kubernetes Administrator'],
        'machine learning': ['Google ML Engineer', 'AWS ML Specialty'],
        'data science': ['IBM Data Science Professional', 'Google Data Analytics'],
        'java': ['Oracle Certified Java Programmer'],
        'react': ['Meta Front-End Developer'],
        'django': ['Django Web Development Certification'],
    }

    def detect_missing_skills(self, resume_skills: list, job_skills: list) -> list:
        resume_set = {s.lower().strip() for s in (resume_skills or [])}
        missing = []
        for skill in job_skills or []:
            skill_lower = skill.lower().strip()
            if not any(skill_lower in rs or rs in skill_lower for rs in resume_set):
                missing.append(skill)
        return missing

    def resume_improvement_tips(self, parsed_data: dict, ats_breakdown: dict) -> list:
        tips = []
        if ats_breakdown.get('contact_info', 0) < 15:
            tips.append('Add a professional email and phone number at the top of your resume.')
        if ats_breakdown.get('education_section', 0) < 8:
            tips.append('Include a dedicated Education section with degree, institution, and graduation year.')
        if ats_breakdown.get('experience_section', 0) < 15:
            tips.append('Expand your Experience section with quantifiable achievements and action verbs.')
        if ats_breakdown.get('skills_match', 0) < 20:
            tips.append('Add a Skills section listing technologies relevant to your target roles.')
        if ats_breakdown.get('linkedin', 0) == 0:
            tips.append('Add your LinkedIn profile URL to improve recruiter discoverability.')
        if ats_breakdown.get('github', 0) == 0:
            tips.append('Include a GitHub link to showcase your projects and code quality.')
        if not parsed_data.get('parsed_text'):
            tips.append('Your resume could not be parsed. Ensure the file is not scanned as an image-only PDF.')
        if len(tips) == 0:
            tips.append('Your resume looks strong! Consider tailoring keywords for each job application.')
        return tips

    def certification_recommendations(self, missing_skills: list) -> list:
        certs = []
        for skill in missing_skills:
            skill_lower = skill.lower()
            for key, cert_list in self.CERTIFICATION_MAP.items():
                if key in skill_lower:
                    certs.extend(cert_list)
        return list(dict.fromkeys(certs))[:5]

    def recommend_jobs(self, candidate_skills: list, jobs: list, top_n: int = 5) -> list:
        from ai_engine.matcher import ResumeMatcher

        matcher = ResumeMatcher()
        recommendations = []
        for job in jobs:
            job_skills = job.get('required_skills', [])
            skill_score = matcher.skill_match_score(candidate_skills, job_skills)
            recommendations.append({
                'job_id': job.get('id'),
                'title': job.get('title'),
                'company': job.get('company'),
                'location': job.get('location', ''),
                'match_percentage': round(skill_score * 100, 1),
                'missing_skills': self.detect_missing_skills(candidate_skills, job_skills),
            })
        recommendations.sort(key=lambda x: x['match_percentage'], reverse=True)
        return recommendations[:top_n]
