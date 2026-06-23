"""Rule-based career advice chatbot for candidates."""

RESPONSES = {
    'resume': (
        'To improve your resume: use clear section headings, quantify achievements, '
        'tailor keywords to each job, and keep it to 1-2 pages. Upload your resume '
        'to get an ATS score and personalized tips on your dashboard.'
    ),
    'interview': (
        'Interview tips: research the company, prepare STAR-method answers, '
        'practice common technical questions, and prepare thoughtful questions for the interviewer.'
    ),
    'skills': (
        'Focus on in-demand skills for your target role. Check recommended jobs on your '
        'dashboard to see which skills employers are looking for, and consider certifications '
        'for gaps in your profile.'
    ),
    'ats': (
        'ATS (Applicant Tracking System) scores measure how well your resume is parsed. '
        'Include contact info, education, experience, and a skills section. Add LinkedIn, '
        'GitHub, and portfolio links for bonus points.'
    ),
    'salary': (
        'Research salary ranges on Glassdoor and LinkedIn for your role and location. '
        'Factor in your experience level and negotiate based on total compensation, not just base salary.'
    ),
    'career': (
        'Define your career goals, build relevant skills, network actively, and apply to roles '
        'where your experience aligns. Use our job recommendations to find good matches.'
    ),
    'default': (
        'I can help with resume tips, interview preparation, skill development, ATS optimization, '
        'and career advice. Try asking about "resume", "interview", "skills", or "ATS".'
    ),
}


def get_chatbot_response(message: str) -> str:
    message_lower = (message or '').lower()
    for keyword, response in RESPONSES.items():
        if keyword != 'default' and keyword in message_lower:
            return response
    if 'hello' in message_lower or 'hi' in message_lower:
        return 'Hello! I am your career advice assistant. Ask me about resumes, interviews, skills, or ATS optimization.'
    if 'thank' in message_lower:
        return 'You are welcome! Good luck with your job search.'
    return RESPONSES['default']
