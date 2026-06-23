from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ResumeMatcher:
    """TF-IDF and skill-based resume-to-job matching."""

    WEIGHT_SKILL = 0.40
    WEIGHT_SIMILARITY = 0.30
    WEIGHT_EXPERIENCE = 0.20
    WEIGHT_ATS = 0.10

    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)

    def normalize_skills(self, skills) -> set:
        if not skills:
            return set()
        if isinstance(skills, str):
            skills = [s.strip() for s in skills.split(',') if s.strip()]
        return {s.lower().strip() for s in skills if s}

    def skill_match_score(self, resume_skills, job_skills) -> float:
        resume_set = self.normalize_skills(resume_skills)
        job_set = self.normalize_skills(job_skills)
        if not job_set:
            return 0.5 if resume_set else 0.0
        if not resume_set:
            return 0.0
        matched = resume_set & job_set
        partial = sum(
            1 for js in job_set
            if any(js in rs or rs in js for rs in resume_set)
        )
        score = max(len(matched), partial) / len(job_set)
        return min(1.0, score)

    def resume_similarity(self, resume_text: str, job_description: str) -> float:
        if not resume_text or not job_description:
            return 0.0
        try:
            matrix = self.vectorizer.fit_transform([resume_text, job_description])
            sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
            return float(max(0.0, min(1.0, sim)))
        except ValueError:
            return 0.0

    def experience_match_score(self, candidate_years: int, required_years: int) -> float:
        if required_years <= 0:
            return 1.0
        if candidate_years >= required_years:
            return 1.0
        return max(0.0, candidate_years / required_years)

    def compute_match_score(
        self,
        resume_text: str,
        resume_skills,
        job_description: str,
        job_skills,
        candidate_experience: int = 0,
        required_experience: int = 0,
        ats_score: float = 0.0,
    ) -> dict:
        skill_score = self.skill_match_score(resume_skills, job_skills)
        similarity = self.resume_similarity(resume_text, job_description)
        exp_score = self.experience_match_score(candidate_experience, required_experience)
        ats_normalized = min(1.0, max(0.0, ats_score / 100.0))

        final = (
            skill_score * self.WEIGHT_SKILL
            + similarity * self.WEIGHT_SIMILARITY
            + exp_score * self.WEIGHT_EXPERIENCE
            + ats_normalized * self.WEIGHT_ATS
        )

        return {
            'match_score': round(final * 100, 2),
            'skill_match': round(skill_score * 100, 2),
            'resume_similarity': round(similarity * 100, 2),
            'experience_match': round(exp_score * 100, 2),
            'ats_component': round(ats_normalized * 100, 2),
        }

    def rank_applications(self, applications: list) -> list:
        sorted_apps = sorted(applications, key=lambda a: a.get('match_score', 0), reverse=True)
        for idx, app in enumerate(sorted_apps, start=1):
            app['rank'] = idx
        return sorted_apps
