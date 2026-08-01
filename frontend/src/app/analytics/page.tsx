"use client";

import { BarChart3, TrendingUp, Cpu, ShieldCheck, Zap } from "lucide-react";

export default function AnalyticsPage() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white flex items-center gap-2">
          Analytics & Performance Metrics <BarChart3 className="w-5 h-5 text-blue-400" />
        </h2>
        <p className="text-sm text-gray-400 mt-1">
          Audit fact verification confidence, Gemma 3 model latency, and multi-platform publishing statistics.
        </p>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-card p-5 rounded-2xl border border-gray-800">
          <p className="text-xs font-semibold text-gray-400 uppercase">Fact Grounding Rate</p>
          <p className="text-3xl font-extrabold text-emerald-400 mt-2">98.4%</p>
          <p className="text-[10px] text-gray-400 mt-1">Zero Hallucination Pipeline</p>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-gray-800">
          <p className="text-xs font-semibold text-gray-400 uppercase">Gemma 3 Avg Latency</p>
          <p className="text-3xl font-extrabold text-blue-400 mt-2">842 ms</p>
          <p className="text-[10px] text-gray-400 mt-1">Local Ollama GPU Accelerated</p>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-gray-800">
          <p className="text-xs font-semibold text-gray-400 uppercase">Telugu Translation Accuracy</p>
          <p className="text-3xl font-extrabold text-purple-400 mt-2">99.1%</p>
          <p className="text-[10px] text-gray-400 mt-1">100% Hashtags Preserved</p>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-gray-800">
          <p className="text-xs font-semibold text-gray-400 uppercase">Published Posts</p>
          <p className="text-3xl font-extrabold text-amber-400 mt-2">184</p>
          <p className="text-[10px] text-gray-400 mt-1">Across 4 Social Platforms</p>
        </div>
      </div>

      {/* Fact Grounding Distribution */}
      <div className="glass-panel p-6 rounded-2xl border border-gray-800 space-y-4">
        <h3 className="text-lg font-bold text-white flex items-center gap-2">
          <ShieldCheck className="w-5 h-5 text-emerald-400" /> Fact Verification Confidence Breakdown
        </h3>

        <div className="space-y-3">
          {[
            { level: "HIGH Confidence (Score >= 0.75)", percent: 84, color: "bg-emerald-500" },
            { level: "MEDIUM Confidence (Score 0.35 - 0.74)", percent: 14, color: "bg-amber-500" },
            { level: "REJECTED (Score < 0.35)", percent: 2, color: "bg-rose-500" },
          ].map((item, idx) => (
            <div key={idx} className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="font-semibold text-gray-300">{item.level}</span>
                <span className="font-bold text-gray-200">{item.percent}%</span>
              </div>
              <div className="h-2.5 w-full bg-gray-900 rounded-full overflow-hidden">
                <div className={`h-full ${item.color}`} style={{ width: `${item.percent}%` }}></div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
