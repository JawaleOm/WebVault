"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { GlassCard } from "@/components/ui/GlassCard";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/Spinner";
import { 
  ShieldCheck, Users, Compass, BarChart, Server, Ban, CheckCircle, RefreshCw, ArrowLeft, Terminal
} from "lucide-react";
import { formatDate } from "@/lib/utils";
import toast from "react-hot-toast";

export default function AdminPage() {
  const [stats, setStats] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  async function fetchAdminData() {
    try {
      const [statsRes, usersRes, logsRes] = await Promise.all([
        api.get("/admin/stats"),
        api.get("/admin/users?page=1&page_size=20"),
        api.get("/admin/logs?page=1&page_size=25")
      ]);
      setStats(statsRes.data);
      setUsers(usersRes.data || []);
      setLogs(logsRes.data || []);
    } catch (err) {
      toast.error("Failed to load admin controls data");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    fetchAdminData();
  }, []);

  const handleToggleActive = async (targetUser: any) => {
    try {
      await api.patch(`/admin/users/${targetUser.id}`, {
        is_active: !targetUser.is_active
      });
      toast.success("User status modified successfully!");
      fetchAdminData();
    } catch (err) {
      toast.error("Failed to modify user status");
    }
  };

  const handleChangePlan = async (targetUserId: string, newPlan: string) => {
    try {
      await api.patch(`/admin/users/${targetUserId}`, {
        plan: newPlan,
        crawl_quota: newPlan === "pro" ? 100 : newPlan === "enterprise" ? 1000 : 10
      });
      toast.success("User billing subscription changed!");
      fetchAdminData();
    } catch (err) {
      toast.error("Failed to update user plan");
    }
  };

  if (isLoading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Spinner size="lg" />
      </div>
    );
  }

  const globalStats = [
    { label: "Total Accounts", value: stats?.total_users || 0, icon: Users, color: "text-primary bg-primary/10" },
    { label: "Active Sessions", value: stats?.active_users || 0, icon: ShieldCheck, color: "text-emerald-500 bg-emerald-500/10" },
    { label: "Platform Crawls", value: stats?.total_crawls || 0, icon: Compass, color: "text-secondary bg-secondary/10" },
    { label: "Running Crawl Tasks", value: stats?.running_crawls || 0, icon: RefreshCw, color: "text-amber-500 bg-amber-500/10 animate-spin" },
    { label: "Total Mapped Pages", value: stats?.total_pages || 0, icon: Server, color: "text-indigo-500 bg-indigo-500/10" },
  ];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex justify-between items-center border-b border-border/40 pb-6">
        <div className="space-y-1">
          <h1 className="text-3xl font-extrabold tracking-tight flex items-center space-x-2">
            <ShieldCheck className="h-8 w-8 text-primary" />
            <span>Platform Administrative Panel</span>
          </h1>
          <p className="text-muted">Manage registered users, inspect active workloads, and review audit trails.</p>
        </div>
        <Button asChild variant="outline" size="sm">
          <Link href="/dashboard">
            <ArrowLeft className="h-4 w-4 mr-2" /> Back to Dashboard
          </Link>
        </Button>
      </div>

      {/* Global Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-6">
        {globalStats.map((item, i) => (
          <GlassCard key={i} className="p-5 flex flex-col justify-between hover:shadow-md transition-shadow">
            <div className="flex justify-between items-center text-xs font-semibold text-muted tracking-wider uppercase">
              <span>{item.label}</span>
              <div className={`p-2 rounded-lg ${item.color}`}>
                <item.icon className="h-4 w-4" />
              </div>
            </div>
            <div className="text-3xl font-bold mt-4">{item.value}</div>
          </GlassCard>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
        {/* User Management Panel */}
        <div className="xl:col-span-2 space-y-4">
          <h3 className="text-lg font-bold">User Registrations</h3>
          <Card className="p-6">
            <div className="overflow-x-auto border border-border/40 rounded-xl">
              <table className="w-full text-sm text-left">
                <thead className="bg-foreground/5 border-b border-border/40 text-xs text-muted uppercase">
                  <tr>
                    <th className="px-6 py-4">Username / Email</th>
                    <th className="px-6 py-4">Status</th>
                    <th className="px-6 py-4">Billing Plan</th>
                    <th className="px-6 py-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/20">
                  {users.map((u) => (
                    <tr key={u.id} className="hover:bg-foreground/5 transition-colors">
                      <td className="px-6 py-4">
                        <div className="font-semibold">{u.username}</div>
                        <div className="text-xs text-muted truncate max-w-[180px]">{u.email}</div>
                      </td>
                      <td className="px-6 py-4">
                        <Badge variant={u.is_active ? "success" : "danger"}>
                          {u.is_active ? "active" : "blocked"}
                        </Badge>
                      </td>
                      <td className="px-6 py-4">
                        <select
                          className="h-8 border border-border bg-background px-2.5 rounded text-xs capitalize"
                          value={u.plan}
                          onChange={(e) => handleChangePlan(u.id, e.target.value)}
                        >
                          <option value="free">free</option>
                          <option value="pro">pro</option>
                          <option value="enterprise">enterprise</option>
                        </select>
                      </td>
                      <td className="px-6 py-4 text-right">
                        <Button 
                          variant={u.is_active ? "danger" : "primary"} 
                          size="sm"
                          onClick={() => handleToggleActive(u)}
                        >
                          {u.is_active ? <Ban className="h-4 w-4 mr-1.5" /> : <CheckCircle className="h-4 w-4 mr-1.5" />}
                          {u.is_active ? "Block" : "Activate"}
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </div>

        {/* Audit logs panel */}
        <div className="xl:col-span-1 space-y-4">
          <h3 className="text-lg font-bold flex items-center space-x-2">
            <Terminal className="h-5 w-5 text-primary" />
            <span>Audit System logs</span>
          </h3>
          <Card className="p-5 bg-slate-950 text-emerald-400 font-mono text-[10px] space-y-3 max-h-[480px] overflow-y-auto rounded-xl">
            {logs.length === 0 ? (
              <p className="text-muted italic">No audit trail logs recorded yet.</p>
            ) : (
              logs.map((log) => (
                <div key={log.id} className="space-y-0.5 border-b border-border/10 pb-2">
                  <div className="flex justify-between items-center text-[9px] text-muted-foreground">
                    <span>{log.level} | {log.module || "SYSTEM"}</span>
                    <span>{formatDate(log.created_at)}</span>
                  </div>
                  <div className="text-foreground/90">{log.message}</div>
                </div>
              ))
            )}
          </Card>
        </div>
      </div>
    </div>
  );
}
