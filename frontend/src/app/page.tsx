"use client";

import Link from "next/link";
import { ArrowRight, BrainCircuit, FileSearch, Scale } from "lucide-react";
import { motion } from "framer-motion";

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center min-h-[calc(100vh-3.5rem)] px-4 py-16 sm:px-8 bg-grid-white/[0.02] relative overflow-hidden">
      {/* Background gradients */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[500px] bg-indigo-500/20 rounded-full blur-[100px] -z-10 opacity-30 pointer-events-none" />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="text-center max-w-3xl space-y-6 relative z-10"
      >
        <div className="inline-flex items-center gap-2 rounded-full border border-border bg-muted/50 px-3 py-1 text-sm font-medium text-muted-foreground backdrop-blur">
          <span className="flex h-2 w-2 rounded-full bg-green-500 animate-pulse" />
          <span>v2.0 Now Available</span>
        </div>

        <h1 className="text-4xl font-extrabold tracking-tight sm:text-6xl md:text-7xl">
          Master Your <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-500 to-purple-600">Career Path</span>
        </h1>

        <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
          Intelligent skill extraction and gap analysis to help you tailor your resume and land your dream job. Powered by advanced NLP.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-4 pt-4">
          <Link
            href="/extract"
            className="inline-flex h-12 items-center justify-center rounded-lg bg-primary px-8 text-sm font-medium text-primary-foreground shadow-lg shadow-primary/20 transition-all hover:bg-primary/90 hover:scale-105 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
          >
            Extract Skills
            <ArrowRight className="ml-2 h-4 w-4" />
          </Link>
          <Link
            href="/gap-analysis"
            className="inline-flex h-12 items-center justify-center rounded-lg border border-input bg-background/50 px-8 text-sm font-medium shadow-sm backdrop-blur transition-all hover:bg-accent hover:text-accent-foreground hover:scale-105 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
          >
            Analyze Gap
          </Link>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="grid grid-cols-1 md:grid-cols-3 gap-8 mt-24 max-w-6xl w-full"
      >
        <div className="group rounded-2xl border border-border/50 bg-card/50 p-6 backdrop-blur-sm transition-all hover:bg-card hover:shadow-xl hover:border-indigo-500/20 hover:-translate-y-1">
          <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-lg bg-indigo-500/10 text-indigo-500 group-hover:bg-indigo-500/20 transition-colors">
            <FileSearch className="h-6 w-6" />
          </div>
          <h3 className="mb-2 text-lg font-semibold">Smart Extraction</h3>
          <p className="text-muted-foreground">
            Automatically identify hard and soft skills from any job description using rule-based or ML models.
          </p>
        </div>
        <div className="group rounded-2xl border border-border/50 bg-card/50 p-6 backdrop-blur-sm transition-all hover:bg-card hover:shadow-xl hover:border-purple-500/20 hover:-translate-y-1">
          <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-lg bg-purple-500/10 text-purple-500 group-hover:bg-purple-500/20 transition-colors">
            <Scale className="h-6 w-6" />
          </div>
          <h3 className="mb-2 text-lg font-semibold">Gap Analysis</h3>
          <p className="text-muted-foreground">
            Compare your resume against job requirements to find missing skills and improve your match score.
          </p>
        </div>
        <div className="group rounded-2xl border border-border/50 bg-card/50 p-6 backdrop-blur-sm transition-all hover:bg-card hover:shadow-xl hover:border-pink-500/20 hover:-translate-y-1">
          <div className="mb-4 inline-flex h-12 w-12 items-center justify-center rounded-lg bg-pink-500/10 text-pink-500 group-hover:bg-pink-500/20 transition-colors">
            <BrainCircuit className="h-6 w-6" />
          </div>
          <h3 className="mb-2 text-lg font-semibold">AI Powered</h3>
          <p className="text-muted-foreground">
            Leveraging state-of-the-art Natural Language Processing to understand context and nuance.
          </p>
        </div>
      </motion.div>
    </div>
  );
}
