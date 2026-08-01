"use client";

import { useState } from "react";
import { Search, Globe, ShieldCheck, Rss, Newspaper, ExternalLink, Filter, Sparkles, CheckCircle } from "lucide-react";

export default function ResearchPage() {
  const [query, setQuery] = useState("National Clean Energy Policy 2026");
  const [isSearching, setIsSearching] = useState(false);

  const [sources, setSources] = useState([
    {
      url: "https://pib.gov.in/solar-initiative-2026",
      title: "Government Solar Capacity Reaches 100 GW Target",
      summary: "Official release from Ministry of New & Renewable Energy announcing subsidy programs for rooftop solar installations.",
      type: "Government Website",
      trustScore: 0.95,
      trustLevel: "High",
    },
    {
      url: "https://wikipedia.org/wiki/Renewable_energy_in_India",
      title: "Renewable Energy Development Overview",
      summary: "Comprehensive statistical analysis of energy transitions, wind power, and solar grid capacity.",
      type: "Wikipedia",
      trustScore: 0.85,
      trustLevel: "High",
    },
    {
      url: "https://news.example.com/energy-updates-2026",
      title: "Clean Energy Subsidies and Scheme Guidelines",
      summary: "Detailed summary of application procedures and financial incentives for clean energy adopters.",
      type: "News Website",
      trustScore: 0.78,
      trustLevel: "Medium",
    },
  ]);

  const handleResearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query) return;
    setIsSearching(true);
    setTimeout(() => {
      setIsSearching(false);
    }, 1200);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white flex items-center gap-2">
          Multi-Source Research Collector <Search className="w-5 h-5 text-blue-400" />
        </h2>
        <p className="text-sm text-gray-400 mt-1">
          Collects, deduplicates, and assigns domain trust scores across Government sites, Wikipedia, RSS feeds, and DuckDuckGo.
        </p>
      </div>

      {/* Search Input Bar */}
      <form onSubmit={handleResearch} className="glass-panel p-4 rounded-2xl border border-gray-800 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-5 h-5 text-gray-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Enter research topic (e.g. AI Policy, Clean Energy, Public Health)..."
            className="w-full bg-gray-900/80 text-gray-100 text-sm pl-11 pr-4 py-3 rounded-xl border border-gray-800 focus:outline-none focus:border-blue-500/50 transition-colors"
          />
        </div>

        <button
          type="submit"
          disabled={isSearching}
          className="px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-semibold text-sm shadow-md glow-blue flex items-center justify-center gap-2 transition-all disabled:opacity-50"
        >
          {isSearching ? (
            <span>Searching...</span>
          ) : (
            <>
              <Sparkles className="w-4 h-4" />
              <span>Collect Sources</span>
            </>
          )}
        </button>
      </form>

      {/* Trust Score & Source Distribution */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="glass-card p-4 rounded-xl border border-gray-800 flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase">Government Sources</p>
            <p className="text-xl font-bold text-emerald-400 mt-1">95% Trust Score</p>
          </div>
          <div className="p-2 bg-emerald-500/10 rounded-lg text-emerald-400">
            <ShieldCheck className="w-6 h-6" />
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl border border-gray-800 flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase">Deduplication Status</p>
            <p className="text-xl font-bold text-blue-400 mt-1">0 Duplicates Found</p>
          </div>
          <div className="p-2 bg-blue-500/10 rounded-lg text-blue-400">
            <CheckCircle className="w-6 h-6" />
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl border border-gray-800 flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase">Active Collectors</p>
            <p className="text-xl font-bold text-purple-400 mt-1">7 Engine Adapters</p>
          </div>
          <div className="p-2 bg-purple-500/10 rounded-lg text-purple-400">
            <Globe className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Results List */}
      <div className="glass-panel p-6 rounded-2xl border border-gray-800 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-bold text-white">Collected Research Sources ({sources.length})</h3>
          <span className="text-xs text-gray-400">Sorted by Trust Score</span>
        </div>

        <div className="space-y-3">
          {sources.map((item, idx) => (
            <div key={idx} className="p-4 bg-gray-900/60 rounded-xl border border-gray-800 hover:border-gray-700 transition-colors space-y-2">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <a
                    href={item.url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-base font-bold text-blue-400 hover:underline flex items-center gap-1.5"
                  >
                    {item.title} <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                  <p className="text-xs text-gray-500 font-mono mt-0.5">{item.url}</p>
                </div>
                <div className="flex items-center gap-2">
                  <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-blue-500/10 text-blue-300 border border-blue-500/20">
                    {item.type}
                  </span>
                  <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                    {Math.round(item.trustScore * 100)}% Trust
                  </span>
                </div>
              </div>
              <p className="text-xs text-gray-300 leading-relaxed">{item.summary}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
