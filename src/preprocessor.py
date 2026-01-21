"""
Preprocessor Module

Cleans and normalizes job posting text data.
"""

import re
import pandas as pd
from pathlib import Path
from typing import Optional

from bs4 import BeautifulSoup


class Preprocessor:
    """Handles text preprocessing for job postings."""

    RAW_DATA_DIR = Path(__file__).parent.parent / "data" / "raw"
    PROCESSED_DATA_DIR = Path(__file__).parent.parent / "data" / "processed"

    def __init__(self):
        """Initialize the preprocessor."""
        self.PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    def remove_html_tags(self, text: str) -> str:
        """
        Remove HTML tags from text using BeautifulSoup.

        Args:
            text: Input text potentially containing HTML

        Returns:
            str: Clean text without HTML tags
        """
        if pd.isna(text) or not isinstance(text, str):
            return ""

        soup = BeautifulSoup(text, "html.parser")
        # Get text and normalize whitespace
        clean_text = soup.get_text(separator=" ")
        return clean_text

    def normalize_text(self, text: str) -> str:
        """
        Normalize text by cleaning whitespace and special characters.

        Args:
            text: Input text

        Returns:
            str: Normalized text
        """
        if pd.isna(text) or not isinstance(text, str):
            return ""

        # Convert to lowercase
        text = text.lower()

        # Replace multiple whitespace with single space
        text = re.sub(r'\s+', ' ', text)

        # Remove special characters but keep meaningful punctuation
        # Keep: letters, numbers, spaces, common punctuation
        text = re.sub(r'[^\w\s.,;:!?()\-+/\'\"@#$%&*]', '', text)

        # Normalize common patterns
        text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
        text = text.strip()

        return text

    def normalize_text_preserve_case(self, text: str) -> str:
        """
        Normalize text while preserving case (useful for skill matching).

        Args:
            text: Input text

        Returns:
            str: Normalized text with original case
        """
        if pd.isna(text) or not isinstance(text, str):
            return ""

        # Replace multiple whitespace with single space
        text = re.sub(r'\s+', ' ', text)

        # Remove special characters but keep meaningful punctuation
        text = re.sub(r'[^\w\s.,;:!?()\-+/\'\"@#$%&*]', '', text)

        text = text.strip()
        return text

    def clean_description(self, text: str, preserve_case: bool = False) -> str:
        """
        Full cleaning pipeline for job descriptions.

        Args:
            text: Raw job description text
            preserve_case: Whether to preserve original case

        Returns:
            str: Cleaned description
        """
        # Remove HTML
        text = self.remove_html_tags(text)

        # Normalize
        if preserve_case:
            text = self.normalize_text_preserve_case(text)
        else:
            text = self.normalize_text(text)

        return text

    def deduplicate(self, df: pd.DataFrame, subset: list = None) -> pd.DataFrame:
        """
        Remove duplicate entries from dataframe.

        Args:
            df: Input dataframe
            subset: Columns to consider for duplicates (default: description)

        Returns:
            pd.DataFrame: Deduplicated dataframe
        """
        if subset is None:
            subset = ['description_clean']

        # Only use columns that exist
        existing_subset = [c for c in subset if c in df.columns]
        if not existing_subset:
            existing_subset = ['description'] if 'description' in df.columns else None

        original_len = len(df)

        if existing_subset:
            df = df.drop_duplicates(subset=existing_subset, keep='first')
        else:
            df = df.drop_duplicates(keep='first')

        removed = original_len - len(df)
        print(f"Removed {removed} duplicate entries ({removed/original_len*100:.1f}%)")

        return df.reset_index(drop=True)

    def process_dataframe(
        self,
        df: pd.DataFrame,
        description_col: str = 'description',
        preserve_case: bool = True,
        deduplicate: bool = True
    ) -> pd.DataFrame:
        """
        Process entire dataframe of job postings.

        Args:
            df: Input dataframe with job postings
            description_col: Name of description column
            preserve_case: Whether to preserve case in cleaned text
            deduplicate: Whether to remove duplicates

        Returns:
            pd.DataFrame: Processed dataframe
        """
        print(f"Processing {len(df)} job postings...")

        # Create cleaned description column
        if description_col in df.columns:
            df['description_clean'] = df[description_col].apply(
                lambda x: self.clean_description(x, preserve_case=preserve_case)
            )

            # Remove empty descriptions
            original_len = len(df)
            df = df[df['description_clean'].str.len() > 50]  # Min 50 chars
            print(f"Removed {original_len - len(df)} postings with short/empty descriptions")

        # Deduplicate
        if deduplicate:
            df = self.deduplicate(df)

        print(f"Final dataset: {len(df)} postings")
        return df

    def save_processed_data(
        self,
        df: pd.DataFrame,
        filename: str = "postings_processed.csv"
    ) -> Path:
        """
        Save processed data to the processed data directory.

        Args:
            df: Processed dataframe
            filename: Output filename

        Returns:
            Path: Path to saved file
        """
        output_path = self.PROCESSED_DATA_DIR / filename
        df.to_csv(output_path, index=False)
        print(f"Processed data saved to: {output_path}")
        return output_path

    def load_raw_data(self, filename: str = "postings_raw.csv") -> pd.DataFrame:
        """
        Load raw data from the raw data directory.

        Args:
            filename: Input filename

        Returns:
            pd.DataFrame: Raw data
        """
        input_path = self.RAW_DATA_DIR / filename
        if not input_path.exists():
            raise FileNotFoundError(f"Raw data not found at: {input_path}")

        df = pd.read_csv(input_path)
        print(f"Loaded {len(df)} raw postings from: {input_path}")
        return df


def main():
    """Main function to demonstrate preprocessing."""
    preprocessor = Preprocessor()

    print("=" * 50)
    print("Job Skill Extractor - Data Preprocessing")
    print("=" * 50)

    # Load raw data
    try:
        df = preprocessor.load_raw_data()
    except FileNotFoundError:
        print("\nNo raw data found. Running data collector first...")
        from data_collector import DataCollector
        collector = DataCollector()
        df = collector.load_postings(sample_size=1000)
        collector.save_raw_data(df)

    # Process data
    print("\nProcessing data...")
    df_processed = preprocessor.process_dataframe(df)

    # Show sample
    print("\nSample processed posting:")
    print("-" * 50)
    if 'title' in df_processed.columns:
        print(f"Title: {df_processed.iloc[0]['title']}")
    if 'description_clean' in df_processed.columns:
        print(f"Clean description (first 500 chars):")
        print(df_processed.iloc[0]['description_clean'][:500])

    # Save processed data
    preprocessor.save_processed_data(df_processed)

    print("\nPreprocessing complete!")


if __name__ == "__main__":
    main()
