# Product Requirements Document: Job Skill Extractor

## Overview
An NLP system that extracts skills from job postings, comparing classical (rule-based) vs modern (ML-based) approaches, deployed as a web application.

## Goals
1. Build a robust skill extraction pipeline for job postings
2. Compare classical NLP approaches (spaCy, regex) with modern ML approaches (transformers)
3. Deploy as an interactive web application for demonstration
4. Provide detailed analysis and visualization of extracted skills

## Features

### Core Features
| Feature | Description | Acceptance Criteria |
|---------|-------------|---------------------|
| Data Collection | Load LinkedIn job postings from Kaggle | Successfully download and store 33K+ postings |
| Text Preprocessing | Clean and normalize job descriptions | Remove HTML, normalize text, deduplicate |
| Rule-Based Extraction | Extract skills using spaCy PhraseMatcher | Identify hard skills, soft skills, requirements |
| ML-Based Extraction | Extract skills using transformer models | Leverage sentence-transformers for semantic matching |
| Comparison Analysis | Compare extraction approaches | Generate accuracy metrics and visualizations |
| Web API | REST API for skill extraction | FastAPI endpoints for single/batch extraction |
| Frontend UI | Interactive web interface | Upload postings, view extracted skills |

### Skill Categories
- **Hard Skills**: Programming languages, tools, frameworks, databases, cloud platforms
- **Soft Skills**: Communication, leadership, teamwork, problem-solving
- **Requirements**: Years of experience, education level, certifications

## Tech Stack

### Backend
- **Python 3.10+**: Core language
- **FastAPI**: Web framework for REST API
- **spaCy**: NLP library for rule-based extraction
- **sentence-transformers**: Semantic similarity for ML extraction
- **transformers**: Hugging Face models
- **pandas**: Data manipulation
- **scikit-learn**: ML utilities and evaluation

### Frontend
- **HTML/CSS/JavaScript**: Simple interactive UI
- **Fetch API**: API communication

### Data
- **Dataset**: LinkedIn Job Postings (Kaggle: arshkon/linkedin-job-postings)
- **Size**: 33,000+ job postings
- **Fields**: Job title, description, company, location, etc.

## Milestones

### Phase 1: Project Setup & Data Pipeline
- [x] Create project structure
- [x] Set up dependencies
- [ ] Implement data collector
- [ ] Implement preprocessor
- [ ] Verify data pipeline

### Phase 2: Rule-Based Extraction
- [ ] Build skill taxonomy
- [ ] Implement spaCy PhraseMatcher
- [ ] Add pattern matching for requirements
- [ ] Test on sample data

### Phase 3: ML-Based Extraction
- [ ] Implement sentence-transformer approach
- [ ] Fine-tune or use pre-trained models
- [ ] Evaluate against rule-based

### Phase 4: API Development
- [ ] Create FastAPI application
- [ ] Implement extraction endpoints
- [ ] Add batch processing support

### Phase 5: Frontend & Deployment
- [ ] Build interactive UI
- [ ] Connect to API
- [ ] Deploy application

## Success Metrics
1. **Extraction Accuracy**: >80% precision on known skill sets
2. **Performance**: <2 seconds per job posting extraction
3. **Coverage**: Extract skills from 90%+ of postings
4. **API Response Time**: <500ms for single extraction

## Constraints
- Dataset is static (point-in-time snapshot)
- Extraction quality depends on job posting format
- Skill taxonomy requires periodic updates

## Future Enhancements
- Real-time job posting scraping
- Skill trend analysis over time
- Resume-to-job matching
- Salary correlation with skills
