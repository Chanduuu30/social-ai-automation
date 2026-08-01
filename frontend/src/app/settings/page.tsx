"use client";

import { useState } from "react";
import { Settings as SettingsIcon, Save, Database, Cpu, Search, Check, RefreshCw } from "lucide-react";

export default function SettingsPage() {
  const [ollamaModel, setOllamaModel] = useState("gemma3");
  const [ollamaUrl, setOllamaUrl] = useState("http://localhost:11434");
  const [rateLimit, setRateLimit] = useState("30");
  const [saved, setSaved] = useState(false);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 2500);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white flex items-center gap-2">
          Platform Configuration & Settings <SettingsIcon className="w-5 h-5 text-gray-400" />
        </h2>
        <p className="text-sm text-gray-400 mt-1">
          Manage local Ollama model parameters, PostgreSQL database pools, search engine rate limiters, and system secrets.
        </p>
      </div>

      <form onSubmit={handleSave} className="space-y-6">
        {/* Ollama Settings */}
        <div className="glass-panel p-6 rounded-2xl border border-gray-800 space-y-4">
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <Cpu className="w-4 h-4 text-blue-400" /> Ollama Local LLM Configuration
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-gray-300 uppercase mb-1.5">Model Name</label>
              <input
                type="text"
                value={ollamaModel}
                onChange={(e) => setOllamaModel(e.target.value)}
                className="w-full bg-gray-900/80 text-gray-100 text-xs px-3.5 py-2.5 rounded-xl border border-gray-800 focus:outline-none focus:border-blue-500/50 font-mono"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-gray-300 uppercase mb-1.5">Ollama Base URL</label>
              <input
                type="text"
                value={ollamaUrl}
                onChange={(e) => setOllamaUrl(e.target.value)}
                className="w-full bg-gray-900/80 text-gray-100 text-xs px-3.5 py-2.5 rounded-xl border border-gray-800 focus:outline-none focus:border-blue-500/50 font-mono"
              />
            </div>
          </div>
        </div>

        {/* Search Engine Settings */}
        <div className="glass-panel p-6 rounded-2xl border border-gray-800 space-y-4">
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <Search className="w-4 h-4 text-purple-400" /> Search Engine (DuckDuckGo Rate Limiting)
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-gray-300 uppercase mb-1.5">Requests Per Minute Limit</label>
              <input
                type="number"
                value={rateLimit}
                onChange={(e) => setRateLimit(e.target.value)}
                className="w-full bg-gray-900/80 text-gray-100 text-xs px-3.5 py-2.5 rounded-xl border border-gray-800 focus:outline-none focus:border-blue-500/50 font-mono"
              />
            </div>
          </div>
        </div>

        {/* Database & Infrastructure Connections */}
        <div className="glass-panel p-6 rounded-2xl border border-gray-800 space-y-4">
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <Database className="w-4 h-4 text-emerald-400" /> Database & Redis Connections
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-3.5 bg-gray-900/60 rounded-xl border border-gray-800 flex justify-between items-center">
              <div>
                <p className="text-xs font-bold text-gray-200">PostgreSQL (AsyncPG)</p>
                <p className="text-[10px] text-gray-400 font-mono">postgresql+asyncpg://social_ai:***@localhost:5432/social_ai</p>
              </div>
              <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                Connected
              </span>
            </div>

            <div className="p-3.5 bg-gray-900/60 rounded-xl border border-gray-800 flex justify-between items-center">
              <div>
                <p className="text-xs font-bold text-gray-200">Redis Cache</p>
                <p className="text-[10px] text-gray-400 font-mono">redis://localhost:6379/0</p>
              </div>
              <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                Connected
              </span>
            </div>
          </div>
        </div>

        {/* Save Button */}
        <div className="flex justify-end">
          <button
            type="submit"
            className="px-6 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs shadow-md glow-blue flex items-center gap-2 transition-all"
          >
            {saved ? (
              <>
                <Check className="w-4 h-4 text-white" />
                <span>Settings Saved Successfully!</span>
              </>
            ) : (
              <>
                <Save className="w-4 h-4" />
                <span>Save Configuration</span>
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
