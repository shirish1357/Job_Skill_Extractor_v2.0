"""
Job Skill Extractor - Main Entry Point

This script provides a command-line interface for the skill extractor.
"""

import argparse
import sys
from pathlib import Path

from src.data_collector import DataCollector
from src.preprocessor import Preprocessor
from src.extractors.rule_based import RuleBasedExtractor
from src.extractors.ml_based import MLBasedExtractor
from src.gap_analyzer import SkillGapAnalyzer


def collect_data(sample_size: int = 1000):
    """Download and prepare the dataset."""
    print("=" * 50)
    print("Step 1: Collecting Data")
    print("=" * 50)

    collector = DataCollector()
    df = collector.load_postings(sample_size=sample_size)
    collector.save_raw_data(df)

    return df


def preprocess_data():
    """Preprocess the raw data."""
    print("\n" + "=" * 50)
    print("Step 2: Preprocessing Data")
    print("=" * 50)

    preprocessor = Preprocessor()
    df = preprocessor.load_raw_data()
    df_processed = preprocessor.process_dataframe(df)
    preprocessor.save_processed_data(df_processed)

    return df_processed


def extract_skills(text: str, method: str = "rule"):
    """Extract skills from a single text."""
    if method == "ml":
        extractor = MLBasedExtractor()
    else:
        extractor = RuleBasedExtractor()
    result = extractor.extract(text)
    return result


def analyze_gap(resume_path: str, job_path: str, method: str = "rule"):
    """Analyze skill gap between resume and job posting."""
    print("=" * 60)
    print("Skill Gap Analysis")
    print("=" * 60)

    # Read files
    resume_file = Path(resume_path)
    job_file = Path(job_path)

    if not resume_file.exists():
        print(f"Error: Resume file not found: {resume_path}")
        sys.exit(1)
    if not job_file.exists():
        print(f"Error: Job file not found: {job_path}")
        sys.exit(1)

    resume_text = resume_file.read_text()
    job_text = job_file.read_text()

    print(f"\nResume: {resume_path}")
    print(f"Job Posting: {job_path}")
    print(f"Method: {method}")

    # Analyze
    analyzer = SkillGapAnalyzer(method=method)
    result = analyzer.analyze(resume_text, job_text)

    # Display results
    print(f"\n{'='*60}")
    print("RESULTS")
    print("=" * 60)

    print(f"\nMATCH SCORE: {result.match_percentage}%")
    print(f"  Hard Skills: {result.hard_skill_coverage}% ({len(result.matched_hard_skills)}/{len(result.job_skills.hard_skills)})")
    print(f"  Soft Skills: {result.soft_skill_coverage}% ({len(result.matched_soft_skills)}/{len(result.job_skills.soft_skills)})")

    print(f"\nMATCHED HARD SKILLS ({len(result.matched_hard_skills)}):")
    for skill in result.matched_hard_skills:
        print(f"  + {skill}")

    print(f"\nMATCHED SOFT SKILLS ({len(result.matched_soft_skills)}):")
    for skill in result.matched_soft_skills:
        print(f"  + {skill}")

    print(f"\nMISSING HARD SKILLS ({len(result.missing_hard_skills)}):")
    for skill in result.missing_hard_skills:
        print(f"  - {skill}")

    print(f"\nMISSING SOFT SKILLS ({len(result.missing_soft_skills)}):")
    for skill in result.missing_soft_skills:
        print(f"  - {skill}")

    return result


def demo(method: str = "rule"):
    """Run a demo extraction."""
    method_name = "ML-Based" if method == "ml" else "Rule-Based"
    print("=" * 50)
    print(f"Job Skill Extractor - Demo ({method_name})")
    print("=" * 50)

    sample_text = """
    Senior Data Scientist

    We are looking for an experienced data scientist to join our team.

    Requirements:
    - 5+ years of experience in data science or machine learning
    - Strong proficiency in Python and SQL
    - Experience with TensorFlow, PyTorch, or scikit-learn
    - Knowledge of cloud platforms (AWS, GCP)
    - Bachelor's or Master's degree in Computer Science, Statistics, or related field

    Nice to have:
    - Experience with Spark and big data technologies
    - Knowledge of Docker and Kubernetes
    - Published research in ML/AI

    Skills:
    - Excellent communication and presentation skills
    - Strong problem-solving abilities
    - Team player with leadership potential
    """

    print("\nSample Job Posting:")
    print("-" * 50)
    print(sample_text[:500] + "...")

    print(f"\nExtracting skills using {method_name} method...")
    result = extract_skills(sample_text, method=method)

    print("\n" + "=" * 50)
    print("EXTRACTION RESULTS")
    print("=" * 50)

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


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Job Skill Extractor - Extract skills from job postings"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Collect command
    collect_parser = subparsers.add_parser("collect", help="Download dataset from Kaggle")
    collect_parser.add_argument(
        "--sample-size", type=int, default=1000,
        help="Number of postings to download (default: 1000)"
    )

    # Preprocess command
    subparsers.add_parser("preprocess", help="Preprocess raw data")

    # Extract command
    extract_parser = subparsers.add_parser("extract", help="Extract skills from text")
    extract_parser.add_argument("text", help="Job description text to analyze")
    extract_parser.add_argument(
        "--method", choices=["rule", "ml"], default="rule",
        help="Extraction method: rule (rule-based) or ml (ML-based)"
    )

    # Demo command
    demo_parser = subparsers.add_parser("demo", help="Run a demo extraction")
    demo_parser.add_argument(
        "--method", choices=["rule", "ml"], default="rule",
        help="Extraction method: rule (rule-based) or ml (ML-based)"
    )

    # Pipeline command
    pipeline_parser = subparsers.add_parser("pipeline", help="Run full data pipeline")
    pipeline_parser.add_argument(
        "--sample-size", type=int, default=1000,
        help="Number of postings to process (default: 1000)"
    )

    # API command
    api_parser = subparsers.add_parser("api", help="Start the API server")
    api_parser.add_argument(
        "--port", type=int, default=8000,
        help="Port to run the API on (default: 8000)"
    )

    # Compare command
    subparsers.add_parser("compare", help="Compare rule-based vs ML-based extraction")

    # Gap analysis command
    gap_parser = subparsers.add_parser("gap", help="Analyze skill gap between resume and job posting")
    gap_parser.add_argument(
        "--resume", required=True,
        help="Path to resume text file"
    )
    gap_parser.add_argument(
        "--job", required=True,
        help="Path to job posting text file"
    )
    gap_parser.add_argument(
        "--method", choices=["rule", "ml"], default="rule",
        help="Extraction method: rule (rule-based) or ml (ML-based)"
    )

    args = parser.parse_args()

    if args.command == "collect":
        collect_data(args.sample_size)
    elif args.command == "preprocess":
        preprocess_data()
    elif args.command == "extract":
        result = extract_skills(args.text, method=args.method)
        print(result.to_dict())
    elif args.command == "demo":
        demo(method=args.method)
    elif args.command == "pipeline":
        collect_data(args.sample_size)
        preprocess_data()
        print("\nPipeline complete!")
    elif args.command == "api":
        import uvicorn
        uvicorn.run("api.main:app", host="0.0.0.0", port=args.port, reload=True)
    elif args.command == "compare":
        from src.comparison import main as compare_main
        compare_main()
    elif args.command == "gap":
        analyze_gap(args.resume, args.job, method=args.method)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
