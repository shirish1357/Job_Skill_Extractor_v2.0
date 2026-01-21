"""
Rule-Based Skill Extractor

Uses spaCy PhraseMatcher and regex patterns to extract skills from job postings.
"""

import re
from typing import Dict, List, Set
from dataclasses import dataclass, field

import spacy
from spacy.matcher import PhraseMatcher


@dataclass
class ExtractionResult:
    """Container for extraction results."""
    hard_skills: List[str] = field(default_factory=list)
    soft_skills: List[str] = field(default_factory=list)
    experience: List[str] = field(default_factory=list)
    education: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "hard_skills": self.hard_skills,
            "soft_skills": self.soft_skills,
            "experience": self.experience,
            "education": self.education
        }

    def all_skills(self) -> List[str]:
        """Get all skills combined."""
        return self.hard_skills + self.soft_skills


class SkillTaxonomy:
    """Skill taxonomy containing categorized skills."""

    # Programming Languages
    PROGRAMMING_LANGUAGES = [
        "python", "java", "javascript", "typescript", "c++", "c#", "ruby",
        "go", "golang", "rust", "scala", "kotlin", "swift", "php", "perl",
        "r", "matlab", "julia", "haskell", "clojure", "erlang", "elixir",
        "objective-c", "assembly", "fortran", "cobol", "lua", "groovy",
        "dart", "f#", "vb.net", "visual basic", "shell", "bash", "powershell"
    ]

    # Web Technologies
    WEB_TECHNOLOGIES = [
        "html", "html5", "css", "css3", "sass", "less", "bootstrap",
        "tailwind", "tailwindcss", "react", "reactjs", "react.js",
        "angular", "angularjs", "vue", "vuejs", "vue.js", "svelte",
        "next.js", "nextjs", "nuxt", "nuxt.js", "gatsby", "remix",
        "node.js", "nodejs", "express", "express.js", "fastify", "nestjs",
        "django", "flask", "fastapi", "spring", "spring boot", "rails",
        "ruby on rails", "asp.net", "laravel", "symfony"
    ]

    # Databases
    DATABASES = [
        "sql", "mysql", "postgresql", "postgres", "mongodb", "redis",
        "elasticsearch", "cassandra", "dynamodb", "sqlite", "oracle",
        "sql server", "mssql", "mariadb", "couchdb", "neo4j", "graphql",
        "firebase", "supabase", "cockroachdb", "timescaledb", "influxdb"
    ]

    # Cloud & DevOps
    CLOUD_DEVOPS = [
        "aws", "amazon web services", "azure", "microsoft azure",
        "gcp", "google cloud", "google cloud platform",
        "docker", "kubernetes", "k8s", "terraform", "ansible", "puppet",
        "chef", "jenkins", "gitlab ci", "github actions", "circleci",
        "travis ci", "bamboo", "teamcity", "cloudformation", "helm",
        "prometheus", "grafana", "datadog", "splunk", "elk stack",
        "nginx", "apache", "linux", "unix", "windows server"
    ]

    # Data & ML
    DATA_ML = [
        "machine learning", "ml", "deep learning", "neural networks",
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn",
        "pandas", "numpy", "scipy", "matplotlib", "seaborn", "plotly",
        "tableau", "power bi", "looker", "data visualization",
        "spark", "pyspark", "hadoop", "hive", "airflow", "kafka",
        "etl", "data pipeline", "data engineering", "data science",
        "nlp", "natural language processing", "computer vision",
        "ai", "artificial intelligence", "llm", "large language models",
        "hugging face", "transformers", "bert", "gpt", "opencv"
    ]

    # Tools & Misc
    TOOLS = [
        "git", "github", "gitlab", "bitbucket", "svn", "mercurial",
        "jira", "confluence", "trello", "asana", "monday.com",
        "slack", "microsoft teams", "zoom",
        "figma", "sketch", "adobe xd", "invision", "photoshop",
        "vs code", "visual studio", "intellij", "pycharm", "eclipse",
        "postman", "swagger", "rest api", "restful", "graphql",
        "agile", "scrum", "kanban", "waterfall", "sdlc",
        "ci/cd", "devops", "sre", "site reliability",
        "microservices", "serverless", "lambda", "api gateway"
    ]

    # Soft Skills
    SOFT_SKILLS = [
        "communication", "teamwork", "collaboration", "leadership",
        "problem solving", "problem-solving", "critical thinking",
        "time management", "project management", "organization",
        "adaptability", "flexibility", "creativity", "innovation",
        "attention to detail", "analytical", "analytical skills",
        "presentation", "public speaking", "written communication",
        "interpersonal", "negotiation", "conflict resolution",
        "decision making", "decision-making", "strategic thinking",
        "mentoring", "coaching", "team building", "team player",
        "self-motivated", "self-starter", "proactive", "initiative",
        "work ethic", "reliability", "dependability", "accountability",
        "emotional intelligence", "empathy", "customer service"
    ]

    @classmethod
    def get_all_hard_skills(cls) -> List[str]:
        """Get all hard skills combined."""
        return (
            cls.PROGRAMMING_LANGUAGES +
            cls.WEB_TECHNOLOGIES +
            cls.DATABASES +
            cls.CLOUD_DEVOPS +
            cls.DATA_ML +
            cls.TOOLS
        )

    @classmethod
    def get_all_soft_skills(cls) -> List[str]:
        """Get all soft skills."""
        return cls.SOFT_SKILLS

    @classmethod
    def get_all_skills(cls) -> List[str]:
        """Get all skills (hard + soft)."""
        return cls.get_all_hard_skills() + cls.get_all_soft_skills()


class RuleBasedExtractor:
    """Rule-based skill extractor using spaCy PhraseMatcher."""

    # Experience patterns (e.g., "3+ years", "5-7 years experience")
    EXPERIENCE_PATTERNS = [
        r'(\d+)\+?\s*(?:to|-)\s*(\d+)?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)?',
        r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
        r'minimum\s+(?:of\s+)?(\d+)\s*(?:years?|yrs?)',
        r'at\s+least\s+(\d+)\s*(?:years?|yrs?)',
        r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:relevant|professional|hands-on|practical)',
    ]

    # Education patterns
    EDUCATION_PATTERNS = [
        r"(?:bachelor'?s?|bs|ba|b\.s\.|b\.a\.)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?",
        r"(?:master'?s?|ms|ma|m\.s\.|m\.a\.|mba)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?",
        r"(?:ph\.?d\.?|doctorate)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?",
        r"(?:associate'?s?|as|aa|a\.s\.|a\.a\.)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?",
        r"(?:computer science|cs|information technology|it|engineering|mathematics|statistics)",
        r"(?:equivalent\s+)?(?:work\s+)?experience\s+(?:in\s+lieu\s+of|instead\s+of)\s+(?:a\s+)?degree",
    ]

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        """
        Initialize the extractor.

        Args:
            spacy_model: Name of spaCy model to use
        """
        try:
            self.nlp = spacy.load(spacy_model)
        except OSError:
            print(f"Downloading spaCy model: {spacy_model}")
            spacy.cli.download(spacy_model)
            self.nlp = spacy.load(spacy_model)

        # Initialize PhraseMatcher
        self.hard_skill_matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")
        self.soft_skill_matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")

        # Add skill patterns
        self._add_skill_patterns()

        # Compile regex patterns
        self.experience_regex = [
            re.compile(p, re.IGNORECASE) for p in self.EXPERIENCE_PATTERNS
        ]
        self.education_regex = [
            re.compile(p, re.IGNORECASE) for p in self.EDUCATION_PATTERNS
        ]

    def _add_skill_patterns(self):
        """Add skill patterns to the PhraseMatcher."""
        # Hard skills
        hard_skills = SkillTaxonomy.get_all_hard_skills()
        hard_patterns = [self.nlp.make_doc(skill) for skill in hard_skills]
        self.hard_skill_matcher.add("HARD_SKILL", hard_patterns)

        # Soft skills
        soft_skills = SkillTaxonomy.get_all_soft_skills()
        soft_patterns = [self.nlp.make_doc(skill) for skill in soft_skills]
        self.soft_skill_matcher.add("SOFT_SKILL", soft_patterns)

    def extract_hard_skills(self, text: str) -> List[str]:
        """
        Extract hard skills from text.

        Args:
            text: Input text

        Returns:
            List of extracted hard skills
        """
        doc = self.nlp(text)
        matches = self.hard_skill_matcher(doc)

        skills: Set[str] = set()
        for match_id, start, end in matches:
            skill = doc[start:end].text.lower()
            skills.add(skill)

        return sorted(list(skills))

    def extract_soft_skills(self, text: str) -> List[str]:
        """
        Extract soft skills from text.

        Args:
            text: Input text

        Returns:
            List of extracted soft skills
        """
        doc = self.nlp(text)
        matches = self.soft_skill_matcher(doc)

        skills: Set[str] = set()
        for match_id, start, end in matches:
            skill = doc[start:end].text.lower()
            skills.add(skill)

        return sorted(list(skills))

    def extract_experience(self, text: str) -> List[str]:
        """
        Extract experience requirements from text.

        Args:
            text: Input text

        Returns:
            List of experience requirements
        """
        experiences: Set[str] = set()

        for pattern in self.experience_regex:
            matches = pattern.findall(text)
            for match in matches:
                if isinstance(match, tuple):
                    # Range pattern (e.g., "3-5 years")
                    if match[1]:
                        exp_str = f"{match[0]}-{match[1]} years"
                    else:
                        exp_str = f"{match[0]}+ years"
                else:
                    exp_str = f"{match}+ years"
                experiences.add(exp_str)

        return sorted(list(experiences))

    def extract_education(self, text: str) -> List[str]:
        """
        Extract education requirements from text.

        Args:
            text: Input text

        Returns:
            List of education requirements
        """
        education: Set[str] = set()

        for pattern in self.education_regex:
            matches = pattern.findall(text)
            for match in matches:
                if match:
                    education.add(match.strip().lower())

        return sorted(list(education))

    def extract(self, text: str) -> ExtractionResult:
        """
        Extract all skills and requirements from text.

        Args:
            text: Input text (job description)

        Returns:
            ExtractionResult with all extracted information
        """
        return ExtractionResult(
            hard_skills=self.extract_hard_skills(text),
            soft_skills=self.extract_soft_skills(text),
            experience=self.extract_experience(text),
            education=self.extract_education(text)
        )

    def extract_batch(self, texts: List[str]) -> List[ExtractionResult]:
        """
        Extract skills from multiple texts.

        Args:
            texts: List of input texts

        Returns:
            List of ExtractionResults
        """
        return [self.extract(text) for text in texts]


def main():
    """Main function to demonstrate rule-based extraction."""
    print("=" * 50)
    print("Job Skill Extractor - Rule-Based Extraction")
    print("=" * 50)

    # Sample job description
    sample_job = """
    Senior Software Engineer - Machine Learning

    We are looking for an experienced software engineer to join our ML team.

    Requirements:
    - 5+ years of experience in software development
    - Strong proficiency in Python and JavaScript
    - Experience with machine learning frameworks (TensorFlow, PyTorch)
    - Knowledge of SQL and NoSQL databases (PostgreSQL, MongoDB)
    - Familiarity with cloud platforms (AWS, GCP)
    - Experience with Docker and Kubernetes
    - Bachelor's degree in Computer Science or equivalent

    Nice to have:
    - Experience with React or Angular
    - Knowledge of CI/CD pipelines
    - Master's degree preferred

    Soft Skills:
    - Excellent communication and teamwork abilities
    - Strong problem-solving skills
    - Leadership experience
    - Attention to detail
    """

    # Initialize extractor
    print("\nInitializing extractor...")
    extractor = RuleBasedExtractor()

    # Extract skills
    print("\nExtracting from sample job posting...")
    result = extractor.extract(sample_job)

    # Display results
    print("\n" + "-" * 50)
    print("EXTRACTION RESULTS")
    print("-" * 50)

    print(f"\nHard Skills ({len(result.hard_skills)}):")
    for skill in result.hard_skills:
        print(f"  - {skill}")

    print(f"\nSoft Skills ({len(result.soft_skills)}):")
    for skill in result.soft_skills:
        print(f"  - {skill}")

    print(f"\nExperience Requirements ({len(result.experience)}):")
    for exp in result.experience:
        print(f"  - {exp}")

    print(f"\nEducation Requirements ({len(result.education)}):")
    for edu in result.education:
        print(f"  - {edu}")

    print("\nExtraction complete!")


if __name__ == "__main__":
    main()
