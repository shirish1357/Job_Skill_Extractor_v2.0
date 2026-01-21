# Job Skill Extractor

An NLP system that extracts skills from job postings, comparing classical (rule-based) vs modern (ML-based) approaches.

## Features

- **Data Pipeline**: Download and preprocess LinkedIn job postings from Kaggle
- **Rule-Based Extraction**: Extract skills using spaCy PhraseMatcher and regex patterns
- **ML-Based Extraction**: Semantic skill matching with sentence-transformers
- **Comparison Analysis**: Compare both approaches on accuracy and performance
- **REST API**: FastAPI endpoints for skill extraction
- **Web Interface**: Interactive frontend with real-time extraction

## Project Structure

```
skill-extractor/
├── api/                    # FastAPI application
│   └── main.py
├── static/                 # Web interface
│   └── index.html
├── data/
│   ├── raw/               # Raw downloaded data
│   └── processed/         # Cleaned data
├── notebooks/
│   └── eda_and_modeling.ipynb
├── src/
│   ├── data_collector.py  # Kaggle dataset loader
│   ├── preprocessor.py    # Text cleaning
│   ├── comparison.py      # Method comparison
│   └── extractors/
│       ├── rule_based.py  # spaCy-based extraction
│       └── ml_based.py    # Sentence-transformers extraction
├── main.py               # CLI entry point
├── requirements.txt
└── README.md
```

## Quick Start (Local Deployment)

```bash
# 1. Navigate to project directory
cd skill-extractor

# 2. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the application
python main.py api --port 8000

# 5. Open browser to http://localhost:8000
```

## Usage

### Web Interface

Start the server and visit http://localhost:8000 for the interactive web UI:
- Paste any job description
- Toggle between Rule-Based and ML-Based extraction
- View extracted skills, experience, and education requirements

### Command Line Interface

```bash
# Run a demo extraction (rule-based)
python main.py demo

# Run demo with ML-based extraction
python main.py demo --method ml

# Extract skills from text
python main.py extract "Looking for Python developer with 3+ years experience..." --method rule

# Compare rule-based vs ML-based extraction
python main.py compare

# Download dataset from Kaggle
python main.py collect --sample-size 1000

# Preprocess the data
python main.py preprocess

# Run full pipeline
python main.py pipeline --sample-size 1000

# Start API server
python main.py api --port 8000
```

### API Usage

Start the server:
```bash
python main.py api
```

Make requests:
```bash
# Health check
curl http://localhost:8000/health

# Extract skills (rule-based)
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"description": "Looking for a Python developer with 5+ years experience in Django and AWS"}'

# Extract skills (ML-based)
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"description": "Looking for a Python developer with 5+ years experience in Django and AWS", "method": "ml"}'

# Batch extraction
curl -X POST http://localhost:8000/extract/batch \
  -H "Content-Type: application/json" \
  -d '{"postings": [{"description": "Job 1..."}, {"description": "Job 2..."}], "method": "rule"}'
```

API Documentation available at: http://localhost:8000/docs

## Extraction Methods

### Rule-Based (Default)
- Uses spaCy PhraseMatcher for exact skill matching
- Regex patterns for experience and education
- Fast and precise
- Best for: High throughput, production use

### ML-Based
- Uses sentence-transformers (all-MiniLM-L6-v2) for semantic similarity
- Finds skill variations and related terms
- Higher recall, may find more skills
- Best for: Comprehensive extraction, analysis

## Skill Categories

### Hard Skills (200+)
- Programming languages (Python, Java, JavaScript, etc.)
- Web technologies (React, Django, Node.js, etc.)
- Databases (SQL, MongoDB, PostgreSQL, etc.)
- Cloud & DevOps (AWS, Docker, Kubernetes, etc.)
- Data & ML (TensorFlow, pandas, Spark, etc.)

### Soft Skills (40+)
- Communication, teamwork, leadership
- Problem-solving, critical thinking
- Time management, organization

### Requirements
- Years of experience (e.g., "3+ years", "5-7 years")
- Education level (Bachelor's, Master's, PhD)

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web interface |
| `/api` | GET | API information |
| `/health` | GET | Health check |
| `/extract` | POST | Extract skills from single posting |
| `/extract/batch` | POST | Extract skills from multiple postings |
| `/docs` | GET | Swagger API documentation |

## Configuration

### Kaggle Setup (Optional - for data collection)

To download the dataset, you need Kaggle API credentials:

1. Create a Kaggle account at https://www.kaggle.com
2. Go to Account Settings > API > Create New Token
3. Save `kaggle.json` to `~/.kaggle/kaggle.json`

## Roadmap

- [x] Project setup and documentation
- [x] Data collection pipeline
- [x] Text preprocessing
- [x] Rule-based skill extraction
- [x] ML-based extraction with transformers
- [x] Comparison analysis
- [x] FastAPI backend
- [x] Frontend interface
- [x] Local deployment
- [ ] Cloud deployment (Docker)

## License

MIT License
