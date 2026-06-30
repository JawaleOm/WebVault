"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { api } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Card } from "@/components/ui/Card";
import { GlassCard } from "@/components/ui/GlassCard";
import { Badge } from "@/components/ui/Badge";
import { Compass, RefreshCw, AlertTriangle, Info, Play, Trash2, Eye } from "lucide-react";
import { formatDate } from "@/lib/utils";
import toast from "react-hot-toast";

export default function CrawlerPage() {
  const router = useRouter();
  const [url, setUrl] = useState("");
  const [depth, setDepth] = useState(3);
  const [maxPages, setMaxPages] = useState(100);
  const [respectRobots, setRespectRobots] = useState(true);
  const [followExternal, setFollowExternal] = useState(false);
  const [includeImages, setIncludeImages] = useState(true);
  const [includePdfs, setIncludePdfs] = useState(true);
  
  const [crawls, setCrawls] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function fetchCrawls() {
    try {
      const res = await api.get("/crawl?page=1&page_size=20");
      setCrawls(res.data.crawls || []);
    } catch (err) {
      toast.error("Failed to load crawls");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    fetchCrawls();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url) {
      toast.error("Please enter a target URL");
      return;
    }
    setIsSubmitting(true);
    try {
      const res = await api.post("/crawl", {
        url,
        crawl_depth: depth,
        max_pages: maxPages,
        respect_robots: respectRobots,
        follow_external_links: followExternal,
        include_pdfs: includePdfs,
        include_images: includeImages
      });
      toast.success("Crawl job initiated!");
      router.push(`/crawler/${res.data.crawl_id}`);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || "Failed to start crawl");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this crawl run and all its data?")) return;
    try {
      await api.delete(`/crawl/${id}`);
      toast.success("Crawl deleted successfully");
      fetchCrawls();
    } catch (err) {
      toast.error("Failed to delete crawl");
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight">Crawler Engine</h1>
        <p className="text-muted mt-1">Submit URLs to configure scraper options and run crawls.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Form Panel */}
        <div className="lg:col-span-1">
          <GlassCard className="p-6 space-y-6">
            <h3 className="text-lg font-bold">New Scraper Run</h3>
            
            <form onSubmit={handleSubmit} className="space-y-4">
              <Input
                label="Target URL *"
                placeholder="https://example.com"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                required
              />

              <div className="grid grid-cols-2 gap-4">
                <Input
                  type="number"
                  label="Depth"
                  min="1"
                  max="10"
                  value={depth}
                  onChange={(e) => setDepth(parseInt(e.target.value))}
                />
                <Input
                  type="number"
                  label="Max Pages"
                  min="1"
                  max="5000"
                  value={maxPages}
                  onChange={(e) => setMaxPages(parseInt(e.target.value))}
                />
              </div>

              <div className="space-y-3 pt-2">
                <label className="flex items-center space-x-3 text-sm">
                  <input
                    type="checkbox"
                    checked={respectRobots}
                    onChange={(e) => setRespectRobots(e.target.checked)}
                    className="rounded border-border text-primary focus:ring-primary h-4 w-4"
                  />
                  <span>Respect robots.txt</span>
                </label>

                <label className="flex items-center space-x-3 text-sm">
                  <input
                    type="checkbox"
                    checked={followExternal}
                    onChange={(e) => setFollowExternal(e.target.checked)}
                    className="rounded border-border text-primary focus:ring-primary h-4 w-4"
                  />
                  <span>Follow external links</span>
                </label>

                <label className="flex items-center space-x-3 text-sm">
                  <input
                    type="checkbox"
                    checked={includeImages}
                    onChange={(e) => setIncludeImages(e.target.checked)}
                    className="rounded border-border text-primary focus:ring-primary h-4 w-4"
                  />
                  <span>Extract images</span>
                </label>

                <label className="flex items-center space-x-3 text-sm">
                  <input
                    type="checkbox"
                    checked={includePdfs}
                    onChange={(e) => setIncludePdfs(e.target.checked)}
                    className="rounded border-border text-primary focus:ring-primary h-4 w-4"
                  />
                  <span>Download PDFs</span>
                </label>
              </div>

              <Button type="submit" variant="primary" className="w-full" disabled={isSubmitting}>
                {isSubmitting ? <RefreshCw className="animate-spin h-5 w-5 mr-2" /> : <Play className="h-4 w-4 mr-2" />}
                {isSubmitting ? "Starting Scrape..." : "Launch Scraper"}
              </Button>
            </form>
          </GlassCard>
        </div>

        {/* List of Runs */}
        <div className="lg:col-span-2">
          <Card className="p-6 space-y-4">
            <h3 className="text-lg font-bold">Crawl Reports & Jobs</h3>

            {isLoading ? (
              <div className="flex h-32 items-center justify-center">
                <RefreshCw className="h-8 w-8 text-primary animate-spin" />
              </div>
            ) : crawls.length === 0 ? (
              <div className="text-center py-12 text-muted text-sm border border-dashed border-border rounded-xl">
                No crawls registered yet. Submit your first scrape job.
              </div>
            ) : (
              <div className="overflow-x-auto border border-border/40 rounded-xl">
                <table className="w-full text-sm text-left">
                  <thead className="bg-foreground/5 border-b border-border/40 text-xs text-muted uppercase">
                    <tr>
                      <th className="px-6 py-4">URL</th>
                      <th className="px-6 py-4">Status</th>
                      <th className="px-6 py-4">Pages</th>
                      <th className="px-6 py-4">Started</th>
                      <th className="px-6 py-4 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border/20">
                    {crawls.map((c) => (
                      <tr key={c.id} className="hover:bg-foreground/5 transition-colors">
                        <td className="px-6 py-4 truncate max-w-[200px] font-semibold">{c.url}</td>
                        <td className="px-6 py-4">
                          <Badge
                            variant={
                              c.status === "completed" ? "success" :
                              c.status === "running" ? "primary" :
                              c.status === "failed" ? "danger" : "warning"
                            }
                          >
                            {c.status}
                          </Badge>
                        </td>
                        <td className="px-6 py-4 font-semibold">{c.pages_crawled}</td>
                        <td className="px-6 py-4 text-xs text-muted">{formatDate(c.created_at)}</td>
                        <td className="px-6 py-4 text-right space-x-1.5 flex justify-end">
                          <Button asChild variant="outline" size="sm">
                            <Link href={`/crawler/${c.id}`}><Eye className="h-4 w-4" /></Link>
                          </Button>
                          <Button variant="danger" size="sm" onClick={() => handleDelete(c.id)}>
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        </div>
      </div>
    </div>
  );
}
