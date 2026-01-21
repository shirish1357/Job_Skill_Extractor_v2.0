"""
Data Collector Module

Downloads and loads the LinkedIn Job Postings dataset from Kaggle.
Uses kagglehub for programmatic download.
"""

import os
import pandas as pd
from pathlib import Path

# Try to import kagglehub, provide instructions if not available
try:
    import kagglehub
except ImportError:
    print("kagglehub not installed. Run: pip install kagglehub")
    kagglehub = None


class DataCollector:
    """Handles downloading and loading job posting data from Kaggle."""

    DATASET_NAME = "arshkon/linkedin-job-postings"
    RAW_DATA_DIR = Path(__file__).parent.parent / "data" / "raw"

    def __init__(self):
        """Initialize the data collector."""
        self.RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.dataset_path = None

    def download_dataset(self) -> str:
        """
        Download the LinkedIn job postings dataset from Kaggle.

        Returns:
            str: Path to the downloaded dataset directory
        """
        if kagglehub is None:
            raise ImportError("kagglehub is required. Install with: pip install kagglehub")

        print(f"Downloading dataset: {self.DATASET_NAME}")
        self.dataset_path = kagglehub.dataset_download(self.DATASET_NAME)
        print(f"Dataset downloaded to: {self.dataset_path}")
        return self.dataset_path

    def load_postings(self, sample_size: int = None) -> pd.DataFrame:
        """
        Load job postings from the downloaded dataset.

        Args:
            sample_size: Number of rows to sample (None for all data)

        Returns:
            pd.DataFrame: Job postings dataframe
        """
        if self.dataset_path is None:
            self.download_dataset()

        # The main postings file in the dataset
        postings_file = Path(self.dataset_path) / "postings.csv"

        if not postings_file.exists():
            # Try alternative path structures
            for f in Path(self.dataset_path).rglob("postings.csv"):
                postings_file = f
                break

        if not postings_file.exists():
            raise FileNotFoundError(
                f"postings.csv not found in {self.dataset_path}. "
                "Please check the dataset structure."
            )

        print(f"Loading postings from: {postings_file}")

        # Load with specific columns we need
        columns_to_load = [
            'job_id', 'title', 'description', 'company_name',
            'location', 'formatted_work_type', 'job_posting_url'
        ]

        try:
            df = pd.read_csv(postings_file, usecols=columns_to_load)
        except ValueError:
            # If columns don't exist, load all and filter
            df = pd.read_csv(postings_file)
            available_cols = [c for c in columns_to_load if c in df.columns]
            df = df[available_cols]

        if sample_size:
            df = df.sample(n=min(sample_size, len(df)), random_state=42)

        print(f"Loaded {len(df)} job postings")
        return df

    def save_raw_data(self, df: pd.DataFrame, filename: str = "postings_raw.csv"):
        """
        Save the raw data to the raw data directory.

        Args:
            df: DataFrame to save
            filename: Output filename
        """
        output_path = self.RAW_DATA_DIR / filename
        df.to_csv(output_path, index=False)
        print(f"Raw data saved to: {output_path}")
        return output_path

    def get_dataset_info(self) -> dict:
        """
        Get information about the dataset.

        Returns:
            dict: Dataset metadata
        """
        if self.dataset_path is None:
            self.download_dataset()

        info = {
            "dataset_name": self.DATASET_NAME,
            "local_path": str(self.dataset_path),
            "files": []
        }

        for f in Path(self.dataset_path).rglob("*"):
            if f.is_file():
                info["files"].append({
                    "name": f.name,
                    "size_mb": f.stat().st_size / (1024 * 1024)
                })

        return info


def main():
    """Main function to demonstrate data collection."""
    collector = DataCollector()

    # Download and load data
    print("=" * 50)
    print("Job Skill Extractor - Data Collection")
    print("=" * 50)

    # Get dataset info
    info = collector.get_dataset_info()
    print(f"\nDataset: {info['dataset_name']}")
    print(f"Location: {info['local_path']}")
    print(f"Files found: {len(info['files'])}")

    # Load postings (sample for testing)
    print("\nLoading job postings...")
    df = collector.load_postings(sample_size=1000)

    # Display info
    print(f"\nDataset shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"\nSample posting:")
    print("-" * 50)
    if 'title' in df.columns:
        print(f"Title: {df.iloc[0]['title']}")
    if 'company_name' in df.columns:
        print(f"Company: {df.iloc[0]['company_name']}")
    if 'description' in df.columns:
        desc = df.iloc[0]['description']
        if pd.notna(desc):
            print(f"Description (first 500 chars): {desc[:500]}...")

    # Save raw data
    collector.save_raw_data(df)

    print("\nData collection complete!")


if __name__ == "__main__":
    main()
