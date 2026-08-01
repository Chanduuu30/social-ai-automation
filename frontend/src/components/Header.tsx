"use client";

import { Bell, Search, User, ShieldCheck } from "lucide-react";

export default function Header() {
  return (
    <header className="h-16 border-b border-gray-800/80 glass-panel px-6 flex items-center justify-between sticky top-0 z-20">
      {/* Search Input */}
      <div className="flex items-center space-x-3 w-96">
        <div className="relative w-full">
          <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search workflows, facts, or captions..."
            className="w-full bg-gray-900/60 text-sm text-gray-200 pl-9 pr-4 py-1.5 rounded-lg border border-gray-800 focus:outline-none focus:border-blue-500/50 transition-colors"
          />
        </div>
      </div>

      {/* Right Header Actions */}
      <div className="flex items-center space-x-4">
        {/* Verification Status Badge */}
        <div className="flex items-center space-x-2 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-xs font-medium">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>Fact Grounding Active</span>
        </div>

        {/* Notifications */}
        <button className="p-2 rounded-lg text-gray-400 hover:text-white hover:bg-gray-800 transition-colors relative">
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-blue-500 rounded-full"></span>
        </button>

        {/* User Profile */}
        <div className="flex items-center space-x-3 border-l border-gray-800 pl-4">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center text-white text-xs font-bold shadow-md">
            AD
          </div>
          <div>
            <p className="text-xs font-medium text-gray-200">Admin User</p>
            <p className="text-[10px] text-gray-400">System Architect</p>
          </div>
        </div>
      </div>
    </header>
  );
}
