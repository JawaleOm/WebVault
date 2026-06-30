"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { GlassCard } from "@/components/ui/GlassCard";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/Spinner";
import { 
  Globe, Compass, Image as ImageIcon, FileText, Phone, Database, Play, Square, ArrowRight, Activity, Terminal
} from "lucide-react";
import toast from "react-hot-toast";

export default function CrawlDetailPage() {
  const router = useRouter();
  const { crawlId } = useParams();
  const [crawl, setCrawl] = useState<any>(null);
  const [liveLog, setLiveLog] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  // Poll for crawl status updates
  useEffect(() => {
    let intervalId: any;

    async function checkStatus() {
      try {
        const res = await api.get(`/crawl/${crawlId}`);
        setCrawl(res.data);
        
        // Populate a simple mock log of crawled pages
        if (res.data.status === "running") {
          setLiveLog(prev => {
            const pages = `Fetched ${res.data.pages_crawled} pages... Current URL: ${res.data.url}`;
            return prev.includes(pages) ? prev : [...prev.slice(-15), pages];
          });
        }

        if (["completed", "failed", "cancelled"].includes(res.data.status)) {
          clearInterval(intervalId);
        }
      } catch (err) {
        toast.error("Failed to fetch crawl details");
        clearInterval(intervalId);
      } finally {
        setIsLoading(false);
      }
    }

    checkStatus();
    intervalId = setInterval(checkStatus, 3000);

    return () => clearInterval(intervalId);
  }, [crawlId]);

  // Establish WebSocket connection for real-time progress updates
  useEffect(() => {
    const wsUrl = `${process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/api/v1/ws"}/${crawlId}`;
    const ws = new WebSocket(wsUrl);

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.status) {
          setCrawl((prev: any) => ({ ...prev, ...data }));
          if (data.current_url) {
            setLiveLog((prev) => [...prev.slice(-15), `SUCCESS: ${data.current_url}`]);
          }
        }
      } catch (err) {
        // Silently skip JSON errors
      }
    };

    ws.onerror = () => {
      console.warn("WebSocket error, falling back to HTTP polling");
    };

    return () => ws.close();
  }, [crawlId]);

  const handleCancel = async () => {
    if (!confirm("Are you sure you want to cancel the running crawl?")) return;
    try {
      await api.post(`/crawl/${crawlId}/cancel`);
      toast.success("Crawl cancellation signal sent");
      setCrawl((prev: any) => ({ ...prev, status: "cancelled" }));
    } catch (err) {
      toast.error("Failed to cancel crawl");
    }
  };

  if (isLoading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!crawl) {
    return (
      <Card className="p-8 text-center text-muted">
        Crawl run not found.
      </Card>
    );
  }

  const statBoxes = [
    { label: "Discovered URL Nodes", value: crawl.pages_discovered || 0, icon: Compass },
    { label: "Pages Crawled", value: crawl.pages_crawled || 0, icon: Globe },
    { label: "Images Scraped", value: crawl.images_extracted || 0, icon: ImageIcon },
    { label: "PDF Documents", value: crawl.pdfs_extracted || 0, icon: FileText },
  ];

  return (
    <div className="space-y-8">
      {/* Header Title */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center space-y-4 md:space-y-0 border-b border-border/40 pb-6">
        <div>
          <div className="flex items-center space-x-3">
            <h1 className="text-3xl font-extrabold tracking-tight">Scrape Tracker</h1>
            <Badge variant={crawl.status === "completed" ? "success" : crawl.status === "running" ? "primary" : "warning"}>
              {crawl.status}
            </Badge>
          </div>
          <p className="text-muted mt-1 truncate max-w-xl">{crawl.url}</p>
        </div>

        <div className="flex space-x-3">
          {crawl.status === "running" && (
            <Button variant="danger" onClick={handleCancel}>
              <Square className="h-4 w-4 mr-2" /> Stop Scraper
            </Button>
          )}
          {crawl.status === "completed" && (
            <>
              <Button asChild variant="secondary">
                <Link href="/search">
                  Search Index <ArrowRight className="ml-2 h-4 w-4" />
                </Link>
              </Button>
              <Button asChild variant="primary">
                <Link href="/analytics">
                  View Analytics <Activity className="ml-2 h-4 w-4" />
                </Link>
              </Button>
            </>
          )}
        </div>
      </div>

      {/* Grid status */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
        {statBoxes.map((box, i) => (
          <GlassCard key={i} className="p-5 flex flex-col justify-between hover:shadow-md transition-shadow">
            <div className="flex justify-between items-center text-xs font-semibold text-muted tracking-wider uppercase">
              <span>{box.label}</span>
              <box.icon className="h-4 w-4 text-primary" />
            </div>
            <div className="text-3xl font-bold mt-4">{box.value}</div>
          </GlassCard>
        ))}
      </div>

      {/* Progress Section */}
      {crawl.status === "running" && (
        <Card className="p-6 space-y-4">
          <div className="flex justify-between text-sm font-semibold">
            <span>Overall progress ({crawl.pages_crawled} / {crawl.max_pages} pages)</span>
            <span>Speed: {crawl.crawl_speed_pages_per_min || 0} pages/min</span>
          </div>
          <div className="h-3 bg-border/60 rounded-full overflow-hidden">
            <div 
              className="bg-primary h-full rounded-full transition-all duration-350"
              style={{ width: `${Math.min(100, (crawl.pages_crawled / crawl.max_pages) * 100)}%` }}
            />
          </div>
        </Card>
      )}

      {/* Terminal Crawl log */}
      <Card className="p-6 space-y-4">
        <h3 className="text-lg font-bold flex items-center space-x-2">
          <Terminal className="h-5 w-5 text-primary" />
          <span>Real-Time Scraper Logs</span>
        </h3>
        <div className="bg-slate-950 p-4 rounded-xl font-mono text-xs text-emerald-400 min-h-48 max-h-96 overflow-y-auto space-y-1.5">
          {liveLog.length === 0 ? (
            <div className="text-muted-foreground italic">Waiting for scraper activity logs...</div>
          ) : (
            liveLog.map((log, i) => <div key={i} className="truncate">{log}</div>)
          )}
        </div>
      </Card>
    </div>
  );
}
