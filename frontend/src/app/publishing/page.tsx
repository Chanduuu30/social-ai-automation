"use client";

import { useState } from "react";
import { Calendar as CalendarIcon, Clock, Play, CheckCircle2, AlertCircle, Plus, Sparkles } from "lucide-react";

export default function PublishingPage() {
  const [schedulers] = useState([
    {
      id: "sch_1",
      name: "Daily Government Awareness Digest",
      cron: "0 0 9 * * * (Daily at 09:00 AM)",
      platform: "Instagram & Facebook",
      status: "Active",
      nextRun: "Tomorrow at 09:00 AM",
    },
    {
      id: "sch_2",
      name: "Weekly Clean Energy & Fact Summary",
      cron: "0 0 10 * * MON (Weekly Mondays)",
      platform: "LinkedIn & Twitter",
      status: "Active",
      nextRun: "Monday at 10:00 AM",
    },
    {
      id: "sch_3",
      name: "Monthly Public Policy Report",
      cron: "0 0 12 1 * * (1st of every Month)",
      platform: "All Platforms",
      status: "Active",
      nextRun: "Aug 1, 2026 at 12:00 PM",
    },
  ]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white flex items-center gap-2">
            Publishing & Automated Scheduler <CalendarIcon className="w-5 h-5 text-purple-400" />
          </h2>
          <p className="text-sm text-gray-400 mt-1">
            APScheduler engine managing Daily, Weekly, Monthly, and Manual social media publishing triggers.
          </p>
        </div>

        <button className="px-4 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-bold text-xs shadow-md glow-purple flex items-center gap-2 transition-all">
          <Plus className="w-4 h-4" /> Schedule New Campaign Job
        </button>
      </div>

      {/* Active Scheduler Jobs Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {schedulers.map((s) => (
          <div key={s.id} className="glass-panel p-5 rounded-2xl border border-gray-800 space-y-4">
            <div className="flex items-center justify-between">
              <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                {s.status}
              </span>
              <Clock className="w-4 h-4 text-gray-400" />
            </div>

            <div>
              <h3 className="text-base font-bold text-white">{s.name}</h3>
              <p className="text-xs text-gray-400 mt-1 font-mono">{s.cron}</p>
            </div>

            <div className="p-3 bg-gray-900/60 rounded-xl border border-gray-800 text-xs space-y-1">
              <div className="flex justify-between">
                <span className="text-gray-400">Target Channels:</span>
                <span className="text-blue-400 font-semibold">{s.platform}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Next Execution:</span>
                <span className="text-gray-200 font-medium">{s.nextRun}</span>
              </div>
            </div>

            <button className="w-full py-2 rounded-xl bg-gray-800 hover:bg-gray-700 text-gray-200 font-bold text-xs flex items-center justify-center gap-2 transition-colors">
              <Play className="w-3.5 h-3.5 fill-gray-200" /> Trigger Instant Manual Run
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
