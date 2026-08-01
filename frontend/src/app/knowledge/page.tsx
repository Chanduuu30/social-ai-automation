"use client";

import { useState } from "react";
import { BookOpen, CheckCircle2, ShieldCheck, HelpCircle, Lightbulb, TrendingUp, AlertTriangle } from "lucide-react";

export default function KnowledgePage() {
  const [activeTab, setActiveTab] = useState<"facts" | "stats" | "tips" | "guidelines" | "helplines">("facts");

  const facts = [
    {
      statement: "Government rooftop solar subsidy scheme offers up to 40% financial assistance for installations up to 3 kW capacity.",
      source: "https://pib.gov.in/solar-initiative-2026",
      confidence: "HIGH",
      similarity: "0.89",
    },
    {
      statement: "National solar energy capacity reached 100 GW in 2026 across industrial and residential grids.",
      source: "https://pib.gov.in/solar-initiative-2026",
      confidence: "HIGH",
      similarity: "0.94",
    },
  ];

  const stats = [
    { metric: "Rooftop Subsidy Percentage", value: "40%", source: "https://pib.gov.in/solar-initiative-2026" },
    { metric: "Total Solar Grid Capacity", value: "100 GW", source: "https://pib.gov.in/solar-initiative-2026" },
  ];

  const tips = [
    { title: "Apply via Portal", description: "Submit application documents on the official government energy portal within 30 days." },
    { title: "Net Metering Setup", description: "Ensure net metering clearance from local power distribution discoms before installation." },
  ];

  const guidelines = [
    { title: "Empaneled Vendors Only", content: "Procure solar modules exclusively from MNRE approved manufacturers." },
  ];

  const helplines = [
    { name: "National Clean Energy Toll-Free Helpline", number: "1800-180-3333", serviceTime: "24x7 Support" },
    { name: "Cyber Crime Financial Fraud Helpline", number: "1930", serviceTime: "Immediate Assistance" },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white flex items-center gap-2">
          Ground-Truth Knowledge Base <BookOpen className="w-5 h-5 text-blue-400" />
        </h2>
        <p className="text-sm text-gray-400 mt-1">
          Synthesizes raw scraped articles into grounded Facts, Statistics, Actionable Tips, Government Guidelines, and Emergency Helplines.
        </p>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-gray-800 space-x-2">
        {[
          { id: "facts", label: "Ground-Truth Facts", icon: ShieldCheck, count: facts.length },
          { id: "stats", label: "Statistics", icon: TrendingUp, count: stats.length },
          { id: "tips", label: "Actionable Tips", icon: Lightbulb, count: tips.length },
          { id: "guidelines", label: "Gov Guidelines", icon: CheckCircle2, count: guidelines.length },
          { id: "helplines", label: "Emergency Helplines", icon: HelpCircle, count: helplines.length },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-4 py-2.5 text-xs font-bold rounded-t-xl border-b-2 flex items-center gap-2 transition-all ${
                isActive
                  ? "border-blue-500 text-blue-400 bg-blue-500/10"
                  : "border-transparent text-gray-400 hover:text-gray-200 hover:bg-gray-800/40"
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{tab.label}</span>
              <span className="px-1.5 py-0.2 rounded-full text-[10px] bg-gray-800 text-gray-300">
                {tab.count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Tab Content Panels */}
      <div className="glass-panel p-6 rounded-2xl border border-gray-800">
        {activeTab === "facts" && (
          <div className="space-y-3">
            <h3 className="text-sm font-bold text-gray-300 uppercase tracking-wider mb-2">
              Cross-Verified Factual Statements
            </h3>
            {facts.map((item, idx) => (
              <div key={idx} className="p-4 bg-gray-900/60 rounded-xl border border-gray-800 flex justify-between items-start gap-4">
                <div className="space-y-1">
                  <p className="text-xs font-semibold text-gray-100 leading-relaxed">{item.statement}</p>
                  <p className="text-[10px] text-gray-500 font-mono">Reference Source: {item.source}</p>
                </div>
                <div className="flex flex-col items-end gap-1">
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                    Confidence: {item.confidence}
                  </span>
                  <span className="text-[10px] text-gray-400">Jaccard Score: {item.similarity}</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === "stats" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {stats.map((s, idx) => (
              <div key={idx} className="p-4 bg-gray-900/60 rounded-xl border border-gray-800 flex items-center justify-between">
                <div>
                  <p className="text-xs font-bold text-gray-400">{s.metric}</p>
                  <p className="text-2xl font-extrabold text-blue-400 mt-1">{s.value}</p>
                  <p className="text-[10px] text-gray-500 font-mono mt-1">{s.source}</p>
                </div>
                <TrendingUp className="w-8 h-8 text-blue-500/20" />
              </div>
            ))}
          </div>
        )}

        {activeTab === "tips" && (
          <div className="space-y-3">
            {tips.map((t, idx) => (
              <div key={idx} className="p-4 bg-gray-900/60 rounded-xl border border-gray-800 space-y-1">
                <p className="text-sm font-bold text-amber-400 flex items-center gap-2">
                  <Lightbulb className="w-4 h-4 text-amber-400" /> {t.title}
                </p>
                <p className="text-xs text-gray-300">{t.description}</p>
              </div>
            ))}
          </div>
        )}

        {activeTab === "guidelines" && (
          <div className="space-y-3">
            {guidelines.map((g, idx) => (
              <div key={idx} className="p-4 bg-gray-900/60 rounded-xl border border-gray-800 space-y-1">
                <p className="text-sm font-bold text-blue-400 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-blue-400" /> {g.title}
                </p>
                <p className="text-xs text-gray-300">{g.content}</p>
              </div>
            ))}
          </div>
        )}

        {activeTab === "helplines" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {helplines.map((h, idx) => (
              <div key={idx} className="p-4 bg-gray-900/60 rounded-xl border border-gray-800 space-y-2">
                <div className="flex items-center justify-between">
                  <p className="text-xs font-bold text-gray-300">{h.name}</p>
                  <span className="text-[10px] text-gray-400">{h.serviceTime}</span>
                </div>
                <p className="text-xl font-extrabold text-emerald-400 font-mono">{h.number}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
