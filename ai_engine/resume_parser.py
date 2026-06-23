import re
from pathlib import Path

import pdfplumber
from docx import Document


COMMON_SKILLS = [
    'python', 'java', 'javascript', 'typescript', 'react', 'angular', 'vue',
    'django', 'flask', 'fastapi', 'node.js', 'nodejs', 'sql', 'postgresql',
    'mysql', 'mongodb', 'redis', 'docker', 'kubernetes', 'aws', 'azure', 'gcp',
    'machine learning', 'deep learning', 'nlp', 'data science', 'pandas', 'numpy',
    'scikit-learn', 'tensorflow', 'pytorch', 'html', 'css', 'bootstrap', 'git',
    'ci/cd', 'agile', 'scrum', 'rest api', 'graphql', 'linux', 'c++', 'c#',
    'ruby', 'go', 'golang', 'spring', 'hibernate', 'excel', 'power bi', 'tableau',
    'communication', 'leadership', 'problem solving', 'project management',
]


class ResumeParser:
    """Extract structured information from PDF and DOCX resumes."""

    EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
    PHONE_PATTERN = re.compile(
        r'(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}'
    )
    EDUCATION_KEYWORDS = ['education', 'degree', 'bachelor', 'master', 'phd', 'university', 'college', 'b.tech', 'b.sc', 'm.sc', 'mba']
    EXPERIENCE_KEYWORDS = ['experience', 'employment', 'work history', 'professional experience', 'career']

    def extract_text(self, file_path: str) -> str:
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix == '.pdf':
            return self._extract_pdf(file_path)
        if suffix in ('.docx', '.doc'):
            return self._extract_docx(file_path)
        raise ValueError(f'Unsupported file format: {suffix}')

    def _extract_pdf(self, file_path: str) -> str:
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        return '\n'.join(text_parts)

    def _extract_docx(self, file_path: str) -> str:
        doc = Document(file_path)
        return '\n'.join(p.text for p in doc.paragraphs if p.text.strip())

    def parse(self, file_path: str) -> dict:
        text = self.extract_text(file_path)
        return {
            'parsed_text': text,
            'parsed_name': self.extract_name(text),
            'parsed_email': self.extract_email(text),
            'parsed_phone': self.extract_phone(text),
            'parsed_skills': self.extract_skills(text),
            'parsed_education': self.extract_education(text),
            'parsed_experience': self.extract_experience(text),
        }

    def extract_email(self, text: str) -> str:
        match = self.EMAIL_PATTERN.search(text)
        return match.group(0) if match else ''

    def extract_phone(self, text: str) -> str:
        for line in text.split('\n')[:30]:
            match = self.PHONE_PATTERN.search(line)
            if match:
                phone = match.group(0).strip()
                if len(re.sub(r'\D', '', phone)) >= 10:
                    return phone
        return ''

    def extract_name(self, text: str) -> str:
        lines = [ln.strip() for ln in text.split('\n') if ln.strip()]
        for line in lines[:5]:
            if self.EMAIL_PATTERN.search(line) or self.PHONE_PATTERN.search(line):
                continue
            if len(line.split()) <= 5 and len(line) < 60 and not any(kw in line.lower() for kw in self.EDUCATION_KEYWORDS):
                if re.match(r'^[A-Za-z\s.\'-]+$', line):
                    return line.title()
        return lines[0].title() if lines else ''

    def extract_skills(self, text: str) -> list:
        text_lower = text.lower()
        found = []
        for skill in COMMON_SKILLS:
            if skill in text_lower:
                found.append(skill.title() if skill.islower() else skill)
        skills_section = self._extract_section(text, ['skills', 'technical skills', 'core competencies'])
        if skills_section:
            tokens = re.split(r'[,;|•\n\t]', skills_section)
            for token in tokens:
                token = token.strip()
                if 2 <= len(token) <= 40 and token.lower() not in [s.lower() for s in found]:
                    found.append(token)
        return list(dict.fromkeys(found))[:30]

    def extract_education(self, text: str) -> str:
        section = self._extract_section(text, self.EDUCATION_KEYWORDS)
        if section:
            return section[:1000]
        lines = []
        for line in text.split('\n'):
            lower = line.lower()
            if any(kw in lower for kw in self.EDUCATION_KEYWORDS):
                lines.append(line.strip())
        return '\n'.join(lines[:8])[:1000]

    def extract_experience(self, text: str) -> str:
        section = self._extract_section(text, self.EXPERIENCE_KEYWORDS)
        if section:
            return section[:2000]
        lines = []
        for line in text.split('\n'):
            lower = line.lower()
            if any(kw in lower for kw in self.EXPERIENCE_KEYWORDS) or re.search(r'\d{4}\s*[-–]\s*(?:\d{4}|present)', lower):
                lines.append(line.strip())
        return '\n'.join(lines[:20])[:2000]

    def _extract_section(self, text: str, keywords: list) -> str:
        lines = text.split('\n')
        capturing = False
        section_lines = []
        for i, line in enumerate(lines):
            lower = line.lower().strip()
            if any(kw in lower for kw in keywords) and len(lower) < 50:
                capturing = True
                continue
            if capturing:
                if line.strip() and len(line.strip()) < 50 and line.strip().isupper():
                    break
                if i > 0 and lines[i - 1].strip() == '' and line.strip() == '':
                    if len(section_lines) > 2:
                        break
                section_lines.append(line)
                if len(section_lines) > 25:
                    break
        return '\n'.join(section_lines).strip()
