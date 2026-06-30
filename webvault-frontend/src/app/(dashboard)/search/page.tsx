"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { GlassCard } from "@/components/ui/GlassCard";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/Spinner";
import { Search, Compass, AlertCircle, FileText, ChevronRight, Clock, Trash } from "lucide-react";
import toast from "react-hot-toast";

export default function SearchPage() {
  const [crawls, setCrawls] = useState<any[]>([]);
  const [selectedCrawl, setSelectedCrawl] = useState("");
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<any[]>([]);
  const [history, setHistory] = useState<any[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [selectedCats, setSelectedCats] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  async function fetchInitData() {
    try {
      const [crawlsRes, historyRes] = await Promise.all([
        api.get("/crawl?page=1&page_size=50"),
        api.get("/search/history")
      ]);
      setCrawls(crawlsRes.data.crawls || []);
      setHistory(historyRes.data || []);

      if (crawlsRes.data.crawls?.length > 0) {
        setSelectedCrawl(crawlsRes.data.crawls[0].id);
      }
    } catch (err) {
      toast.error("Failed to load initial search configurations");
    }
  }

  useEffect(() => {
    fetchInitData();
  }, []);

  const handleSearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!query) {
      toast.error("Please enter a search query");
      return;
    }
    setIsLoading(true);
    try {
      const payload: any = {
        query,
        page_number: 1,
        page_size: 20
      };
      if (selectedCrawl) {
        payload.crawl_id = selectedCrawl;
      }
      if (selectedCats.length > 0) {
        payload.filters = { ai_category: selectedCats };
      }

      const res = await api.post("/search", payload);
      setResults(res.data.results || []);

      // Reload search history
      const histRes = await api.get("/search/history");
      setHistory(histRes.data || []);
    } catch (err) {
      toast.error("Search failed");
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearHistory = async () => {
    try {
      await api.delete("/search/history");
      setHistory([]);
      toast.success("Search history cleared");
    } catch (err) {
      toast.error("Failed to clear history");
    }
  };

  const toggleCategory = (cat: string) => {
    setSelectedCats((prev) =>
      prev.includes(cat) ? prev.filter((c) => c !== cat) : [...prev, cat]
    );
  };

  const allCategories = [
    "blog", "product", "documentation", "contact", "about",
    "news", "portfolio", "services", "pricing", "legal", "other"
  ];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight">Full-Text Search Engine</h1>
        <p className="text-muted mt-1">Query across your crawl datastores in real time.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        {/* Filter / History side panel */}
        <div className="lg:col-span-1 space-y-6">
          <GlassCard className="p-5 space-y-5">
            <h3 className="text-sm font-bold uppercase tracking-wider text-muted">Scope & Filters</h3>

            <div className="space-y-2">
              <label className="text-xs font-semibold text-muted">Select Crawl Dataset</label>
              <select
                className="w-full h-10 px-3 border border-border bg-background rounded-lg text-sm"
                value={selectedCrawl}
                onChange={(e) => setSelectedCrawl(e.target.value)}
              >
                <option value="">Search all crawls</option>
                {crawls.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.url.split("//")[-1] || c.url}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-semibold text-muted">Categories</label>
              <div className="flex flex-wrap gap-1.5">
                {allCategories.map((cat) => {
                  const active = selectedCats.includes(cat);
                  return (
                    <button
                      key={cat}
                      onClick={() => toggleCategory(cat)}
                      className={`text-xs px-2.5 py-1 rounded-full border transition-all duration-200 ${
                        active
                          ? "bg-primary border-primary text-white"
                          : "border-border text-muted hover:border-foreground/25"
                      }`}
                    >
                      {cat}
                    </button>
                  );
                })}
              </div>
            </div>
          </GlassCard>

          {/* History */}
          <GlassCard className="p-5 space-y-4">
            <div className="flex justify-between items-center">
              <h3 className="text-sm font-bold uppercase tracking-wider text-muted">Search History</h3>
              {history.length > 0 && (
                <button onClick={handleClearHistory} className="text-muted hover:text-rose-500">
                  <Trash className="h-4 w-4" />
                </button>
              )}
            </div>

            {history.length === 0 ? (
              <p className="text-xs text-muted italic">No search history recorded</p>
            ) : (
              <div className="space-y-2">
                {history.slice(0, 5).map((h) => (
                  <button
                    key={h.id}
                    onClick={() => {
                      setQuery(h.query);
                      // Trigger search immediately
                    }}
                    className="flex items-center space-x-2 text-xs hover:text-primary transition-colors text-left"
                  >
                    <Clock className="h-3, w-3 text-muted shrink-0" />
                    <span className="truncate max-w-[150px]">{h.query}</span>
                  </button>
                ))}
              </div>
            )}
          </GlassCard>
        </div>

        {/* Results Main Console */}
        <div className="lg:col-span-3 space-y-6">
          <form onSubmit={handleSearch} className="flex gap-3">
            <div className="relative flex-1">
              <Input
                placeholder="Search keywords, phrases, documents..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                className="pl-10 h-12 text-base"
              />
              <Search className="absolute left-3 top-3.5 h-5 w-5 text-muted pointer-events-none" />
            </div>
            <Button type="submit" variant="primary" className="h-12 px-6">
              Search
            </Button>
          </form>

          {/* Results list */}
          <Card className="p-6 min-h-[400px]">
            {isLoading ? (
              <div className="flex h-64 items-center justify-center">
                <Spinner size="lg" />
              </div>
            ) : results.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-64 text-center space-y-2 text-muted">
                <AlertCircle className="h-10 w-10 text-muted" />
                <h4 className="font-bold">No results found</h4>
                <p className="text-sm max-w-md">Submit a query or select filters on the side panel to find records.</p>
              </div>
            ) : (
              <div className="space-y-6">
                <p className="text-xs text-muted">Found {results.length} matched records</p>
                
                <div className="divide-y divide-border/20">
                  {results.map((res) => (
                    <div key={res.id} className="py-5 first:pt-0 last:pb-0 space-y-2">
                      <div className="flex items-start justify-between">
                        <div>
                          <a
                            href={res.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-base font-bold text-primary hover:underline hover:text-primary-hover flex items-center space-x-1"
                          >
                            <span>{res.title || res.url}</span>
                            <ChevronRight className="h-4 w-4 text-muted shrink-0" />
                          </a>
                          <span className="text-xs text-muted block truncate max-w-lg mt-0.5">{res.url}</span>
                        </div>
                        {res.ai_category && (
                          <Badge variant="primary" className="capitalize">
                            {res.ai_category}
                          </Badge>
                        )}
                      </div>

                      {/* Snippet with highlight support */}
                      {res.highlights?.full_text?.[0] ? (
                        <p
                          className="text-sm text-foreground/80 leading-relaxed"
                          dangerouslySetInnerHTML={{ __html: res.highlights.full_text[0] }}
                        />
                      ) : (
                        <p className="text-sm text-foreground/80 leading-relaxed">{res.snippet}</p>
                      )}

                      {res.ai_tags?.length > 0 && (
                        <div className="flex flex-wrap gap-1 pt-1.5">
                          {res.ai_tags.slice(0, 5).map((t: string, i: number) => (
                            <span key={i} className="text-[10px] bg-foreground/5 px-2 py-0.5 rounded text-muted">
                              #{t}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </Card>
        </div>
      </div>
    </div>
  );
}
