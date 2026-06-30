"use client";

import { useState } from "react";
import { useAuthStore } from "@/store/authStore";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { GlassCard } from "@/components/ui/GlassCard";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Badge } from "@/components/ui/Badge";
import { User, Lock, Award, Key } from "lucide-react";
import toast from "react-hot-toast";

export default function SettingsPage() {
  const { user, checkMe } = useAuthStore();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [avatarUrl, setAvatarUrl] = useState(user?.avatar_url || "");
  const [isUpdatingProfile, setIsUpdatingProfile] = useState(false);

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [isUpdatingPassword, setIsUpdatingPassword] = useState(false);

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsUpdatingProfile(true);
    try {
      await api.patch("/users/profile", {
        full_name: fullName,
        avatar_url: avatarUrl || null
      });
      toast.success("Profile updated successfully!");
      checkMe();
    } catch (err) {
      toast.error("Failed to update profile");
    } finally {
      setIsUpdatingProfile(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentPassword || !newPassword) {
      toast.error("Please fill in password fields");
      return;
    }
    setIsUpdatingPassword(true);
    try {
      await api.patch("/auth/change-password", {
        current_password: currentPassword,
        new_password: newPassword
      });
      toast.success("Password changed successfully!");
      setCurrentPassword("");
      setNewPassword("");
    } catch (err: any) {
      toast.error(err.response?.data?.detail || "Failed to update password");
    } finally {
      setIsUpdatingPassword(false);
    }
  };

  return (
    <div className="space-y-8 max-w-4xl">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight">Account Settings</h1>
        <p className="text-muted mt-1">Configure profile details, subscription tiers, and passwords.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* Profile update form */}
        <div className="md:col-span-2 space-y-6">
          <Card className="p-6 space-y-4">
            <h3 className="text-lg font-bold flex items-center space-x-2">
              <User className="h-5 w-5 text-primary" />
              <span>Update Profile Info</span>
            </h3>

            <form onSubmit={handleUpdateProfile} className="space-y-4">
              <Input
                label="Full Name"
                placeholder="John Doe"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
              />

              <Input
                label="Avatar Image URL"
                placeholder="https://example.com/avatar.jpg"
                value={avatarUrl}
                onChange={(e) => setAvatarUrl(e.target.value)}
              />

              <Button type="submit" variant="primary" disabled={isUpdatingProfile}>
                {isUpdatingProfile ? "Saving changes..." : "Save Profile Details"}
              </Button>
            </form>
          </Card>

          {/* Password update form */}
          <Card className="p-6 space-y-4">
            <h3 className="text-lg font-bold flex items-center space-x-2">
              <Lock className="h-5 w-5 text-primary" />
              <span>Update Security Password</span>
            </h3>

            <form onSubmit={handleChangePassword} className="space-y-4">
              <Input
                type="password"
                label="Current Password"
                placeholder="••••••••"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
              />

              <Input
                type="password"
                label="New Password"
                placeholder="••••••••"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
              />

              <Button type="submit" variant="primary" disabled={isUpdatingPassword}>
                {isUpdatingPassword ? "Updating..." : "Change Account Password"}
              </Button>
            </form>
          </Card>
        </div>

        {/* Subscription Plan details card */}
        <div className="md:col-span-1">
          <GlassCard className="p-6 space-y-6 border-primary/20">
            <div className="space-y-1">
              <h3 className="text-lg font-bold flex items-center space-x-2">
                <Award className="h-5 w-5 text-primary" />
                <span>Subscription Plan</span>
              </h3>
              <p className="text-xs text-muted">Your current billing tier details</p>
            </div>

            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Plan Level</span>
                <Badge variant="primary" className="capitalize px-3 py-1 font-bold">
                  {user?.plan} plan
                </Badge>
              </div>

              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Crawl Quota</span>
                <span className="text-sm font-semibold">{user?.crawl_quota} runs / mo</span>
              </div>

              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Quota Used</span>
                <span className="text-sm font-semibold">{user?.crawls_used} runs</span>
              </div>

              <div className="border-t border-border/40 pt-4 text-center">
                <Button variant="outline" className="w-full">
                  Upgrade billing plan
                </Button>
              </div>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
}
