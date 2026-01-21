# GetAJob Tools Documentation

This document provides detailed explanations of the Extract Skills and Gap Analysis tools, including their methodologies, algorithms, and technical implementation.

---

## Table of Contents

1. [Extract Skills Tool](#extract-skills-tool)
   - [Overview](#overview)
   - [Extraction Methods](#extraction-methods)
   - [Skill Taxonomy](#skill-taxonomy)
   - [Experience & Education Extraction](#experience--education-extraction)
2. [Gap Analysis Tool](#gap-analysis-tool)
   - [Overview](#gap-analysis-overview)
   - [Matching Algorithm](#matching-algorithm)
   - [Score Calculation](#score-calculation)
3. [API Reference](#api-reference)
4. [Technical Architecture](#technical-architecture)

---

## Extract Skills Tool

### Overview

The Extract Skills tool analyzes job descriptions to identify and categorize:

- **Hard Skills**: Technical skills, programming languages, tools, frameworks, databases, cloud platforms
- **Soft Skills**: Interpersonal abilities, communication, leadership, teamwork
- **Experience Requirements**: Years of experience, seniority levels
- **Education Requirements**: Degrees, certifications, fields of study

### Extraction Methods

The tool offers two extraction methods, each with different strengths:

#### 1. Rule-Based Extraction

**Technology**: spaCy PhraseMatcher + Regular Expressions

**How it works**:

1. **Text Processing**: The input text is processed using spaCy's NLP pipeline (`en_core_web_sm` model)

2. **Phrase Matching**: Uses spaCy's `PhraseMatcher` with the `LOWER` attribute for case-insensitive matching
   ```python
   self.hard_skill_matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")
   ```

3. **Pattern Matching**: Pre-compiled regex patterns scan for experience and education requirements

4. **Deduplication**: Results are collected in sets to eliminate duplicates, then sorted alphabetically

**Advantages**:
- Fast execution (no model inference required)
- Deterministic results
- Low memory footprint
- No false positives for known skills

**Limitations**:
- Cannot recognize skills not in the taxonomy
- May miss skill variations or synonyms
- Requires manual taxonomy updates

#### 2. ML-Based Extraction

**Technology**: Sentence Transformers (all-MiniLM-L6-v2)

**How it works**:

1. **Text Chunking**: Input text is split into meaningful segments using delimiters (bullets, newlines, commas, etc.)
   ```python
   chunks = re.split(r'[•\n\r,;]|\s{2,}|[-–—](?=\s)', text)
   ```

2. **Embedding Generation**: Each text chunk is converted to a 384-dimensional vector using the sentence transformer model

3. **Precomputed Skill Embeddings**: All skills in the taxonomy are pre-embedded at initialization for efficient comparison

4. **Cosine Similarity Matching**:
   ```python
   similarity_matrix = np.dot(chunk_embeddings_norm, skill_embeddings_norm.T)
   ```

5. **Threshold Filtering**: Skills exceeding the similarity threshold are returned
   - Hard skills threshold: `0.5`
   - Soft skills threshold: `0.55` (slightly higher to reduce false positives)

**Advantages**:
- Semantic understanding (recognizes related terms)
- Can match paraphrased skills
- Handles variations in terminology
- Confidence scores available

**Limitations**:
- Slower than rule-based (requires model inference)
- Higher memory usage (~100MB for model)
- May produce false positives with low thresholds

### Skill Taxonomy

The taxonomy contains **500+ skills** organized into categories:

| Category | Examples | Count |
|----------|----------|-------|
| Programming Languages | Python, Java, JavaScript, Go, Rust | 35 |
| Web Technologies | React, Angular, Vue, Node.js, Django | 40 |
| Databases | PostgreSQL, MongoDB, Redis, Elasticsearch | 22 |
| Cloud & DevOps | AWS, Azure, Docker, Kubernetes, Terraform | 35 |
| Data & ML | TensorFlow, PyTorch, Pandas, Spark | 45 |
| Tools | Git, Jira, Postman, Agile, CI/CD | 40 |
| Soft Skills | Communication, Leadership, Problem-solving | 40 |

**Taxonomy Location**: `src/extractors/rule_based.py` → `SkillTaxonomy` class

### Experience & Education Extraction

Both methods use identical regex patterns for experience and education:

**Experience Patterns**:
```regex
(\d+)\+?\s*(?:to|-)\s*(\d+)?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)?
(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)
minimum\s+(?:of\s+)?(\d+)\s*(?:years?|yrs?)
at\s+least\s+(\d+)\s*(?:years?|yrs?)
```

**Matches**:
- "5+ years of experience"
- "3-5 years experience"
- "minimum 2 years"
- "at least 3 yrs"

**Education Patterns**:
```regex
(?:bachelor'?s?|bs|ba|b\.s\.|b\.a\.)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?
(?:master'?s?|ms|ma|m\.s\.|m\.a\.|mba)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?
(?:ph\.?d\.?|doctorate)\s*(?:degree)?(?:\s+in\s+[\w\s]+)?
```

**Matches**:
- "Bachelor's degree in Computer Science"
- "MS in Data Science"
- "Ph.D. preferred"
- "MBA or equivalent"

---

## Gap Analysis Tool

### Gap Analysis Overview

The Gap Analysis tool compares skills extracted from a resume against those required by a job posting to:

1. Identify **matched skills** (skills you have that the job requires)
2. Identify **missing skills** (skills the job requires that you lack)
3. Calculate a **match score** indicating overall job fit

### Matching Algorithm

**Step 1: Skill Extraction**
```
Resume Text → Extractor → Resume Skills (hard + soft)
Job Text → Extractor → Job Skills (hard + soft)
```

**Step 2: Normalization**
All skills are normalized for comparison:
```python
def _normalize_skill(self, skill: str) -> str:
    return skill.lower().strip()
```

**Step 3: Set Operations**
```python
resume_normalized = {normalize(s) for s in resume_skills}
job_normalized = {normalize(s) for s in job_skills}

matched = resume_normalized & job_normalized  # Intersection
missing = job_normalized - resume_normalized  # Difference
```

### Score Calculation

The match percentage is calculated using a **weighted formula**:

```
Match % = (Hard Skill Coverage × 0.7) + (Soft Skill Coverage × 0.3)
```

**Why this weighting?**
- Hard skills (70%): Technical skills are typically must-haves and more objective to evaluate
- Soft skills (30%): Important but often harder to verify from text alone

**Individual Coverage Calculation**:
```python
hard_skill_coverage = (matched_hard / total_job_hard_skills) × 100
soft_skill_coverage = (matched_soft / total_job_soft_skills) × 100
```

**Edge Cases**:
- If job has 0 hard skills → hard_skill_coverage = 100%
- If job has 0 soft skills → soft_skill_coverage = 100%
- If job has 0 total skills → match_percentage = 100%

### Output Structure

```python
@dataclass
class SkillGapResult:
    job_skills: ExtractionResult          # All skills from job posting
    resume_skills: ExtractionResult       # All skills from resume
    matched_hard_skills: List[str]        # Hard skills you have
    matched_soft_skills: List[str]        # Soft skills you have
    missing_hard_skills: List[str]        # Hard skills you need
    missing_soft_skills: List[str]        # Soft skills you need
    match_percentage: float               # Overall match (0-100)
    hard_skill_coverage: float            # Hard skill match (0-100)
    soft_skill_coverage: float            # Soft skill match (0-100)
```

---

## API Reference

### POST /extract

Extract skills from a job description.

**Request**:
```json
{
  "description": "Job description text...",
  "method": "rule"  // or "ml"
}
```

**Response**:
```json
{
  "hard_skills": ["python", "javascript", "react"],
  "soft_skills": ["communication", "teamwork"],
  "experience": ["5+ years"],
  "education": ["bachelor's degree"]
}
```

### POST /analyze-gap

Compare resume against job posting.

**Request**:
```json
{
  "resume_description": "Resume text...",
  "job_description": "Job posting text...",
  "method": "rule"  // or "ml"
}
```

**Response**:
```json
{
  "job_skills": { ... },
  "resume_skills": { ... },
  "matched_hard_skills": ["python", "react"],
  "matched_soft_skills": ["communication"],
  "missing_hard_skills": ["kubernetes", "terraform"],
  "missing_soft_skills": ["leadership"],
  "match_percentage": 65.5,
  "hard_skill_coverage": 60.0,
  "soft_skill_coverage": 78.5
}
```

---

## Technical Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│  ┌─────────────────┐    ┌─────────────────────────────────┐ │
│  │  Extract Skills │    │        Gap Analysis             │ │
│  │  - Text Input   │    │  - Resume Input                 │ │
│  │  - Method Toggle│    │  - Job Input                    │ │
│  │  - Results View │    │  - Match Score + Skill Lists    │ │
│  └────────┬────────┘    └─────────────┬───────────────────┘ │
└───────────┼────────────────────────────┼────────────────────┘
            │                            │
            ▼                            ▼
┌───────────────────────────────────────────────────────────┐
│                    FastAPI Backend                         │
│  ┌──────────────┐    ┌────────────────────────────────┐   │
│  │ /extract     │    │ /analyze-gap                   │   │
│  └──────┬───────┘    └─────────────┬──────────────────┘   │
└─────────┼──────────────────────────┼──────────────────────┘
          │                          │
          ▼                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    Extraction Layer                          │
│                                                              │
│  ┌────────────────────┐    ┌────────────────────────────┐   │
│  │ RuleBasedExtractor │    │    MLBasedExtractor        │   │
│  │                    │    │                            │   │
│  │ • spaCy NLP        │    │ • Sentence Transformers    │   │
│  │ • PhraseMatcher    │    │ • Cosine Similarity        │   │
│  │ • Regex Patterns   │    │ • Threshold Filtering      │   │
│  └────────────────────┘    └────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  SkillTaxonomy                        │   │
│  │  • 500+ categorized skills                           │   │
│  │  • Programming, Web, Cloud, Data, Soft Skills        │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                SkillGapAnalyzer                       │   │
│  │  • Set-based matching                                │   │
│  │  • Weighted score calculation                        │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### File Structure

```
src/
├── extractors/
│   ├── rule_based.py      # Rule-based extractor + SkillTaxonomy
│   └── ml_based.py        # ML-based extractor
├── gap_analyzer.py        # Gap analysis logic
└── ...

api/
└── main.py               # FastAPI endpoints

static/
└── index.html            # Frontend SPA
```

### Dependencies

| Package | Purpose |
|---------|---------|
| spaCy | NLP pipeline, PhraseMatcher |
| sentence-transformers | Semantic embeddings |
| FastAPI | REST API framework |
| numpy | Vector operations |

---

## Method Comparison

| Aspect | Rule-Based | ML-Based |
|--------|------------|----------|
| Speed | Fast (~10ms) | Slower (~200ms) |
| Memory | Low (~50MB) | Higher (~150MB) |
| Accuracy | Exact matches only | Semantic understanding |
| False Positives | None | Possible with low threshold |
| Extensibility | Requires taxonomy updates | Adapts to new terminology |
| Best For | Known skill lists | Varied job descriptions |

**Recommendation**:
- Use **Rule-Based** for quick, deterministic extraction of standard skills
- Use **ML-Based** when job descriptions use non-standard terminology or you need semantic matching
