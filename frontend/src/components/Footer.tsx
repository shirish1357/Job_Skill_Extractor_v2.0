export function Footer() {
    return (
        <footer className="w-full border-t border-border bg-background py-6">
            <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
                <p>
                    Powered by models validated on <a href="https://www.kaggle.com/datasets/arshkon/linkedin-job-postings" target="_blank" rel="noopener noreferrer" className="font-medium text-foreground hover:underline">Kaggle LinkedIn Job Data (2023-2024)</a>.
                </p>
                <p className="mt-1 text-xs opacity-70">
                    Built by Shirish Ghimire as a passion project. Not for commercial use.
                </p>
            </div>
        </footer>
    );
}
