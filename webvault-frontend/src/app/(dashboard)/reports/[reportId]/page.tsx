"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { GlassCard } from "@/components/ui/GlassCard";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/Spinner";
import { 
  FileText, Calendar, Download, Share2, ArrowLeft, Mail, Phone, Users, ShieldAlert, Cpu
} from "lucide-react";
import { formatDate } from "@/lib/utils";
import toast from "react-hot-toast";

export default function ReportDetailPage() {
  const router = useRouter();
  const { reportId } = useParams();
  const [report, setReport] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isExporting, setIsExporting] = useState(false);

  useEffect(() => {
    async function fetchReport() {
      try {
        const res = await api.get(`/reports/${reportId}`);
        setReport(res.data);
      } catch (err) {
        toast.error("Failed to load report details");
        router.push("/reports");
      } finally {
        setIsLoading(false);
      }
    }
    fetchReport();
  }, [reportId, router]);

  const handleExport = async (format: "csv" | "excel" | "pdf") => {
    setIsExporting(true);
    toast.loading(`Generating ${format.toUpperCase()} export...`, { id: "export" });
    try {
      const endpoint = `/export/${report.crawl_id}/${format}`;
      const res = await api.post(endpoint);
      const { download_url } = res.data;
      
      // Trigger download
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
      const token = localStorage.getItem("webvault_token");
      
      // Request download via window.open attaching token if needed or simple redirect
      window.open(`${API_URL}/export/download/${res.data.filename}?token=${token}`, "_blank");
      toast.success("Export generated successfully!", { id: "export" });
    } catch (err) {
      toast.error("Failed to export data", { id: "export" });
    } finally {
      setIsExporting(false);
    }
  };

  const handleShare = async () => {
    try {
      const res = await api.post(`/reports/${reportId}/share`);
      const url = `${window.location.origin}${res.data.url}`;
      navigator.clipboard.writeText(url);
      toast.success("Public share link copied!");
      setReport((prev: any) => ({ ...prev, is_public: true, share_token: res.data.share_token }));
    } catch (err) {
      toast.error("Failed to generate share link");
    }
  };

  if (isLoading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!report) return null;

  const stats = report.stats || {};
  const contacts = report.contact_summary || {};
  const categories = report.categories || {};

  return (
    <div className="space-y-8">
      {/* Navigation */}
      <button onClick={() => router.push("/reports")} className="flex items-center space-x-2 text-sm text-muted hover:text-foreground">
        <ArrowLeft className="h-4 w-4" />
        <span>Back to reports</span>
      </button>

      {/* Title block */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center space-y-4 md:space-y-0 border-b border-border/40 pb-6">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">{report.title}</h1>
          <p className="text-sm text-muted mt-1 flex items-center">
            <Calendar className="h-4 w-4 mr-1.5" />
            Report generated on {formatDate(report.created_at)}
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Button variant="ghost" onClick={handleShare}>
            <Share2 className="h-4 w-4 mr-2" /> Share Report
          </Button>
          <Button variant="outline" onClick={() => handleExport("csv")} disabled={isExporting}>
            CSV
          </Button>
          <Button variant="outline" onClick={() => handleExport("excel")} disabled={isExporting}>
            Excel
          </Button>
          <Button variant="primary" onClick={() => handleExport("pdf")} disabled={isExporting}>
            <Download className="h-4 w-4 mr-2" /> PDF Report
          </Button>
        </div>
      </div>

      {/* Main Analysis Sections */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left main reports details */}
        <div className="lg:col-span-2 space-y-8">
          {/* Summary / AI Insights */}
          <Card className="p-6 space-y-4">
            <h3 className="text-lg font-bold flex items-center space-x-2">
              <Cpu className="h-5 w-5 text-primary" />
              <span>AI Executive Summary & Insights</span>
            </h3>
            <p className="text-sm leading-relaxed text-foreground/80 whitespace-pre-line">
              {report.ai_insights || "No AI insights generated for this run."}
            </p>
          </Card>

          {/* Stats details */}
          <Card className="p-6 space-y-4">
            <h3 className="text-lg font-bold">Crawl Performance Metrics</h3>
            <div className="overflow-x-auto border border-border/40 rounded-xl">
              <table className="w-full text-sm text-left">
                <thead className="bg-foreground/5 border-b border-border/40 text-xs text-muted uppercase">
                  <tr>
                    <th className="px-6 py-4">Metric</th>
                    <th className="px-6 py-4">Value</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/20">
                  <tr>
                    <td className="px-6 py-4 font-medium">Pages Mapped</td>
                    <td className="px-6 py-4 font-semibold">{stats.total_pages || 0}</td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 font-medium">Successfully Crawled</td>
                    <td className="px-6 py-4 font-semibold">{stats.crawled_pages || 0}</td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 font-medium">Crawling Errors</td>
                    <td className="px-6 py-4 font-semibold text-rose-500">{stats.failed_pages || 0}</td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 font-medium">Images Harvested</td>
                    <td className="px-6 py-4 font-semibold">{stats.images_extracted || 0}</td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 font-medium">PDF Files Downloaded</td>
                    <td className="px-6 py-4 font-semibold">{stats.pdfs_extracted || 0}</td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 font-medium">Crawl Duration</td>
                    <td className="px-6 py-4 font-semibold">{stats.duration_seconds || 0} seconds</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </Card>
        </div>

        {/* Right side details (Contacts, Categories) */}
        <div className="lg:col-span-1 space-y-8">
          {/* Categories distribution panel */}
          <GlassCard className="p-5 space-y-4">
            <h3 className="text-sm font-bold uppercase tracking-wider text-muted">Category Breakdown</h3>
            {Object.keys(categories).length === 0 ? (
              <p className="text-xs text-muted italic">No categories mapped</p>
            ) : (
              <div className="space-y-3">
                {Object.entries(categories).map(([cat, count]: any, i) => (
                  <div key={i} className="space-y-1">
                    <div className="flex justify-between text-xs font-semibold">
                      <span className="capitalize">{cat}</span>
                      <span>{count} pages</span>
                    </div>
                    <div className="h-1.5 bg-border/60 rounded-full overflow-hidden">
                      <div 
                        className="bg-primary h-full rounded-full" 
                        style={{ width: `${Math.min(100, (count / (stats.total_pages || 1)) * 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </GlassCard>

          {/* Extracted Contacts summary */}
          <GlassCard className="p-5 space-y-5">
            <h3 className="text-sm font-bold uppercase tracking-wider text-muted">Extracted Contacts</h3>

            <div className="space-y-3">
              <div className="flex items-center space-x-2 text-sm font-semibold">
                <Mail className="h-4 w-4 text-primary shrink-0" />
                <span>Email Addresses ({contacts.total_emails || 0})</span>
              </div>
              {contacts.emails?.length > 0 ? (
                <div className="space-y-1.5 pl-6 max-h-36 overflow-y-auto">
                  {contacts.emails.map((email: string, i: number) => (
                    <div key={i} className="text-xs font-mono break-all text-foreground/80">{email}</div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-muted italic pl-6">No emails extracted</p>
              )}
            </div>

            <div className="space-y-3 border-t border-border/40 pt-4">
              <div className="flex items-center space-x-2 text-sm font-semibold">
                <Phone className="h-4 w-4 text-secondary shrink-0" />
                <span>Phone Numbers ({contacts.total_phones || 0})</span>
              </div>
              {contacts.phones?.length > 0 ? (
                <div className="space-y-1.5 pl-6 max-h-36 overflow-y-auto">
                  {contacts.phones.map((phone: string, i: number) => (
                    <div key={i} className="text-xs font-mono break-all text-foreground/80">{phone}</div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-muted italic pl-6">No phone numbers extracted</p>
              )}
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
}
