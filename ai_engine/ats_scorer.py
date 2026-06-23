class ATSScorer:
    """Generate detailed ATS breakdown scores (max 100)."""

    BREAKDOWN_KEYS = [
        'contact_info',
        'education_section',
        'experience_section',
        'skills_match',
        'linkedin',
        'github',
        'portfolio',
    ]

    MAX_SCORES = {
        'contact_info': 20,
        'education_section': 10,
        'experience_section': 20,
        'skills_match': 35,
        'linkedin': 5,
        'github': 5,
        'portfolio': 5,
    }

    def score(
        self,
        parsed_data: dict,
        profile_data: dict = None,
        job_skills: list = None,
    ) -> dict:
        profile_data = profile_data or {}
        breakdown = {
            'contact_info': self._score_contact(parsed_data, profile_data),
            'education_section': self._score_education(parsed_data, profile_data),
            'experience_section': self._score_experience(parsed_data, profile_data),
            'skills_match': self._score_skills(parsed_data, profile_data, job_skills),
            'linkedin': self._score_link(profile_data.get('linkedin_link', '')),
            'github': self._score_link(profile_data.get('github_link', '')),
            'portfolio': self._score_link(profile_data.get('portfolio_link', '')),
        }
        total = sum(breakdown.values())
        breakdown['total'] = total
        return breakdown

    def _score_contact(self, parsed: dict, profile: dict) -> int:
        score = 0
        if parsed.get('parsed_email') or profile.get('email'):
            score += 10
        if parsed.get('parsed_phone') or profile.get('phone'):
            score += 10
        return min(self.MAX_SCORES['contact_info'], score)

    def _score_education(self, parsed: dict, profile: dict) -> int:
        if parsed.get('parsed_education') or profile.get('degree') or profile.get('college'):
            return self.MAX_SCORES['education_section']
        return 0

    def _score_experience(self, parsed: dict, profile: dict) -> int:
        if parsed.get('parsed_experience') or profile.get('experience', 0) > 0:
            return self.MAX_SCORES['experience_section']
        return 5 if parsed.get('parsed_text') else 0

    def _score_skills(self, parsed: dict, profile: dict, job_skills: list) -> int:
        resume_skills = set(s.lower() for s in (parsed.get('parsed_skills') or []))
        profile_skills = profile.get('skills', [])
        if isinstance(profile_skills, str):
            profile_skills = [s.strip() for s in profile_skills.split(',')]
        resume_skills.update(s.lower() for s in profile_skills)

        if not resume_skills:
            return 5

        if not job_skills:
            return min(self.MAX_SCORES['skills_match'], len(resume_skills) * 3)

        job_set = {s.lower() for s in job_skills}
        matched = sum(1 for js in job_set if any(js in rs or rs in js for rs in resume_skills))
        ratio = matched / len(job_set) if job_set else 0
        return int(self.MAX_SCORES['skills_match'] * ratio)

    def _score_link(self, link: str) -> int:
        return self.MAX_SCORES.get('linkedin', 5) if link and link.startswith('http') else 0
