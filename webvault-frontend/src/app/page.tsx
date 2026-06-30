"use client";

import Link from "next/link";
import { useAuthStore } from "@/store/authStore";
import { Button } from "@/components/ui/Button";
import { GlassCard } from "@/components/ui/GlassCard";
import { 
  Shield, Search, Cpu, Globe, Database, FileText, ArrowRight, Zap, RefreshCw, Star
} from "lucide-react";
import { motion } from "framer-motion";

export default function LandingPage() {
  const { isAuthenticated } = useAuthStore();

  return (
    <div className="min-h-screen bg-background text-foreground overflow-hidden font-sans">
      {/* Background Orbs */}
      <div className="absolute top-0 left-1/4 w-96 h-96 bg-primary/20 rounded-full blur-[100px] pointer-events-none" />
      <div className="absolute bottom-10 right-1/4 w-[400px] h-[400px] bg-secondary/15 rounded-full blur-[120px] pointer-events-none" />

      {/* Header */}
      <header className="sticky top-0 z-50 w-full glass-panel border-b border-border/40 py-4 px-6 md:px-12 flex justify-between items-center">
        <div className="flex items-center space-x-2">
          <Globe className="h-7 w-7 text-primary animate-pulse-slow" />
          <span className="text-xl font-bold tracking-tight bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
            WebVault
          </span>
        </div>
        <nav className="hidden md:flex space-x-8 text-sm font-medium">
          <a href="#features" className="hover:text-primary transition-colors">Features</a>
          <a href="#pricing" className="hover:text-primary transition-colors">Pricing</a>
          <a href="#faq" className="hover:text-primary transition-colors">FAQ</a>
        </nav>
        <div className="flex items-center space-x-4">
          {isAuthenticated ? (
            <Button asChild variant="primary" size="sm">
              <Link href="/dashboard">Dashboard</Link>
            </Button>
          ) : (
            <>
              <Button asChild variant="ghost" size="sm">
                <Link href="/login">Login</Link>
              </Button>
              <Button asChild variant="primary" size="sm">
                <Link href="/register">Sign Up</Link>
              </Button>
            </>
          )}
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative pt-24 pb-20 px-6 md:px-12 text-center max-w-5xl mx-auto flex flex-col items-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="inline-flex items-center space-x-2 bg-primary/10 border border-primary/20 text-primary text-xs px-3 py-1.5 rounded-full mb-6"
        >
          <Zap className="h-3 w-3" />
          <span>Local AI Powered Scraper & Indexer</span>
        </motion.div>
        
        <motion.h1
          initial={{ opacity: 0, y: 25 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
          className="text-4xl sm:text-6xl font-extrabold tracking-tight leading-tight"
        >
          Unlock Every Byte of <br />
          <span className="bg-gradient-to-r from-primary via-secondary to-accent bg-clip-text text-transparent">
            The World Wide Web
          </span>
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mt-6 text-lg sm:text-xl text-muted max-w-3xl"
        >
          Crawl any public site autonomously. Extract clean text, images, PDFs, contacts, and structured datasets. Query your indexes instantly with our intelligent full-text search engine.
        </motion.p>

        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="mt-8 flex flex-col sm:flex-row space-y-4 sm:space-y-0 sm:space-x-4"
        >
          <Button asChild variant="primary" size="lg" className="w-full sm:w-auto">
            <Link href="/register">
              Get Started Free <ArrowRight className="ml-2 h-5 w-5" />
            </Link>
          </Button>
          <Button asChild variant="outline" size="lg" className="w-full sm:w-auto">
            <a href="#features">Learn More</a>
          </Button>
        </motion.div>

        {/* Dashboard Mock Preview */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          className="mt-16 w-full rounded-2xl border border-border/40 overflow-hidden shadow-2xl glass-card bg-slate-950/20"
        >
          <div className="flex items-center space-x-2 border-b border-border/40 bg-background/50 px-4 py-3">
            <div className="h-3 w-3 rounded-full bg-rose-500" />
            <div className="h-3 w-3 rounded-full bg-amber-500" />
            <div className="h-3 w-3 rounded-full bg-emerald-500" />
            <div className="w-60 h-4 bg-background/80 rounded-md text-xs text-muted-foreground flex items-center justify-center">
              https://webvault.io/dashboard
            </div>
          </div>
          <div className="p-4 md:p-8 bg-slate-900/60 aspect-[16/9] flex items-center justify-center">
            <div className="text-center space-y-4">
              <RefreshCw className="h-12 w-12 text-primary animate-spin mx-auto" />
              <p className="text-sm font-semibold tracking-wide text-foreground/80">
                Crawling Target: https://example.com...
              </p>
              <div className="w-64 bg-background/30 h-2.5 rounded-full overflow-hidden mx-auto">
                <div className="bg-primary h-full w-2/3 rounded-full" />
              </div>
            </div>
          </div>
        </motion.div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-24 border-t border-border/20 px-6 md:px-12 bg-background/30">
        <div className="max-w-6xl mx-auto text-center">
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight">Powerful Extractor Features</h2>
          <p className="mt-4 text-muted max-w-2xl mx-auto">
            Everything you need to extract clean web data, index pages, and analyze websites.
          </p>

          <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8">
            <GlassCard className="flex flex-col items-center text-center p-8 space-y-4">
              <div className="p-3 bg-primary/10 rounded-xl text-primary">
                <Globe className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-bold">Deep Crawling Engine</h3>
              <p className="text-sm text-muted">
                Autonomously discover and navigate internal links up to configured crawl depth restrictions.
              </p>
            </GlassCard>

            <GlassCard className="flex flex-col items-center text-center p-8 space-y-4">
              <div className="p-3 bg-secondary/10 rounded-xl text-secondary">
                <Database className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-bold">Data Extractors Suite</h3>
              <p className="text-sm text-muted">
                Harvest text, alt image tags, HTML tables, contacts, link relationships, and file downloads.
              </p>
            </GlassCard>

            <GlassCard className="flex flex-col items-center text-center p-8 space-y-4">
              <div className="p-3 bg-accent/10 rounded-xl text-accent">
                <Cpu className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-bold">Local LLM Summaries</h3>
              <p className="text-sm text-muted">
                Run local models to summarize articles, tag keywords, and identify page categories automatically.
              </p>
            </GlassCard>

            <GlassCard className="flex flex-col items-center text-center p-8 space-y-4">
              <div className="p-3 bg-emerald-500/10 rounded-xl text-emerald-500">
                <Search className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-bold">Full-Text search</h3>
              <p className="text-sm text-muted">
                Find content across crawled documents instantly with rich filters, categories, and tags.
              </p>
            </GlassCard>

            <GlassCard className="flex flex-col items-center text-center p-8 space-y-4">
              <div className="p-3 bg-amber-500/10 rounded-xl text-amber-500">
                <FileText className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-bold">Custom PDF Exports</h3>
              <p className="text-sm text-muted">
                Export all findings into beautifully styled PDF summary reports or clean Excel spreadsheets.
              </p>
            </GlassCard>

            <GlassCard className="flex flex-col items-center text-center p-8 space-y-4">
              <div className="p-3 bg-indigo-500/10 rounded-xl text-indigo-500">
                <Shield className="h-8 w-8" />
              </div>
              <h3 className="text-xl font-bold">Safe Scrapes</h3>
              <p className="text-sm text-muted">
                Full compatibility with robots.txt directives and configured rate limits.
              </p>
            </GlassCard>
          </div>
        </div>
      </section>

      {/* Pricing Section */}
      <section id="pricing" className="py-24 border-t border-border/20 px-6 md:px-12">
        <div className="max-w-6xl mx-auto text-center">
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight">Flexible Plans</h2>
          <p className="mt-4 text-muted max-w-2xl mx-auto">
            Choose the crawl capacity plan that works for you.
          </p>

          <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8">
            <GlassCard className="p-8 space-y-6 flex flex-col justify-between text-left">
              <div className="space-y-2">
                <h3 className="text-2xl font-bold">Free</h3>
                <p className="text-sm text-muted">For testing the platform features.</p>
                <div className="text-3xl font-extrabold">$0<span className="text-sm text-muted font-normal">/month</span></div>
              </div>
              <ul className="space-y-3 text-sm">
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>10 Crawl runs / month</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>Max 50 pages / run</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>Basic text extraction</span>
                </li>
              </ul>
              <Button asChild variant="outline" className="w-full">
                <Link href="/register">Sign Up Free</Link>
              </Button>
            </GlassCard>

            <GlassCard className="p-8 space-y-6 flex flex-col justify-between text-left border-primary/60 relative">
              <div className="absolute top-0 right-6 -translate-y-1/2 bg-primary text-white text-xs px-3 py-1 rounded-full font-semibold">
                Popular
              </div>
              <div className="space-y-2">
                <h3 className="text-2xl font-bold">Pro</h3>
                <p className="text-sm text-muted">For professionals and marketers.</p>
                <div className="text-3xl font-extrabold">$29<span className="text-sm text-muted font-normal">/month</span></div>
              </div>
              <ul className="space-y-3 text-sm">
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>100 Crawl runs / month</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>Max 500 pages / run</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>Local AI Summarization & Tags</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>Excel & PDF Exports</span>
                </li>
              </ul>
              <Button asChild variant="primary" className="w-full">
                <Link href="/register">Get Started Pro</Link>
              </Button>
            </GlassCard>

            <GlassCard className="p-8 space-y-6 flex flex-col justify-between text-left">
              <div className="space-y-2">
                <h3 className="text-2xl font-bold">Enterprise</h3>
                <p className="text-sm text-muted">For heavy crawl capacity.</p>
                <div className="text-3xl font-extrabold">$99<span className="text-sm text-muted font-normal">/month</span></div>
              </div>
              <ul className="space-y-3 text-sm">
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>Unlimited crawls</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>Max 5,000 pages / run</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>Dedicated processing queue</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Star className="h-4 w-4 text-primary" />
                  <span>24/7 Premium support</span>
                </li>
              </ul>
              <Button asChild variant="outline" className="w-full">
                <Link href="/register">Contact Sales</Link>
              </Button>
            </GlassCard>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 border-t border-border/20 text-center text-sm text-muted bg-background/50">
        <p>&copy; {new Date().getFullYear()} WebVault. All rights reserved.</p>
      </footer>
    </div>
  );
}
