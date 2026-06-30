"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { GlassCard } from "@/components/ui/GlassCard";
import { Spinner } from "@/components/ui/Spinner";
import { 
  BarChart, Bar, XAxis, YAxis, Tooltip as RechartsTooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line
} from "recharts";
import { 
  Globe, BarChart3, Database, Phone, CheckCircle, RefreshCw, Layers, ShieldAlert, Award
} from "lucide-react";
import toast from "react-hot-toast";

export default function AnalyticsPage() {
  const [crawls, setCrawls] = useState<any[]>([]);
  const [selectedCrawl, setSelectedCrawl] = useState("");
  const [analytics, setAnalytics] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingInit, setIsLoadingInit] = useState(true);

  async function fetchInitData() {
    try {
      const res = await api.get("/crawl?page=1&page_size=50");
      const list = res.data.crawls || [];
      const completed = list.filter((c: any) => c.status === "completed");
      setCrawls(completed);

      if (completed.length > 0) {
        setSelectedCrawl(completed[0].id);
      }
    } catch (err) {
      toast.error("Failed to load crawl options");
    } finally {
      setIsLoadingInit(false);
    }
  }

  async function fetchAnalytics(crawlId: string) {
    setIsLoading(true);
    try {
      const res = await api.get(`/analytics/${crawlId}`);
      setAnalytics(res.data);
    } catch (err) {
      toast.error("Failed to fetch analytics");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    fetchInitData();
  }, []);

  useEffect(() => {
    if (selectedCrawl) {
      fetchAnalytics(selectedCrawl);
    }
  }, [selectedCrawl]);

  if (isLoadingInit) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Spinner size="lg" />
      </div>
    );
  }

  const COLORS = ["#4f46e5", "#0ea5e9", "#10b981", "#f59e0b", "#6366f1", "#ec4899", "#8b5cf6"];

  return (
    <div className="space-y-8">
      {/* Header with scope selector */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center space-y-4 md:space-y-0 border-b border-border/40 pb-6">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">Analytics Dashboard</h1>
          <p className="text-muted mt-1">Deep-dive metrics and content distributions.</p>
        </div>

        <div className="flex items-center space-x-2">
          <label className="text-xs font-semibold text-muted tracking-wider uppercase shrink-0">Dataset</label>
          <select
            className="h-10 px-3 border border-border bg-background rounded-lg text-sm max-w-xs"
            value={selectedCrawl}
            onChange={(e) => setSelectedCrawl(e.target.value)}
          >
            {crawls.length === 0 ? (
              <option value="">No completed crawls</option>
            ) : (
              crawls.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.url}
                </option>
              ))
            )}
          </select>
        </div>
      </div>

      {isLoading ? (
        <div className="flex h-96 items-center justify-center">
          <RefreshCw className="h-8 w-8 text-primary animate-spin" />
        </div>
      ) : !analytics ? (
        <Card className="p-8 text-center text-muted">
          Please select a completed crawl job to view analytics.
        </Card>
      ) : (
        <div className="space-y-8">
          {/* Summary metrics row */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
            <GlassCard className="p-5 flex flex-col justify-between hover:shadow-md transition-shadow">
              <div className="text-xs font-semibold text-muted uppercase">Avg Page Load</div>
              <div className="text-3xl font-bold mt-4">{analytics.summary?.avg_page_load_ms || 0} ms</div>
            </GlassCard>

            <GlassCard className="p-5 flex flex-col justify-between hover:shadow-md transition-shadow">
              <div className="text-xs font-semibold text-muted uppercase">Duplicate Pages</div>
              <div className="text-3xl font-bold mt-4">{analytics.summary?.duplicate_pages || 0}</div>
            </GlassCard>

            <GlassCard className="p-5 flex flex-col justify-between hover:shadow-md transition-shadow">
              <div className="text-xs font-semibold text-muted uppercase">Internal Links</div>
              <div className="text-3xl font-bold mt-4">{analytics.summary?.internal_links || 0}</div>
            </GlassCard>

            <GlassCard className="p-5 flex flex-col justify-between hover:shadow-md transition-shadow">
              <div className="text-xs font-semibold text-muted uppercase">External Links</div>
              <div className="text-3xl font-bold mt-4">{analytics.summary?.external_links || 0}</div>
            </GlassCard>
          </div>

          {/* Charts Row 1: Content Type and Category Pie */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <Card className="p-6 space-y-4">
              <h3 className="text-lg font-bold">Content Distribution</h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.content_distribution}>
                    <XAxis dataKey="type" stroke="var(--muted)" />
                    <YAxis stroke="var(--muted)" />
                    <RechartsTooltip />
                    <Bar dataKey="count" fill="var(--primary)" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="p-6 space-y-4">
              <h3 className="text-lg font-bold">Category Distribution</h3>
              <div className="h-64 flex justify-center">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={analytics.category_distribution}
                      dataKey="count"
                      nameKey="category"
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      fill="#8884d8"
                      label
                    >
                      {analytics.category_distribution?.map((entry: any, index: number) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <RechartsTooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </Card>
          </div>

          {/* Charts Row 2: Timeline & Top Keywords */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Timeline */}
            <Card className="p-6 space-y-4 lg:col-span-2">
              <h3 className="text-lg font-bold">Crawl Activity Timeline</h3>
              <div className="h-64">
                {analytics.crawl_timeline?.length === 0 ? (
                  <div className="flex h-full items-center justify-center text-sm text-muted">
                    No timeline points recorded
                  </div>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={analytics.crawl_timeline}>
                      <XAxis dataKey="timestamp" stroke="var(--muted)" tick={false} />
                      <YAxis stroke="var(--muted)" />
                      <RechartsTooltip />
                      <Line type="monotone" dataKey="pages_crawled" stroke="var(--secondary)" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                )}
              </div>
            </Card>

            {/* Keyword badges cloud */}
            <Card className="p-6 space-y-4 lg:col-span-1">
              <h3 className="text-lg font-bold">Top Extracted Keywords</h3>
              <div className="flex flex-wrap gap-2 pt-2">
                {analytics.top_keywords?.length === 0 ? (
                  <p className="text-sm text-muted italic">No keywords extracted</p>
                ) : (
                  analytics.top_keywords.map((kw: any, i: number) => (
                    <div 
                      key={i} 
                      className="flex items-center space-x-1.5 px-3 py-1.5 border border-border bg-foreground/5 rounded-lg text-sm"
                    >
                      <span className="font-semibold text-foreground">{kw.keyword}</span>
                      <span className="text-[10px] text-muted font-mono bg-border px-1.5 py-0.5 rounded">{kw.frequency}</span>
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
