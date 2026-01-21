"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Loader2, Sparkles, X } from "lucide-react";
import { cn } from "@/lib/utils";

// Types
interface ExtractionResult {
    hard_skills: string[];
    soft_skills: string[];
    experience: string[];
    education: string[];
}

export default function ExtractPage() {
    const [text, setText] = useState("");
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<ExtractionResult | null>(null);
    const [method, setMethod] = useState<"rule" | "ml">("rule");

    const handleExtract = async () => {
        if (!text.trim()) return;

        setLoading(true);
        setResult(null);

        try {
            const response = await fetch("/api/py/extract", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ description: text, method }),
            });

            if (!response.ok) throw new Error("Failed to extract skills");

            const data = await response.json();
            setResult(data);
        } catch (error) {
            console.error(error);
            alert("Failed to extract skills. Please ensure the backend is running.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container mx-auto px-4 py-12 max-w-5xl">
            <div className="space-y-4 mb-10 text-center">
                <h1 className="text-3xl md:text-4xl font-bold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-primary to-primary/60">
                    Job Skill Extractor
                </h1>
                <p className="text-muted-foreground text-lg max-w-2xl mx-auto">
                    Paste a job description below to automatically identify hard skills, soft skills, and other requirements.
                </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <div className="space-y-4">
                    <div className="flex items-center justify-between">
                        <label className="text-sm font-medium">Job Description</label>
                        <div className="flex items-center gap-2 text-xs bg-muted p-1 rounded-lg">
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
                    <div className="relative group">
                        <textarea
                            value={text}
                            onChange={(e) => setText(e.target.value)}
                            placeholder="Paste job description here..."
                            className="w-full h-[500px] p-4 rounded-xl border bg-card/50 backdrop-blur-sm resize-none focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all shadow-sm font-mono text-sm leading-relaxed"
                        />
                        {text && (
                            <button
                                onClick={() => setText("")}
                                className="absolute top-4 right-4 p-1 rounded-full hover:bg-muted/80 text-muted-foreground transition-colors"
                            >
                                <X className="h-4 w-4" />
                            </button>
                        )}
                    </div>
                    <button
                        onClick={handleExtract}
                        disabled={loading || !text.trim()}
                        className="w-full h-12 rounded-xl bg-primary text-primary-foreground font-medium flex items-center justify-center gap-2 hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-primary/20"
                    >
                        {loading ? <Loader2 className="h-5 w-5 animate-spin" /> : <Sparkles className="h-5 w-5" />}
                        {loading ? "Analyzing..." : "Extract Skills"}
                    </button>
                </div>

                <div className="relative min-h-[500px] rounded-xl border bg-card/50 backdrop-blur-sm p-6 shadow-sm overflow-y-auto">
                    {!result && !loading && (
                        <div className="absolute inset-0 flex flex-col items-center justify-center text-muted-foreground p-8 text-center space-y-4">
                            <div className="h-20 w-20 rounded-2xl bg-muted/50 flex items-center justify-center">
                                <Sparkles className="h-10 w-10 opacity-20" />
                            </div>
                            <p>Results will appear here after analysis</p>
                        </div>
                    )}

                    {loading && (
                        <div className="absolute inset-0 flex flex-col items-center justify-center space-y-4">
                            <Loader2 className="h-8 w-8 animate-spin text-primary" />
                            <p className="text-sm text-muted-foreground animate-pulse">Processing job description...</p>
                        </div>
                    )}

                    <AnimatePresence>
                        {result && (
                            <motion.div
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                exit={{ opacity: 0 }}
                                className="space-y-8"
                            >
                                <Section title="Hard Skills" items={result.hard_skills} color="indigo" />
                                <Section title="Soft Skills" items={result.soft_skills} color="purple" />
                                <Section title="Experience" items={result.experience} color="blue" />
                                <Section title="Education" items={result.education} color="emerald" />
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </div>
        </div>
    );
}

function Section({ title, items, color }: { title: string; items: string[]; color: string }) {
    if (!items.length) return null;

    const colors: Record<string, string> = {
        indigo: "bg-indigo-500/10 text-indigo-500 border-indigo-500/20",
        purple: "bg-purple-500/10 text-purple-500 border-purple-500/20",
        blue: "bg-blue-500/10 text-blue-500 border-blue-500/20",
        emerald: "bg-emerald-500/10 text-emerald-500 border-emerald-500/20",
    };

    return (
        <div className="space-y-3">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">{title}</h3>
            <div className="flex flex-wrap gap-2">
                {items.map((item, i) => (
                    <span
                        key={i}
                        className={cn(
                            "px-3 py-1.5 rounded-lg text-sm font-medium border transition-colors",
                            colors[color] || "bg-muted text-muted-foreground"
                        )}
                    >
                        {item}
                    </span>
                ))}
            </div>
        </div>
    );
}
