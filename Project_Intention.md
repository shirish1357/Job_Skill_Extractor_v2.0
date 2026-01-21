# Project Intention

## Why We Built This
This project was conceived as a passion initiative by **Shirish Ghimire** to bridge the gap between talented candidates and the often opaque automated hiring processes (ATS). 

The job market is competitive, and highly qualified candidates often get rejected simply because their resumes don't explicitly match the keywords in a job description. We wanted to build a tool that uses advanced technology to demystify this matching process, helping users understand exactly how their profile is perceived by algorithms.

## How We Built It
We employed a modern, full-stack approach combining a robust Python AI backend with a premium React-based frontend.

### The Tech Stack
- **Frontend**: Next.js 15 (App Router), Tailwind CSS v4, and Framer Motion for a responsive, interactive user experience.
- **Backend**: Python (FastAPI) serving as the NLP engine.
- **AI/ML Models**: We utilize the `all-MiniLM-L6-v2` model from **Hugging Face** via the `sentence-transformers` library. This model generates 384-dimensional vector embeddings of text, allowing us to perform semantic similarity searches.
- **Data Source**: Our models and validation datasets were refined using real-world data from the **Kaggle LinkedIn Job Postings (2023-2024)** dataset, ensuring relevance to current market trends.

### The Methodology
We implemented a dual-engine architecture:
1. **Rule-Based Engine**: Uses predefined dictionaries and regular expressions (Regex) to instantly identify standard technical skills, degrees, and years of experience. This mimics how traditional Keyword Matching systems work.
2. **ML-Based Engine**: Uses semantic vector search to understand context. For example, it understands that "coding" and "programming" are semantically similar, or that "leadership" might be implied by "managed a team of 5".

## Who This Tool Helps
- **Job Seekers**: The primary beneficiaries. It helps them tailor their resumes for specific roles.
- **Career Changers**: Helps identify transferrable skills and specific gaps they need to fill to transition into a new field.
- **Students**: Provides clarity on what skills are actually demanded by the market compared to their curriculum.

## How It Helps
- **Quantifiable Feedback**: Instead of a vague rejection, users get a "Match Score" (e.g., 75%).
- **Gap Identification**: The "Gap Analysis" feature explicitly lists skills present in the job description but missing from the resume.
- **Skill Discovery**: The "Skill Extractor" helps users verify if their own resume keywords are being picked up correctly.
- **Educational Value**: By seeing the difference between Rule-Based and ML-Based results, users learn how different types of hiring systems might parse their application.

---
*Disclaimer: This tool is a non-commercial educational project.*
