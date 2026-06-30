"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { Card } from "@/components/ui/Card";
import { GlassCard } from "@/components/ui/GlassCard";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { 
  Globe, Compass, FileText, Image as ImageIcon, Phone, Database, ArrowRight, Zap, RefreshCw, BarChart2
} from "lucide-react";
import { formatBytes, formatDate } from "@/lib/utils";
import toast from "react-hot-toast";

export default function DashboardPage() {
  const { user } = useAuthStore();
  const [stats, setStats] = useState<any>(null);
  const [recentCrawls, setRecentCrawls] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const [statsRes, crawlsRes] = await Promise.all([
          api.get("/users/stats"),
          api.get("/crawl?page=1&page_size=5")
        ]);
        setStats(statsRes.data);
        setRecentCrawls(crawlsRes.data.crawls || []);
      } catch (err) {
        toast.error("Failed to load dashboard data");
      } finally {
        setIsLoading(false);
      }
    }
    fetchData();
  }, []);

  if (isLoading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <RefreshCw className="h-8 w-8 text-primary animate-spin" />
      </div>
    );
  }

  const statCards = [
    { label: "Crawl Runs", value: stats?.total_crawls || 0, icon: Compass, color: "text-primary bg-primary/10" },
    { label: "Pages Crawled", value: stats?.total_pages || 0, icon: Globe, color: "text-secondary bg-secondary/10" },
    { label: "Images Harvested", value: stats?.total_images || 0, icon: ImageIcon, color: "text-emerald-500 bg-emerald-500/10" },
    { label: "PDF Documents", value: stats?.total_pdfs || 0, icon: FileText, color: "text-amber-500 bg-amber-500/10" },
    { label: "Contacts Extracted", value: stats?.total_contacts || 0, icon: Phone, color: "text-indigo-500 bg-indigo-500/10" },
    { label: "Keywords Discovered", value: stats?.total_keywords || 0, icon: Database, color: "text-purple-500 bg-purple-500/10" },
  ];

  return (
    <div className="space-y-8">
      {/* Welcome Banner */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center space-y-4 md:space-y-0">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">
            Hello, {user?.full_name || user?.username}
          </h1>
          <p className="text-muted mt-1">Here is a quick summary of your WebVault activity.</p>
        </div>
        <Button asChild variant="primary">
          <Link href="/crawler">
            New Crawl Job <Zap className="ml-2 h-4 w-4" />
          </Link>
        </Button>
      </div>

      {/* Quota Indicator */}
      <GlassCard className="flex flex-col md:flex-row items-start md:items-center justify-between p-6 relative overflow-hidden border-primary/20">
        <div className="space-y-2 z-10">
          <h3 className="font-bold text-lg flex items-center space-x-2">
            <Zap className="h-5 w-5 text-primary fill-primary/20" />
            <span>Monthly Crawl Quota</span>
          </h3>
          <p className="text-sm text-muted">
            You have used <span className="font-bold text-foreground">{stats?.crawls_this_month}</span> out of{" "}
            <span className="font-bold text-foreground">{user?.crawl_quota}</span> crawls this month.
          </p>
        </div>
        <div className="w-full md:w-64 mt-4 md:mt-0 space-y-2 z-10">
          <div className="flex justify-between text-xs font-semibold">
            <span>Progress</span>
            <span>{Math.round((stats?.crawls_this_month / (user?.crawl_quota || 1)) * 100)}%</span>
          </div>
          <div className="h-2.5 bg-border/60 rounded-full overflow-hidden">
            <div 
              className="bg-primary h-full rounded-full transition-all duration-500" 
              style={{ width: `${Math.min(100, (stats?.crawls_this_month / (user?.crawl_quota || 1)) * 100)}%` }}
            />
          </div>
        </div>
      </GlassCard>

      {/* Grid Stats */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-6">
        {statCards.map((card, i) => (
          <Card key={i} className="flex flex-col justify-between p-5 space-y-4 hover:shadow-md transition-shadow duration-200">
            <div className="flex justify-between items-center">
              <span className="text-xs font-semibold text-muted tracking-wider uppercase">{card.label}</span>
              <div className={`p-2 rounded-lg ${card.color}`}>
                <card.icon className="h-4 w-4" />
              </div>
            </div>
            <div className="text-2xl font-bold">{card.value}</div>
          </Card>
        ))}
      </div>

      {/* Recent Crawls */}
      <div className="space-y-4">
        <div className="flex justify-between items-center">
          <h3 className="text-xl font-bold tracking-tight">Recent Crawl Jobs</h3>
          <Button asChild variant="ghost" size="sm">
            <Link href="/crawler">
              View All <ArrowRight className="ml-1 h-4 w-4" />
            </Link>
          </Button>
        </div>

        <div className="border border-border/40 rounded-xl overflow-hidden bg-card/10 backdrop-blur-md">
          {recentCrawls.length === 0 ? (
            <div className="p-8 text-center text-muted text-sm">
              No crawl jobs submitted yet. Get started by crawling your first URL!
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-xs text-muted uppercase bg-foreground/5 border-b border-border/40">
                  <tr>
                    <th className="px-6 py-4">Target URL</th>
                    <th className="px-6 py-4">Status</th>
                    <th className="px-6 py-4">Pages Crawled</th>
                    <th className="px-6 py-4">Date Submited</th>
                    <th className="px-6 py-4 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/20">
                  {recentCrawls.map((c) => (
                    <tr key={c.id} className="hover:bg-foreground/5 transition-colors">
                      <td className="px-6 py-4 font-medium truncate max-w-[280px]">{c.url}</td>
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
                      <td className="px-6 py-4 font-semibold">{c.pages_crawled} / {c.max_pages}</td>
                      <td className="px-6 py-4 text-muted">{formatDate(c.created_at)}</td>
                      <td className="px-6 py-4 text-right">
                        <Button asChild variant="outline" size="sm">
                          <Link href={`/crawler/${c.id}`}>View details</Link>
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
