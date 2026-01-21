"""
Comparison Analysis: Rule-Based vs ML-Based Skill Extraction

Compares the two extraction methods on various metrics.
"""

import time
from typing import Dict, List, Tuple
from dataclasses import dataclass

from src.extractors.rule_based import RuleBasedExtractor
from src.extractors.ml_based import MLBasedExtractor


@dataclass
class ComparisonResult:
    """Results from comparing extractors on a single sample."""
    rule_hard_skills: List[str]
    ml_hard_skills: List[str]
    rule_soft_skills: List[str]
    ml_soft_skills: List[str]
    rule_time_ms: float
    ml_time_ms: float
    common_hard_skills: List[str]
    rule_only_hard_skills: List[str]
    ml_only_hard_skills: List[str]
    common_soft_skills: List[str]
    rule_only_soft_skills: List[str]
    ml_only_soft_skills: List[str]


class ExtractorComparison:
    """Compare rule-based and ML-based extractors."""

    def __init__(self):
        """Initialize both extractors."""
        print("Initializing Rule-Based Extractor...")
        self.rule_extractor = RuleBasedExtractor()

        print("Initializing ML-Based Extractor...")
        self.ml_extractor = MLBasedExtractor()

    def compare_single(self, text: str) -> ComparisonResult:
        """
        Compare both extractors on a single text.

        Args:
            text: Job description text

        Returns:
            ComparisonResult with metrics
        """
        # Rule-based extraction
        start = time.perf_counter()
        rule_result = self.rule_extractor.extract(text)
        rule_time = (time.perf_counter() - start) * 1000

        # ML-based extraction
        start = time.perf_counter()
        ml_result = self.ml_extractor.extract(text)
        ml_time = (time.perf_counter() - start) * 1000

        # Compare hard skills
        rule_hard = set(rule_result.hard_skills)
        ml_hard = set(ml_result.hard_skills)
        common_hard = rule_hard & ml_hard
        rule_only_hard = rule_hard - ml_hard
        ml_only_hard = ml_hard - rule_hard

        # Compare soft skills
        rule_soft = set(rule_result.soft_skills)
        ml_soft = set(ml_result.soft_skills)
        common_soft = rule_soft & ml_soft
        rule_only_soft = rule_soft - ml_soft
        ml_only_soft = ml_soft - rule_soft

        return ComparisonResult(
            rule_hard_skills=rule_result.hard_skills,
            ml_hard_skills=ml_result.hard_skills,
            rule_soft_skills=rule_result.soft_skills,
            ml_soft_skills=ml_result.soft_skills,
            rule_time_ms=rule_time,
            ml_time_ms=ml_time,
            common_hard_skills=sorted(list(common_hard)),
            rule_only_hard_skills=sorted(list(rule_only_hard)),
            ml_only_hard_skills=sorted(list(ml_only_hard)),
            common_soft_skills=sorted(list(common_soft)),
            rule_only_soft_skills=sorted(list(rule_only_soft)),
            ml_only_soft_skills=sorted(list(ml_only_soft))
        )

    def compare_batch(self, texts: List[str]) -> Dict:
        """
        Compare both extractors on multiple texts.

        Args:
            texts: List of job descriptions

        Returns:
            Aggregated comparison metrics
        """
        results = []
        for text in texts:
            results.append(self.compare_single(text))

        # Aggregate metrics
        total_rule_hard = sum(len(r.rule_hard_skills) for r in results)
        total_ml_hard = sum(len(r.ml_hard_skills) for r in results)
        total_rule_soft = sum(len(r.rule_soft_skills) for r in results)
        total_ml_soft = sum(len(r.ml_soft_skills) for r in results)

        total_common_hard = sum(len(r.common_hard_skills) for r in results)
        total_common_soft = sum(len(r.common_soft_skills) for r in results)

        avg_rule_time = sum(r.rule_time_ms for r in results) / len(results)
        avg_ml_time = sum(r.ml_time_ms for r in results) / len(results)

        # Calculate Jaccard similarity
        jaccard_hard = []
        jaccard_soft = []
        for r in results:
            rule_h = set(r.rule_hard_skills)
            ml_h = set(r.ml_hard_skills)
            if rule_h or ml_h:
                jaccard_hard.append(len(rule_h & ml_h) / len(rule_h | ml_h))

            rule_s = set(r.rule_soft_skills)
            ml_s = set(r.ml_soft_skills)
            if rule_s or ml_s:
                jaccard_soft.append(len(rule_s & ml_s) / len(rule_s | ml_s))

        avg_jaccard_hard = sum(jaccard_hard) / len(jaccard_hard) if jaccard_hard else 0
        avg_jaccard_soft = sum(jaccard_soft) / len(jaccard_soft) if jaccard_soft else 0

        return {
            "num_samples": len(texts),
            "hard_skills": {
                "rule_based_total": total_rule_hard,
                "ml_based_total": total_ml_hard,
                "common_total": total_common_hard,
                "avg_jaccard_similarity": round(avg_jaccard_hard, 3),
                "rule_based_avg": round(total_rule_hard / len(texts), 2),
                "ml_based_avg": round(total_ml_hard / len(texts), 2),
            },
            "soft_skills": {
                "rule_based_total": total_rule_soft,
                "ml_based_total": total_ml_soft,
                "common_total": total_common_soft,
                "avg_jaccard_similarity": round(avg_jaccard_soft, 3),
                "rule_based_avg": round(total_rule_soft / len(texts), 2),
                "ml_based_avg": round(total_ml_soft / len(texts), 2),
            },
            "performance": {
                "rule_based_avg_ms": round(avg_rule_time, 2),
                "ml_based_avg_ms": round(avg_ml_time, 2),
                "speedup_factor": round(avg_ml_time / avg_rule_time, 2) if avg_rule_time > 0 else 0,
            },
            "individual_results": results,
        }


def print_comparison(result: ComparisonResult, title: str = ""):
    """Print a formatted comparison result."""
    print("\n" + "=" * 60)
    if title:
        print(f"COMPARISON: {title}")
    else:
        print("COMPARISON RESULTS")
    print("=" * 60)

    print(f"\n{'Metric':<30} {'Rule-Based':<15} {'ML-Based':<15}")
    print("-" * 60)
    print(f"{'Hard Skills Count':<30} {len(result.rule_hard_skills):<15} {len(result.ml_hard_skills):<15}")
    print(f"{'Soft Skills Count':<30} {len(result.rule_soft_skills):<15} {len(result.ml_soft_skills):<15}")
    print(f"{'Extraction Time (ms)':<30} {result.rule_time_ms:<15.2f} {result.ml_time_ms:<15.2f}")

    print("\n" + "-" * 60)
    print("HARD SKILLS COMPARISON")
    print("-" * 60)

    print(f"\nCommon ({len(result.common_hard_skills)}):")
    for skill in result.common_hard_skills:
        print(f"  - {skill}")

    print(f"\nRule-Based Only ({len(result.rule_only_hard_skills)}):")
    for skill in result.rule_only_hard_skills:
        print(f"  - {skill}")

    print(f"\nML-Based Only ({len(result.ml_only_hard_skills)}):")
    for skill in result.ml_only_hard_skills:
        print(f"  - {skill}")

    print("\n" + "-" * 60)
    print("SOFT SKILLS COMPARISON")
    print("-" * 60)

    print(f"\nCommon ({len(result.common_soft_skills)}):")
    for skill in result.common_soft_skills:
        print(f"  - {skill}")

    print(f"\nRule-Based Only ({len(result.rule_only_soft_skills)}):")
    for skill in result.rule_only_soft_skills:
        print(f"  - {skill}")

    print(f"\nML-Based Only ({len(result.ml_only_soft_skills)}):")
    for skill in result.ml_only_soft_skills:
        print(f"  - {skill}")


def main():
    """Run comparison analysis."""
    print("=" * 60)
    print("SKILL EXTRACTOR COMPARISON ANALYSIS")
    print("Rule-Based vs ML-Based")
    print("=" * 60)

    # Sample job descriptions for comparison
    sample_jobs = [
        {
            "title": "Data Scientist",
            "description": """
            Senior Data Scientist

            Requirements:
            - 5+ years of experience in data science or machine learning
            - Strong proficiency in Python and SQL
            - Experience with TensorFlow, PyTorch, or scikit-learn
            - Knowledge of cloud platforms (AWS, GCP)
            - Bachelor's degree in Computer Science

            Soft Skills:
            - Excellent communication and presentation skills
            - Strong problem-solving abilities
            - Team player with leadership potential
            """
        },
        {
            "title": "Full Stack Developer",
            "description": """
            Full Stack Web Developer

            We need someone with:
            - 3+ years experience with React and Node.js
            - Proficiency in JavaScript/TypeScript
            - Experience with PostgreSQL and MongoDB
            - Knowledge of Docker and CI/CD pipelines
            - Familiarity with AWS or Azure

            You should have:
            - Great attention to detail
            - Strong communication skills
            - Ability to work independently
            """
        },
        {
            "title": "DevOps Engineer",
            "description": """
            DevOps Engineer

            Required Skills:
            - Expert level Linux administration
            - Kubernetes and Docker orchestration
            - Terraform and Infrastructure as Code
            - CI/CD with Jenkins or GitHub Actions
            - Monitoring with Prometheus and Grafana
            - Python or Go scripting

            Personal Qualities:
            - Self-motivated and proactive
            - Excellent troubleshooting skills
            - Good collaboration abilities
            """
        },
        {
            "title": "ML Engineer",
            "description": """
            Machine Learning Engineer

            Looking for an ML engineer to build production ML systems.

            Must have:
            - Deep learning expertise with PyTorch or TensorFlow
            - NLP and computer vision experience
            - MLOps and model deployment (MLflow, Kubeflow)
            - Strong Python programming skills
            - Experience with big data tools like Spark

            Nice to have:
            - Published research in AI/ML
            - Master's or PhD preferred

            Soft skills:
            - Creative problem solver
            - Excellent written communication
            - Ability to mentor junior team members
            """
        },
    ]

    # Initialize comparison
    comparator = ExtractorComparison()

    # Run individual comparisons
    print("\n" + "=" * 60)
    print("INDIVIDUAL SAMPLE COMPARISONS")
    print("=" * 60)

    for job in sample_jobs:
        result = comparator.compare_single(job["description"])
        print_comparison(result, job["title"])

    # Run batch comparison
    print("\n\n" + "=" * 60)
    print("AGGREGATE COMPARISON (All Samples)")
    print("=" * 60)

    texts = [job["description"] for job in sample_jobs]
    batch_results = comparator.compare_batch(texts)

    print(f"\nNumber of Samples: {batch_results['num_samples']}")

    print("\n" + "-" * 60)
    print("HARD SKILLS SUMMARY")
    print("-" * 60)
    hs = batch_results["hard_skills"]
    print(f"  Rule-Based Total: {hs['rule_based_total']} (avg: {hs['rule_based_avg']} per job)")
    print(f"  ML-Based Total: {hs['ml_based_total']} (avg: {hs['ml_based_avg']} per job)")
    print(f"  Common Skills: {hs['common_total']}")
    print(f"  Jaccard Similarity: {hs['avg_jaccard_similarity']:.1%}")

    print("\n" + "-" * 60)
    print("SOFT SKILLS SUMMARY")
    print("-" * 60)
    ss = batch_results["soft_skills"]
    print(f"  Rule-Based Total: {ss['rule_based_total']} (avg: {ss['rule_based_avg']} per job)")
    print(f"  ML-Based Total: {ss['ml_based_total']} (avg: {ss['ml_based_avg']} per job)")
    print(f"  Common Skills: {ss['common_total']}")
    print(f"  Jaccard Similarity: {ss['avg_jaccard_similarity']:.1%}")

    print("\n" + "-" * 60)
    print("PERFORMANCE SUMMARY")
    print("-" * 60)
    perf = batch_results["performance"]
    print(f"  Rule-Based Avg Time: {perf['rule_based_avg_ms']:.2f} ms")
    print(f"  ML-Based Avg Time: {perf['ml_based_avg_ms']:.2f} ms")
    print(f"  ML is {perf['speedup_factor']:.1f}x slower than Rule-Based")

    print("\n" + "=" * 60)
    print("KEY INSIGHTS")
    print("=" * 60)
    print("""
    1. COVERAGE: ML-based extraction typically finds more skills through
       semantic matching, including variations and related terms.

    2. PRECISION: Rule-based extraction has higher precision since it only
       matches exact terms from the taxonomy.

    3. SPEED: Rule-based extraction is significantly faster since it uses
       spaCy's optimized PhraseMatcher vs embedding computation.

    4. USE CASES:
       - Rule-Based: Best for production with high throughput needs
       - ML-Based: Best for comprehensive extraction where recall matters

    5. RECOMMENDATION: Consider using rule-based for initial filtering and
       ML-based for detailed analysis, or ensemble both approaches.
    """)


if __name__ == "__main__":
    main()
