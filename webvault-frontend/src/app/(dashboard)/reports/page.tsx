"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/Spinner";
import { FileText, Calendar, Download, Share2, Eye, Trash2 } from "lucide-react";
import { formatDate } from "@/lib/utils";
import toast from "react-hot-toast";

export default function ReportsPage() {
  const [reports, setReports] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  async function fetchReports() {
    try {
      const res = await api.get("/reports?page=1&page_size=20");
      setReports(res.data.reports || []);
    } catch (err) {
      toast.error("Failed to load reports");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    fetchReports();
  }, []);

  const handleShare = async (id: string) => {
    try {
      const res = await api.post(`/reports/${id}/share`);
      const url = `${window.location.origin}${res.data.url}`;
      navigator.clipboard.writeText(url);
      toast.success("Public share link copied to clipboard!");
      fetchReports();
    } catch (err) {
      toast.error("Failed to generate share link");
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this report?")) return;
    try {
      await api.delete(`/reports/${id}`);
      toast.success("Report deleted");
      fetchReports();
    } catch (err) {
      toast.error("Failed to delete report");
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight">Crawl Reports</h1>
        <p className="text-muted mt-1">Review compiled website summaries and export compiled intelligence.</p>
      </div>

      {isLoading ? (
        <div className="flex h-64 items-center justify-center">
          <Spinner size="lg" />
        </div>
      ) : reports.length === 0 ? (
        <Card className="p-12 text-center text-muted space-y-4 max-w-lg mx-auto">
          <FileText className="h-12 w-12 mx-auto text-muted-foreground/55" />
          <h4 className="font-bold">No reports compiled yet</h4>
          <p className="text-sm">Reports are automatically generated when a crawl job completes successfully.</p>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {reports.map((rep) => (
            <Card key={rep.id} className="p-6 flex flex-col justify-between hover:shadow-md transition-shadow relative">
              <div className="space-y-3">
                <div className="flex justify-between items-start">
                  <div className="p-2.5 bg-primary/10 rounded-lg text-primary">
                    <FileText className="h-5 w-5" />
                  </div>
                  {rep.is_public && (
                    <Badge variant="success">Shared Publicly</Badge>
                  )}
                </div>

                <div>
                  <h3 className="font-bold text-lg leading-tight line-clamp-1">{rep.title}</h3>
                  <p className="text-xs text-muted mt-1 flex items-center">
                    <Calendar className="h-3 w-3 mr-1" />
                    {formatDate(rep.created_at)}
                  </p>
                </div>

                <p className="text-sm text-muted line-clamp-2">{rep.summary}</p>
              </div>

              <div className="border-t border-border/40 pt-4 mt-6 flex justify-between items-center gap-2">
                <Button asChild variant="outline" size="sm" className="flex-1">
                  <Link href={`/reports/${rep.id}`}>
                    <Eye className="h-4 w-4 mr-1.5" /> View
                  </Link>
                </Button>
                <Button variant="ghost" size="sm" onClick={() => handleShare(rep.id)}>
                  <Share2 className="h-4 w-4 text-muted" />
                </Button>
                <Button variant="ghost" size="sm" onClick={() => handleDelete(rep.id)}>
                  <Trash2 className="h-4 w-4 text-rose-500" />
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
