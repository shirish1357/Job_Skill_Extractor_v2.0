"use client";

import { motion } from "framer-motion";
import { BrainCircuit, Code, User, AlertTriangle, Cpu } from "lucide-react";

export default function AboutPage() {
    return (
        <div className="container mx-auto px-4 py-12 max-w-4xl">
            <div className="space-y-6 text-center mb-16">
                <h1 className="text-4xl font-bold tracking-tight">About This Tool</h1>
                <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
                    Understanding the technology and purpose behind SkillMatrix.
                </p>
            </div>

            <div className="space-y-12">
                {/* Project Context */}
                <section className="space-y-4">
                    <div className="flex items-center gap-3 text-2xl font-semibold text-primary">
                        <User className="h-6 w-6" />
                        <h2>The Project</h2>
                    </div>
                    <div className="p-6 rounded-2xl border bg-card/50 backdrop-blur-sm space-y-4">
                        <p className="leading-relaxed">
                            SkillMatrix is built by <strong>Shirish Ghimire</strong> as a passion project to explore the intersection of Natural Language Processing (NLP) and career development tools.
                        </p>
                        <p className="leading-relaxed">
                            The primary goal of this tool is to empower job seekers by providing them with intelligent insights. By analyzing job descriptions and comparing them against resumes, it helps candidates identify critical skill gaps and tailor their applications to better align with employer expectations.
                        </p>
                        <div className="flex items-start gap-3 p-4 rounded-xl bg-orange-500/10 border border-orange-500/20 text-orange-700 dark:text-orange-400">
                            <AlertTriangle className="h-5 w-5 shrink-0 mt-0.5" />
                            <p className="text-sm">
                                <strong>Disclaimer:</strong> This application is intended for educational and demonstration purposes only. It is not intended for commercial use.
                            </p>
                        </div>
                    </div>
                </section>

                {/* How it Works */}
                <section className="space-y-4">
                    <div className="flex items-center gap-3 text-2xl font-semibold text-primary">
                        <BrainCircuit className="h-6 w-6" />
                        <h2>How It Works</h2>
                    </div>
                    <div className="grid md:grid-cols-2 gap-6">
                        <div className="p-6 rounded-2xl border bg-card/50 backdrop-blur-sm">
                            <h3 className="font-semibold text-lg mb-3 flex items-center gap-2">
                                <Code className="h-5 w-5 text-indigo-500" />
                                Rule-Based Extraction
                            </h3>
                            <p className="text-muted-foreground text-sm leading-relaxed">
                                Our rule-based system combines extensive keyword dictionaries with sophisticated Regular Expressions (Regex). It scans the text for known skill terms and educational requirements.
                            </p>
                            <ul className="list-disc list-inside mt-2 text-sm text-muted-foreground space-y-1">
                                <li><strong>Predefined Dictionary:</strong> Matches thousands of known technical (e.g., "Python", "React") and soft skills.</li>
                                <li><strong>Pattern Matching:</strong> Identifies experience levels (e.g., "5+ years") and education (e.g., "Bachelor's degree") regardless of phrasing.</li>
                                <li><strong>Speed:</strong> Extremely fast and effective for resumes that use standard terminology.</li>
                            </ul>
                        </div>
                        <div className="p-6 rounded-2xl border bg-card/50 backdrop-blur-sm">
                            <h3 className="font-semibold text-lg mb-3 flex items-center gap-2">
                                <Cpu className="h-5 w-5 text-purple-500" />
                                ML-Based Extraction
                            </h3>
                            <p className="text-muted-foreground text-sm leading-relaxed">
                                This method uses state-of-the-art AI to "read" descriptions like a human would. It utilizes the <strong>all-MiniLM-L6-v2</strong> model from Hugging Face to generate vector embeddings for text chunks.
                            </p>
                            <ul className="list-disc list-inside mt-2 text-sm text-muted-foreground space-y-1">
                                <li><strong>Semantic Understanding:</strong> Recognizes "ML" and "Machine Learning" as the same concept.</li>
                                <li><strong>Contextual Matching:</strong> Computes cosine similarity between job requirements and skill definitions to find matches even without exact keyword overlap.</li>
                                <li><strong>Nuance:</strong> Capable of extracting implied soft skills from behavioral descriptions.</li>
                            </ul>
                        </div>
                    </div>
                </section>

                {/* Technical Stack */}
                <section className="space-y-4">
                    <div className="flex items-center gap-3 text-2xl font-semibold text-primary">
                        <Code className="h-6 w-6" />
                        <h2>Under the Hood</h2>
                    </div>
                    <div className="p-6 rounded-2xl border bg-card/50 backdrop-blur-sm">
                        <ul className="space-y-3">
                            <li className="flex gap-3">
                                <span className="font-semibold min-w-32">Models:</span>
                                <span className="text-muted-foreground"><code>all-MiniLM-L6-v2</code> (Sentence Transformer) for semantic similarity.</span>
                            </li>
                            <li className="flex gap-3">
                                <span className="font-semibold min-w-32">Backend:</span>
                                <span className="text-muted-foreground">Python (FastAPI) handling NLP processing and API endpoints.</span>
                            </li>
                            <li className="flex gap-3">
                                <span className="font-semibold min-w-32">Frontend:</span>
                                <span className="text-muted-foreground">Next.js 15, Tailwind CSS, Framer Motion for a responsive and interactive UI.</span>
                            </li>
                            <li className="flex gap-3">
                                <span className="font-semibold min-w-32">Data Source:</span>
                                <span className="text-muted-foreground">Models validated and refined using <a href="https://www.kaggle.com/datasets/arshkon/linkedin-job-postings" target="_blank" rel="noopener noreferrer" className="text-primary hover:underline">Kaggle LinkedIn Job Data (2023-2024)</a>.</span>
                            </li>
                        </ul>
                    </div>
                </section>
            </div>
        </div>
    );
}
