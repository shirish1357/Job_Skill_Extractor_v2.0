"""
ML-Based Skill Extractor

Uses sentence-transformers for semantic similarity matching to extract skills.
"""

import re
from typing import Dict, List, Set, Tuple
import numpy as np

from sentence_transformers import SentenceTransformer

from .rule_based import ExtractionResult, SkillTaxonomy


class MLBasedExtractor:
    """ML-based skill extractor using sentence-transformers."""

    # Experience patterns (same as rule-based for consistency)
    EXPERIENCE_PATTERNS = [
        r'(\d+)\+?\s*(?:to|-)\s*(\d+)?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)?',
        r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
        r'minimum\s+(?:of\s+)?(\d+)\s*(?:years?|yrs?)',
        r'at\s+least\s+(\d+)\s*(?:years?|yrs?)',
        r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:relevant|professional|hands-on|practical)',
    ]

    EDUCATION_PATTERNS = [
        r"(?:bachelor'?s?|bs|ba|b\.s\.|b\.a\.)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?",
        r"(?:master'?s?|ms|ma|m\.s\.|m\.a\.|mba)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?",
        r"(?:ph\.?d\.?|doctorate)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?",
        r"(?:associate'?s?|as|aa|a\.s\.|a\.a\.)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?",
        r"(?:computer science|cs|information technology|it|engineering|mathematics|statistics)",
        r"(?:equivalent\s+)?(?:work\s+)?experience\s+(?:in\s+lieu\s+of|instead\s+of)\s+(?:a\s+)?degree",
    ]

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        hard_skill_threshold: float = 0.5,
        soft_skill_threshold: float = 0.55,
    ):
        """
        Initialize the ML-based extractor.

        Args:
            model_name: Name of sentence-transformers model to use
            hard_skill_threshold: Similarity threshold for hard skills (0-1)
            soft_skill_threshold: Similarity threshold for soft skills (0-1)
        """
        print(f"Loading sentence-transformer model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.hard_skill_threshold = hard_skill_threshold
        self.soft_skill_threshold = soft_skill_threshold

        # Precompute skill embeddings
        self._precompute_skill_embeddings()

        # Compile regex patterns
        self.experience_regex = [
            re.compile(p, re.IGNORECASE) for p in self.EXPERIENCE_PATTERNS
        ]
        self.education_regex = [
            re.compile(p, re.IGNORECASE) for p in self.EDUCATION_PATTERNS
        ]

    def _precompute_skill_embeddings(self):
        """Precompute embeddings for all skills in taxonomy."""
        # Get skills from taxonomy
        self.hard_skills_list = SkillTaxonomy.get_all_hard_skills()
        self.soft_skills_list = SkillTaxonomy.get_all_soft_skills()

        # Compute embeddings
        print("Computing hard skill embeddings...")
        self.hard_skill_embeddings = self.model.encode(
            self.hard_skills_list,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        print("Computing soft skill embeddings...")
        self.soft_skill_embeddings = self.model.encode(
            self.soft_skills_list,
            convert_to_numpy=True,
            show_progress_bar=False
        )

    def _extract_sentences(self, text: str) -> List[str]:
        """
        Extract meaningful chunks from text for skill matching.

        Args:
            text: Input text

        Returns:
            List of text chunks
        """
        # Split by common delimiters
        chunks = re.split(r'[•\n\r,;]|\s{2,}|[-–—](?=\s)', text)

        # Clean and filter chunks
        cleaned_chunks = []
        for chunk in chunks:
            chunk = chunk.strip()
            # Keep chunks that are meaningful (not too short or too long)
            if 2 < len(chunk) < 500:
                cleaned_chunks.append(chunk)

        return cleaned_chunks

    def _find_matching_skills(
        self,
        text_chunks: List[str],
        skill_list: List[str],
        skill_embeddings: np.ndarray,
        threshold: float
    ) -> List[str]:
        """
        Find skills matching the text chunks using semantic similarity.

        Args:
            text_chunks: List of text chunks to search
            skill_list: List of skill names
            skill_embeddings: Precomputed skill embeddings
            threshold: Similarity threshold

        Returns:
            List of matched skills
        """
        if not text_chunks:
            return []

        # Encode text chunks
        chunk_embeddings = self.model.encode(
            text_chunks,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        # Compute cosine similarity
        # Normalize embeddings
        chunk_norms = np.linalg.norm(chunk_embeddings, axis=1, keepdims=True)
        skill_norms = np.linalg.norm(skill_embeddings, axis=1, keepdims=True)

        chunk_embeddings_norm = chunk_embeddings / (chunk_norms + 1e-8)
        skill_embeddings_norm = skill_embeddings / (skill_norms + 1e-8)

        # Compute similarity matrix (chunks x skills)
        similarity_matrix = np.dot(chunk_embeddings_norm, skill_embeddings_norm.T)

        # Find skills above threshold
        matched_skills: Set[str] = set()
        max_similarities = np.max(similarity_matrix, axis=0)

        for idx, similarity in enumerate(max_similarities):
            if similarity >= threshold:
                matched_skills.add(skill_list[idx].lower())

        return sorted(list(matched_skills))

    def extract_hard_skills(self, text: str) -> List[str]:
        """
        Extract hard skills using semantic similarity.

        Args:
            text: Input text

        Returns:
            List of extracted hard skills
        """
        chunks = self._extract_sentences(text)
        return self._find_matching_skills(
            chunks,
            self.hard_skills_list,
            self.hard_skill_embeddings,
            self.hard_skill_threshold
        )

    def extract_soft_skills(self, text: str) -> List[str]:
        """
        Extract soft skills using semantic similarity.

        Args:
            text: Input text

        Returns:
            List of extracted soft skills
        """
        chunks = self._extract_sentences(text)
        return self._find_matching_skills(
            chunks,
            self.soft_skills_list,
            self.soft_skill_embeddings,
            self.soft_skill_threshold
        )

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

    def extract_with_scores(self, text: str) -> Dict[str, List[Tuple[str, float]]]:
        """
        Extract skills with confidence scores.

        Args:
            text: Input text

        Returns:
            Dictionary with skills and their similarity scores
        """
        chunks = self._extract_sentences(text)

        if not chunks:
            return {"hard_skills": [], "soft_skills": []}

        # Encode chunks
        chunk_embeddings = self.model.encode(
            chunks,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        # Normalize
        chunk_norms = np.linalg.norm(chunk_embeddings, axis=1, keepdims=True)
        chunk_embeddings_norm = chunk_embeddings / (chunk_norms + 1e-8)

        results = {}

        # Hard skills
        hard_skill_norms = np.linalg.norm(self.hard_skill_embeddings, axis=1, keepdims=True)
        hard_embeddings_norm = self.hard_skill_embeddings / (hard_skill_norms + 1e-8)
        hard_similarity = np.dot(chunk_embeddings_norm, hard_embeddings_norm.T)
        hard_max_sim = np.max(hard_similarity, axis=0)

        hard_skills_with_scores = [
            (self.hard_skills_list[i].lower(), float(hard_max_sim[i]))
            for i in range(len(self.hard_skills_list))
            if hard_max_sim[i] >= self.hard_skill_threshold
        ]
        results["hard_skills"] = sorted(hard_skills_with_scores, key=lambda x: -x[1])

        # Soft skills
        soft_skill_norms = np.linalg.norm(self.soft_skill_embeddings, axis=1, keepdims=True)
        soft_embeddings_norm = self.soft_skill_embeddings / (soft_skill_norms + 1e-8)
        soft_similarity = np.dot(chunk_embeddings_norm, soft_embeddings_norm.T)
        soft_max_sim = np.max(soft_similarity, axis=0)

        soft_skills_with_scores = [
            (self.soft_skills_list[i].lower(), float(soft_max_sim[i]))
            for i in range(len(self.soft_skills_list))
            if soft_max_sim[i] >= self.soft_skill_threshold
        ]
        results["soft_skills"] = sorted(soft_skills_with_scores, key=lambda x: -x[1])

        return results


def main():
    """Main function to demonstrate ML-based extraction."""
    print("=" * 50)
    print("Job Skill Extractor - ML-Based Extraction")
    print("=" * 50)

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

    print("\nInitializing ML extractor...")
    extractor = MLBasedExtractor()

    print("\nExtracting from sample job posting...")
    result = extractor.extract(sample_job)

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

    # Show with scores
    print("\n" + "-" * 50)
    print("SKILLS WITH CONFIDENCE SCORES")
    print("-" * 50)

    results_with_scores = extractor.extract_with_scores(sample_job)

    print("\nHard Skills (with scores):")
    for skill, score in results_with_scores["hard_skills"][:15]:
        print(f"  - {skill}: {score:.3f}")

    print("\nSoft Skills (with scores):")
    for skill, score in results_with_scores["soft_skills"][:10]:
        print(f"  - {skill}: {score:.3f}")

    print("\nExtraction complete!")


if __name__ == "__main__":
    main()
