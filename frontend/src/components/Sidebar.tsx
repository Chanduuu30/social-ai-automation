"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Search,
  BookOpen,
  FileText,
  CheckCircle2,
  Calendar,
  BarChart3,
  Settings,
  Bot,
  Sparkles,
} from "lucide-react";

const navigation = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "Research Engine", href: "/research", icon: Search },
  { name: "Knowledge Base", href: "/knowledge", icon: BookOpen },
  { name: "Generated Posts", href: "/generated-posts", icon: FileText },
  { name: "Approval Queue", href: "/approval-queue", icon: CheckCircle2, badge: "3" },
  { name: "Publishing", href: "/publishing", icon: Calendar },
  { name: "Analytics", href: "/analytics", icon: BarChart3 },
  { name: "Settings", href: "/settings", icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 glass-panel border-r border-gray-800 flex flex-col justify-between h-screen sticky top-0 z-30">
      <div>
        {/* Brand Logo & Header */}
        <div className="p-5 border-b border-gray-800/80 flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-tr from-blue-600 to-indigo-600 rounded-xl shadow-lg glow-blue">
            <Bot className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-lg text-white tracking-wide flex items-center gap-1.5">
              Social AI <Sparkles className="w-4 h-4 text-blue-400 fill-blue-400" />
            </h1>
            <p className="text-xs text-gray-400">Automation Platform</p>
          </div>
        </div>

        {/* Navigation Menu */}
        <nav className="px-3 py-4 space-y-1">
          {navigation.map((item) => {
            const isActive = pathname === item.href;
            const Icon = item.icon;

            return (
              <Link
                key={item.name}
                href={item.href}
                className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 ${
                  isActive
                    ? "bg-blue-600/20 text-blue-400 border border-blue-500/30 font-semibold shadow-sm"
                    : "text-gray-400 hover:text-gray-200 hover:bg-gray-800/50"
                }`}
              >
                <div className="flex items-center space-x-3">
                  <Icon className={`w-4 h-4 ${isActive ? "text-blue-400" : "text-gray-400"}`} />
                  <span>{item.name}</span>
                </div>
                {item.badge && (
                  <span className="px-2 py-0.5 text-xs font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30 rounded-full">
                    {item.badge}
                  </span>
                )}
              </Link>
            );
          })}
        </nav>
      </div>

      {/* Footer Model Status Badge */}
      <div className="p-4 border-t border-gray-800/80">
        <div className="bg-gray-900/80 rounded-xl p-3 border border-gray-800 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
            </span>
            <div>
              <p className="text-xs font-semibold text-gray-200">Gemma 3 (Ollama)</p>
              <p className="text-[10px] text-emerald-400">Local Active • 11434</p>
            </div>
          </div>
          <span className="text-[10px] px-2 py-0.5 rounded bg-blue-500/20 text-blue-300 border border-blue-500/30">
            v1.0
          </span>
        </div>
      </div>
    </aside>
  );
}
