"use client";

import { useState } from "react";
import {
  Workflow,
  BookCheck,
  CheckCircle2,
  Calendar,
  Play,
  ArrowRight,
  ShieldAlert,
  Cpu,
  Layers,
  Sparkles,
  Activity,
  Globe,
} from "lucide-react";

export default function DashboardPage() {
  const [isRunning, setIsRunning] = useState(false);
  const [activeStep, setActiveStep] = useState<string | null>(null);

  const handleRunPipeline = () => {
    setIsRunning(true);
    setActiveStep("Research Engine");
    setTimeout(() => setActiveStep("Knowledge Extractor"), 1500);
    setTimeout(() => setActiveStep("Fact Verification"), 3000);
    setTimeout(() => setActiveStep("AI Gemma 3 Engine"), 4500);
    setTimeout(() => {
      setIsRunning(false);
      setActiveStep(null);
    }, 6000);
  };

  return (
    <div className="space-y-6">
      {/* Top Banner & Trigger Action */}
      <div className="glass-panel p-6 rounded-2xl border border-blue-500/20 relative overflow-hidden flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div className="relative z-10">
          <h2 className="text-2xl font-bold text-white flex items-center gap-2">
            Social AI Orchestration Center <Sparkles className="w-5 h-5 text-blue-400 fill-blue-400" />
          </h2>
          <p className="text-sm text-gray-400 mt-1 max-w-xl">
            Autonomous multi-engine pipeline for research collection, ground-truth verification, Gemma 3 content generation, and English-to-Telugu translation.
          </p>
        </div>
        <button
          onClick={handleRunPipeline}
          disabled={isRunning}
          className="relative z-10 px-5 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white font-semibold text-sm shadow-lg glow-blue flex items-center gap-2 transition-all disabled:opacity-50"
        >
          {isRunning ? (
            <>
              <Activity className="w-4 h-4 animate-spin text-blue-200" />
              <span>Executing {activeStep}...</span>
            </>
          ) : (
            <>
              <Play className="w-4 h-4 fill-white" />
              <span>Execute AI Pipeline</span>
            </>
          )}
        </button>
      </div>

      {/* Analytics Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-card p-5 rounded-2xl border border-gray-800">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Active Workflows</span>
            <div className="p-2 bg-blue-500/10 text-blue-400 rounded-lg">
              <Workflow className="w-5 h-5" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-white mt-3">12</p>
          <p className="text-xs text-emerald-400 mt-1 flex items-center gap-1">
            <span className="font-semibold">+3</span> node DAGs deployed
          </p>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-gray-800">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Verified Facts</span>
            <div className="p-2 bg-emerald-500/10 text-emerald-400 rounded-lg">
              <BookCheck className="w-5 h-5" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-white mt-3">428</p>
          <p className="text-xs text-emerald-400 mt-1 flex items-center gap-1">
            <span className="font-semibold">98.4%</span> verification rate
          </p>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-gray-800">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Pending Approvals</span>
            <div className="p-2 bg-amber-500/10 text-amber-400 rounded-lg">
              <CheckCircle2 className="w-5 h-5" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-white mt-3">3</p>
          <p className="text-xs text-amber-400 mt-1 flex items-center gap-1">Requires human review</p>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-gray-800">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Active Schedulers</span>
            <div className="p-2 bg-purple-500/10 text-purple-400 rounded-lg">
              <Calendar className="w-5 h-5" />
            </div>
          </div>
          <p className="text-3xl font-extrabold text-white mt-3">3</p>
          <p className="text-xs text-gray-400 mt-1">Daily, Weekly, Monthly</p>
        </div>
      </div>

      {/* Workflow Node Pipeline Visualization */}
      <div className="glass-panel p-6 rounded-2xl border border-gray-800">
        <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
          <Layers className="w-5 h-5 text-blue-400" /> Modular Engine Pipeline (DAG Architecture)
        </h3>

        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3">
          {[
            { id: "1", name: "Research", icon: Globe, status: "Ready" },
            { id: "2", name: "Scraper & Clean", icon: Layers, status: "Ready" },
            { id: "3", name: "Knowledge Base", icon: BookCheck, status: "Ready" },
            { id: "4", name: "Fact Verifier", icon: ShieldAlert, status: "Grounding" },
            { id: "5", name: "Gemma 3 AI", icon: Cpu, status: "Ollama" },
            { id: "6", name: "Captions & Visuals", icon: Sparkles, status: "Multi-Platform" },
            { id: "7", name: "Telugu Translation", icon: Globe, status: "Hashtag Protection" },
          ].map((step) => {
            const Icon = step.icon;
            const isStepActive = activeStep?.toLowerCase().includes(step.name.toLowerCase());

            return (
              <div
                key={step.id}
                className={`p-3.5 rounded-xl border transition-all ${
                  isStepActive
                    ? "bg-blue-600/30 border-blue-400 shadow-md scale-105"
                    : "bg-gray-900/60 border-gray-800"
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-bold text-blue-400 px-1.5 py-0.5 rounded bg-blue-500/10">
                    Node #{step.id}
                  </span>
                  <Icon className="w-4 h-4 text-gray-400" />
                </div>
                <p className="text-xs font-bold text-gray-200">{step.name}</p>
                <p className="text-[10px] text-gray-400 mt-1">{step.status}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Recent Audit Logs & System Health */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 glass-panel p-6 rounded-2xl border border-gray-800">
          <h3 className="text-lg font-bold text-white mb-4 flex items-center justify-between">
            <span>System Audit Log Feed</span>
            <span className="text-xs font-normal text-gray-400">Real-time async logs</span>
          </h3>

          <div className="space-y-3 max-h-64 overflow-y-auto pr-2">
            {[
              {
                time: "22:58:12",
                level: "INFO",
                module: "FactVerificationEngine",
                msg: "Cross-referenced 5 facts against 3 official gov sources. Confidence: HIGH.",
              },
              {
                time: "22:55:04",
                level: "INFO",
                module: "TranslationEngine",
                msg: "Translated caption to Telugu. Preserved #GovernmentScheme & #SolarEnergy.",
              },
              {
                time: "22:50:30",
                level: "INFO",
                module: "OllamaInferenceService",
                msg: "Gemma 3 generated Instagram & Twitter captions in 842ms.",
              },
              {
                time: "22:42:15",
                level: "WARN",
                module: "FactVerificationEngine",
                msg: "Statement 'Claim X' rejected due to similarity score 0.21 < threshold 0.35.",
              },
            ].map((log, i) => (
              <div key={i} className="p-3 bg-gray-900/60 rounded-xl border border-gray-800 text-xs flex gap-3">
                <span className="text-gray-500 font-mono">{log.time}</span>
                <span
                  className={`font-bold ${
                    log.level === "WARN" ? "text-amber-400" : "text-emerald-400"
                  }`}
                >
                  [{log.level}]
                </span>
                <span className="text-blue-400 font-medium">[{log.module}]</span>
                <span className="text-gray-300 flex-1">{log.msg}</span>
              </div>
            ))}
          </div>
        </div>

        {/* System Health */}
        <div className="glass-panel p-6 rounded-2xl border border-gray-800">
          <h3 className="text-lg font-bold text-white mb-4">Infrastructure Status</h3>
          <div className="space-y-3">
            {[
              { name: "PostgreSQL Database", status: "Healthy", detail: "AsyncPG Pool (10/10)" },
              { name: "Redis Cache & Queue", status: "Connected", detail: "DB 0 • Low Latency" },
              { name: "Ollama Gemma 3 Model", status: "Active", detail: "http://localhost:11434" },
              { name: "APScheduler Service", status: "Running", detail: "3 Active Jobs" },
            ].map((item, idx) => (
              <div key={idx} className="p-3 bg-gray-900/60 rounded-xl border border-gray-800 flex justify-between items-center">
                <div>
                  <p className="text-xs font-bold text-gray-200">{item.name}</p>
                  <p className="text-[10px] text-gray-400">{item.detail}</p>
                </div>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  {item.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
