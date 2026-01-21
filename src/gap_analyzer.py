"""
Skill Gap Analyzer

Compares resume skills against job posting requirements to identify gaps.
"""

from dataclasses import dataclass, field
from typing import List, Set

from .extractors.rule_based import RuleBasedExtractor, ExtractionResult
from .extractors.ml_based import MLBasedExtractor


@dataclass
class SkillGapResult:
    """Container for skill gap analysis results."""
    job_skills: ExtractionResult
    resume_skills: ExtractionResult
    matched_hard_skills: List[str] = field(default_factory=list)
    matched_soft_skills: List[str] = field(default_factory=list)
    missing_hard_skills: List[str] = field(default_factory=list)
    missing_soft_skills: List[str] = field(default_factory=list)
    match_percentage: float = 0.0
    hard_skill_coverage: float = 0.0
    soft_skill_coverage: float = 0.0

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "job_skills": self.job_skills.to_dict(),
            "resume_skills": self.resume_skills.to_dict(),
            "matched_hard_skills": self.matched_hard_skills,
            "matched_soft_skills": self.matched_soft_skills,
            "missing_hard_skills": self.missing_hard_skills,
            "missing_soft_skills": self.missing_soft_skills,
            "match_percentage": self.match_percentage,
            "hard_skill_coverage": self.hard_skill_coverage,
            "soft_skill_coverage": self.soft_skill_coverage
        }


class SkillGapAnalyzer:
    """Analyzes skill gaps between a resume and job posting."""

    def __init__(self, method: str = "rule"):
        """
        Initialize the analyzer.

        Args:
            method: Extraction method - "rule" or "ml"
        """
        self.method = method
        self._extractor = None

    def _get_extractor(self):
        """Get or create the extractor instance."""
        if self._extractor is None:
            if self.method == "ml":
                self._extractor = MLBasedExtractor()
            else:
                self._extractor = RuleBasedExtractor()
        return self._extractor

    def _normalize_skill(self, skill: str) -> str:
        """Normalize a skill string for comparison."""
        return skill.lower().strip()

    def _find_matches(self, resume_skills: List[str], job_skills: List[str]) -> tuple:
        """
        Find matched and missing skills.

        Args:
            resume_skills: Skills from resume
            job_skills: Skills from job posting

        Returns:
            Tuple of (matched_skills, missing_skills)
        """
        resume_normalized: Set[str] = {self._normalize_skill(s) for s in resume_skills}
        job_normalized: Set[str] = {self._normalize_skill(s) for s in job_skills}

        matched = resume_normalized & job_normalized
        missing = job_normalized - resume_normalized

        return sorted(list(matched)), sorted(list(missing))

    def _calculate_coverage(self, matched_count: int, total_count: int) -> float:
        """Calculate coverage percentage."""
        if total_count == 0:
            return 100.0
        return round((matched_count / total_count) * 100, 1)

    def analyze(self, resume_text: str, job_text: str) -> SkillGapResult:
        """
        Analyze skill gap between resume and job posting.

        Args:
            resume_text: Text content of the resume
            job_text: Text content of the job posting

        Returns:
            SkillGapResult with matched and missing skills
        """
        extractor = self._get_extractor()

        # Extract skills from both texts
        resume_skills = extractor.extract(resume_text)
        job_skills = extractor.extract(job_text)

        # Find matched and missing hard skills
        matched_hard, missing_hard = self._find_matches(
            resume_skills.hard_skills,
            job_skills.hard_skills
        )

        # Find matched and missing soft skills
        matched_soft, missing_soft = self._find_matches(
            resume_skills.soft_skills,
            job_skills.soft_skills
        )

        # Calculate coverage percentages
        hard_coverage = self._calculate_coverage(
            len(matched_hard),
            len(job_skills.hard_skills)
        )
        soft_coverage = self._calculate_coverage(
            len(matched_soft),
            len(job_skills.soft_skills)
        )

        # Calculate overall match percentage (weighted: hard skills 70%, soft skills 30%)
        total_job_skills = len(job_skills.hard_skills) + len(job_skills.soft_skills)
        total_matched = len(matched_hard) + len(matched_soft)

        if total_job_skills == 0:
            match_percentage = 100.0
        else:
            # Weighted calculation
            hard_weight = 0.7
            soft_weight = 0.3
            match_percentage = round(
                hard_coverage * hard_weight + soft_coverage * soft_weight,
                1
            )

        return SkillGapResult(
            job_skills=job_skills,
            resume_skills=resume_skills,
            matched_hard_skills=matched_hard,
            matched_soft_skills=matched_soft,
            missing_hard_skills=missing_hard,
            missing_soft_skills=missing_soft,
            match_percentage=match_percentage,
            hard_skill_coverage=hard_coverage,
            soft_skill_coverage=soft_coverage
        )


def main():
    """Demo the skill gap analyzer."""
    print("=" * 60)
    print("Skill Gap Analyzer - Demo")
    print("=" * 60)

    sample_resume = """
    John Doe - Software Engineer

    Technical Skills:
    - Python, JavaScript, TypeScript
    - React, Node.js, Express
    - PostgreSQL, MongoDB
    - Git, Docker
    - AWS (EC2, S3, Lambda)

    Experience:
    - 4 years of software development experience
    - Built RESTful APIs and web applications
    - Worked in Agile teams

    Education:
    - Bachelor's degree in Computer Science

    Soft Skills:
    - Excellent communication and teamwork
    - Problem-solving
    - Adaptability
    """

    sample_job = """
    Senior Full Stack Developer

    Requirements:
    - 5+ years of experience in software development
    - Strong proficiency in Python and JavaScript
    - Experience with React and Node.js
    - Knowledge of PostgreSQL and Redis
    - Experience with Docker and Kubernetes
    - Familiarity with AWS or GCP
    - Experience with GraphQL
    - Knowledge of Terraform for infrastructure as code
    - Bachelor's degree in Computer Science or equivalent

    Soft Skills:
    - Excellent communication skills
    - Strong problem-solving abilities
    - Leadership experience
    - Team collaboration
    """

    analyzer = SkillGapAnalyzer(method="rule")
    result = analyzer.analyze(sample_resume, sample_job)

    print(f"\n{'='*60}")
    print("SKILL GAP ANALYSIS RESULTS")
    print("=" * 60)

    print(f"\n📊 MATCH SCORE: {result.match_percentage}%")
    print(f"   Hard Skills: {result.hard_skill_coverage}% ({len(result.matched_hard_skills)}/{len(result.job_skills.hard_skills)})")
    print(f"   Soft Skills: {result.soft_skill_coverage}% ({len(result.matched_soft_skills)}/{len(result.job_skills.soft_skills)})")

    print(f"\n✅ MATCHED HARD SKILLS ({len(result.matched_hard_skills)}):")
    for skill in result.matched_hard_skills:
        print(f"   • {skill}")

    print(f"\n✅ MATCHED SOFT SKILLS ({len(result.matched_soft_skills)}):")
    for skill in result.matched_soft_skills:
        print(f"   • {skill}")

    print(f"\n❌ MISSING HARD SKILLS ({len(result.missing_hard_skills)}):")
    for skill in result.missing_hard_skills:
        print(f"   • {skill}")

    print(f"\n❌ MISSING SOFT SKILLS ({len(result.missing_soft_skills)}):")
    for skill in result.missing_soft_skills:
        print(f"   • {skill}")


if __name__ == "__main__":
    main()
