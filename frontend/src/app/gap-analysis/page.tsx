"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Loader2, Scale, X, CheckCircle, AlertCircle } from "lucide-react";
import { cn } from "@/lib/utils";

interface SkillGapResult {
    match_percentage: number;
    hard_skill_coverage: number;
    soft_skill_coverage: number;
    matched_hard_skills: string[];
    missing_hard_skills: string[];
    matched_soft_skills: string[];
    missing_soft_skills: string[];
}

export default function GapAnalysisPage() {
    const [resumeText, setResumeText] = useState("");
    const [jobText, setJobText] = useState("");
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<SkillGapResult | null>(null);
    const [method, setMethod] = useState<"rule" | "ml">("rule");

    const handleAnalyze = async () => {
        if (!resumeText.trim() || !jobText.trim()) return;

        setLoading(true);
        setResult(null);

        try {
            const response = await fetch("/api/py/analyze-gap", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    resume_description: resumeText,
                    job_description: jobText,
                    method,
                }),
            });

            if (!response.ok) throw new Error("Failed to analyze gap");

            const data = await response.json();
            setResult(data);
        } catch (error) {
            console.error(error);
            alert("Failed to analyze gap. Please ensure the backend is running.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container mx-auto px-4 py-8 max-w-6xl">
            <div className="space-y-4 mb-10 text-center">
                <h1 className="text-3xl md:text-4xl font-bold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-primary to-primary/60">
                    Skill Gap Analysis
                </h1>
                <p className="text-muted-foreground text-lg max-w-2xl mx-auto">
                    Compare your resume against a job description to uncover missing skills and optimize your application.
                </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                <div className="space-y-2">
                    <div className="flex items-center justify-between h-[32px]">
                        <label className="text-sm font-medium pl-1">Resume Text</label>
                    </div>
                    <div className="relative">
                        <textarea
                            value={resumeText}
                            onChange={(e) => setResumeText(e.target.value)}
                            placeholder="Paste your resume content here..."
                            className="w-full h-64 p-4 rounded-xl border bg-card/50 backdrop-blur-sm resize-none focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all shadow-sm font-mono text-xs leading-relaxed"
                        />
                        {resumeText && (
                            <button
                                onClick={() => setResumeText("")}
                                className="absolute top-4 right-4 p-1 rounded-full hover:bg-muted/80 text-muted-foreground transition-colors"
                            >
                                <X className="h-3 w-3" />
                            </button>
                        )}
                    </div>
                </div>
                <div className="space-y-2">
                    <div className="flex items-center justify-between">
                        <label className="text-sm font-medium pl-1">Job Description</label>
                        <div className="flex items-center gap-2 text-xs bg-muted p-1 rounded-lg scale-90 origin-right">
                            <button
                                onClick={() => setMethod("rule")}
                                className={cn(
                                    "px-3 py-1 rounded-md transition-all",
                                    method === "rule" ? "bg-background shadow-sm text-foreground" : "text-muted-foreground hover:text-foreground"
                                )}
                            >
                                Rule-Based
                            </button>
                            <button
                                onClick={() => setMethod("ml")}
                                className={cn(
                                    "px-3 py-1 rounded-md transition-all",
                                    method === "ml" ? "bg-background shadow-sm text-foreground" : "text-muted-foreground hover:text-foreground"
                                )}
                            >
                                ML Model
                            </button>
                        </div>
                    </div>
                    <div className="relative">
                        <textarea
                            value={jobText}
                            onChange={(e) => setJobText(e.target.value)}
                            placeholder="Paste job description here..."
                            className="w-full h-64 p-4 rounded-xl border bg-card/50 backdrop-blur-sm resize-none focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all shadow-sm font-mono text-xs leading-relaxed"
                        />
                        {jobText && (
                            <button
                                onClick={() => setJobText("")}
                                className="absolute top-4 right-4 p-1 rounded-full hover:bg-muted/80 text-muted-foreground transition-colors"
                            >
                                <X className="h-3 w-3" />
                            </button>
                        )}
                    </div>
                </div>
            </div>

            <div className="flex justify-center mb-12">
                <button
                    onClick={handleAnalyze}
                    disabled={loading || !resumeText.trim() || !jobText.trim()}
                    className="w-full lg:w-1/3 h-12 rounded-xl bg-primary text-primary-foreground font-medium flex items-center justify-center gap-2 hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-primary/20"
                >
                    {loading ? <Loader2 className="h-5 w-5 animate-spin" /> : <Scale className="h-5 w-5" />}
                    {loading ? "Analyzing Gap..." : "Compare & Analyze"}
                </button>
            </div>

            <AnimatePresence>
                {result && (
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0 }}
                        className="space-y-8"
                    >
                        {/* Score Result */}
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            <ScoreCard
                                title="Match Score"
                                score={result.match_percentage}
                                color={result.match_percentage > 70 ? "green" : result.match_percentage > 40 ? "yellow" : "red"}
                                icon={<Scale className="h-5 w-5" />}
                            />
                            <ScoreCard
                                title="Hard Skills Coverage"
                                score={result.hard_skill_coverage}
                                color="indigo"
                            />
                            <ScoreCard
                                title="Soft Skills Coverage"
                                score={result.soft_skill_coverage}
                                color="purple"
                            />
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                            <div className="space-y-6">
                                <Section
                                    title="Mathed Hard Skills"
                                    items={result.matched_hard_skills}
                                    icon={<CheckCircle className="h-4 w-4" />}
                                    variant="success"
                                />
                                <Section
                                    title="Matched Soft Skills"
                                    items={result.matched_soft_skills}
                                    icon={<CheckCircle className="h-4 w-4" />}
                                    variant="success"
                                />
                            </div>
                            <div className="space-y-6">
                                <Section
                                    title="Missing Hard Skills"
                                    items={result.missing_hard_skills}
                                    icon={<AlertCircle className="h-4 w-4" />}
                                    variant="danger"
                                />
                                <Section
                                    title="Missing Soft Skills"
                                    items={result.missing_soft_skills}
                                    icon={<AlertCircle className="h-4 w-4" />}
                                    variant="danger"
                                />
                            </div>
                        </div>

                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
}

function ScoreCard({ title, score, color, icon }: { title: string; score: number; color: string; icon?: React.ReactNode }) {
    const colorMap: Record<string, string> = {
        green: "text-green-500 bg-green-500/10 border-green-500/20",
        yellow: "text-yellow-500 bg-yellow-500/10 border-yellow-500/20",
        red: "text-red-500 bg-red-500/10 border-red-500/20",
        indigo: "text-indigo-500 bg-indigo-500/10 border-indigo-500/20",
        purple: "text-purple-500 bg-purple-500/10 border-purple-500/20",
    }

    return (
        <div className={cn("p-6 rounded-2xl border bg-card/50 backdrop-blur-sm flex flex-col items-center justify-center gap-2", colorMap[color])}>
            <div className="flex items-center gap-2 text-sm font-medium opacity-80 uppercase tracking-widest">
                {icon}
                {title}
            </div>
            <div className="text-4xl font-bold">
                {Math.round(score)}%
            </div>
        </div>
    )
}

function Section({ title, items, icon, variant }: { title: string; items: string[]; icon?: React.ReactNode; variant: "success" | "danger" }) {
    if (!items.length) return null;

    const styles = variant === "success"
        ? "bg-emerald-500/10 text-emerald-600 border-emerald-500/20"
        : "bg-red-500/10 text-red-600 border-red-500/20";

    return (
        <div className="space-y-3">
            <div className="flex items-center gap-2">
                {icon}
                <h3 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">{title}</h3>
            </div>
            <div className="flex flex-wrap gap-2">
                {items.map((item, i) => (
                    <span
                        key={i}
                        className={cn(
                            "px-3 py-1.5 rounded-lg text-sm font-medium border transition-colors",
                            styles
                        )}
                    >
                        {item}
                    </span>
                ))}
            </div>
        </div>
    );
}
