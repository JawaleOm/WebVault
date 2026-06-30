"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useAuthStore } from "@/store/authStore";
import { useTheme } from "next-themes";
import { 
  Globe, LayoutDashboard, Compass, Search, BarChart3, FileText, Settings, User, LogOut, Sun, Moon, ShieldAlert
} from "lucide-react";
import { Spinner } from "@/components/ui/Spinner";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const { user, isAuthenticated, isLoading, checkMe, logout } = useAuthStore();
  const { theme, setTheme } = useTheme();

  useEffect(() => {
    checkMe();
  }, [checkMe]);

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isLoading, isAuthenticated, router]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  const navItems = [
    { name: "Overview", href: "/dashboard", icon: LayoutDashboard },
    { name: "Crawl Crawler", href: "/crawler", icon: Compass },
    { name: "Search Engine", href: "/search", icon: Search },
    { name: "Analytics", href: "/analytics", icon: BarChart3 },
    { name: "Reports", href: "/reports", icon: FileText },
    { name: "Settings", href: "/settings", icon: Settings },
  ];

  return (
    <div className="min-h-screen bg-background flex text-foreground">
      {/* Sidebar */}
      <aside className="hidden md:flex flex-col w-64 border-r border-border/40 bg-card/10 backdrop-blur-md p-6 justify-between">
        <div className="space-y-8">
          <div className="flex items-center space-x-2">
            <Globe className="h-6 w-6 text-primary" />
            <span className="text-lg font-bold tracking-tight bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
              WebVault
            </span>
          </div>

          <nav className="space-y-1.5">
            {navItems.map((item) => (
              <Link
                key={item.name}
                href={item.href}
                className="flex items-center space-x-3 px-3 py-2.5 rounded-lg text-sm font-medium hover:bg-primary/10 hover:text-primary transition-all duration-200"
              >
                <item.icon className="h-4 w-4" />
                <span>{item.name}</span>
              </Link>
            ))}

            {/* Admin only route */}
            {(user?.role === "admin" || user?.role === "superadmin") && (
              <Link
                href="/admin"
                className="flex items-center space-x-3 px-3 py-2.5 rounded-lg text-sm font-medium hover:bg-accent/10 hover:text-accent transition-all duration-200"
              >
                <ShieldAlert className="h-4 w-4 text-accent" />
                <span className="text-accent">Admin panel</span>
              </Link>
            )}
          </nav>
        </div>

        <div className="space-y-4">
          <div className="border-t border-border/40 pt-4 flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="h-9 w-9 rounded-full bg-primary/20 flex items-center justify-center font-bold text-primary">
                {user?.username?.[0]?.toUpperCase()}
              </div>
              <div className="text-left">
                <p className="text-sm font-semibold truncate max-w-[120px]">{user?.full_name || user?.username}</p>
                <p className="text-xs text-muted capitalize">{user?.plan} plan</p>
              </div>
            </div>
          </div>

          <div className="flex space-x-2">
            <button
              onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
              className="p-2 border border-border/40 rounded-lg hover:bg-foreground/5 transition-colors"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            <button
              onClick={() => {
                logout();
                router.push("/login");
              }}
              className="flex-1 flex items-center justify-center space-x-2 px-3 py-2 border border-border/40 rounded-lg text-sm hover:bg-rose-500/10 hover:text-rose-500 transition-colors"
            >
              <LogOut className="h-4 w-4" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-h-screen overflow-hidden">
        {/* Top Navbar for Mobile */}
        <header className="md:hidden flex items-center justify-between px-6 py-4 border-b border-border/40 bg-background/80 backdrop-blur-md">
          <div className="flex items-center space-x-2">
            <Globe className="h-6 w-6 text-primary" />
            <span className="text-lg font-bold">WebVault</span>
          </div>
          <div className="flex items-center space-x-4">
            <button onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
              {theme === "dark" ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
            </button>
            <button
              onClick={() => {
                logout();
                router.push("/login");
              }}
              className="text-rose-500"
            >
              <LogOut className="h-5 w-5" />
            </button>
          </div>
        </header>

        {/* Inner page container */}
        <main className="flex-1 overflow-y-auto p-6 md:p-10 space-y-6">
          {children}
        </main>
      </div>
    </div>
  );
}
