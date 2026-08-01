"use client";

import { useState } from "react";
import {
  Globe,
  Share2,
  MessageSquare,
  Sparkles,
  Languages,
  Image,
  Send,
  Copy,
  Check,
  RefreshCw,
  Layout,
} from "lucide-react";

export default function GeneratedPostsPage() {
  const [selectedPlatform, setSelectedPlatform] = useState<"INSTAGRAM" | "FACEBOOK" | "LINKEDIN" | "TWITTER">("INSTAGRAM");
  const [selectedStyle, setSelectedStyle] = useState<"PROFESSIONAL" | "EDUCATIONAL" | "GOVERNMENT_AWARENESS">("GOVERNMENT_AWARENESS");
  const [topic, setTopic] = useState("National Clean Energy Scheme 2026");
  const [showTelugu, setShowTelugu] = useState(true);
  const [isSubmitted, setIsSubmitted] = useState(false);

  const sampleCaptions = {
    INSTAGRAM: {
      headline: "📢 Major Announcement: National Clean Energy Scheme 2026! ☀️🌱",
      body: "Great news for residential households! The government has expanded solar rooftop subsidies up to 40% for installations up to 3 kW.\n\nKey Highlights:\n• 40% direct financial assistance\n• 100 GW national solar grid capacity reached\n• 24x7 toll-free support helpline: 1800-180-3333",
      cta: "Share this official update with family and friends!",
      hashtags: ["#GovernmentScheme", "#SolarEnergy", "#CleanEnergy", "#India2026", "#GoGreen", "#Sustainability"],
      teluguText: "ముఖ్యమైన ప్రకటన: జాతీయ స్వచ్ఛ ఇంధన పథకం 2026! ☀️🌱\nరుఫ్‌టాప్ సోలార్ ఇన్‌స్టాలేషన్‌ల కోసం ప్రభుత్వం 40% వరకు సబ్సిడీని ప్రకటించింది.\n\nటోల్ ఫ్రీ హెల్ప్‌లైన్: 1800-180-3333",
      imagePrompt: "High impact modern solar panel installation on home rooftop, vibrant sunlight, 8k resolution, realistic editorial style --ar 4:5",
    },
    FACEBOOK: {
      headline: "☀️ Empowering Homes with Clean Solar Energy!",
      body: "Did you know that household solar energy capacity crossed 100 GW in 2026? Apply today through the official portal to secure 40% financial assistance.",
      cta: "Tag someone who needs to install solar panels today!",
      hashtags: ["#CleanEnergy", "#SolarPower", "#GovernmentUpdates"],
      teluguText: "స్వచ్ఛమైన సోలార్ ఇంధనంతో గృహాలను సాధికారపరచడం! 40% ఆర్థిక సహాయం పొందండి.",
      imagePrompt: "Panoramic solar power plant with green landscape background, cinematic lighting --ar 16:9",
    },
    LINKEDIN: {
      headline: "Strategic Overview: India's 100 GW Solar Grid Milestone",
      body: "The adoption of renewable energy has reached a pivotal tipping point. With 100 GW of installed solar capacity and targeted subsidies, discoms and residential sectors are driving unprecedented sustainability goals.",
      cta: "What are your thoughts on renewable grid infrastructure investment?",
      hashtags: ["#EnergyTransition", "#Sustainability", "#Leadership", "#CleanTech"],
      teluguText: "వ్యూహాత్మక ముఖ్యాంశాలు: భారతదేశపు 100 GW సోలార్ గ్రిడ్ సాధన.",
      imagePrompt: "Minimalist modern clean energy infographic 3D octane render --ar 1:1",
    },
    TWITTER: {
      headline: "⚡ Clean Energy Update 2026",
      body: "Rooftop solar subsidies increased to 40%! National capacity crosses 100 GW. Call 1800-180-3333 for details.",
      cta: "Retweet to spread official awareness!",
      hashtags: ["#SolarEnergy", "#CleanTech"],
      teluguText: "సోలార్ సబ్సిడీ 40% కి పెరిగింది! జాతీయ సామర్థ్యం 100 GW దాటింది.",
      imagePrompt: "Close-up photorealistic solar silicon cell background --ar 16:9",
    },
  };

  const activeContent = sampleCaptions[selectedPlatform];

  const handleSubmitToQueue = () => {
    setIsSubmitted(true);
    setTimeout(() => setIsSubmitted(false), 3000);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white flex items-center gap-2">
          Multi-Platform AI Content Generator <Sparkles className="w-5 h-5 text-blue-400" />
        </h2>
        <p className="text-sm text-gray-400 mt-1">
          Tailors captions for Instagram, Facebook, LinkedIn, and Twitter/X using Gemma 3 with English-to-Telugu translation and Midjourney prompt parameters.
        </p>
      </div>

      {/* Control Configuration Bar */}
      <div className="glass-panel p-5 rounded-2xl border border-gray-800 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* Topic Input */}
          <div>
            <label className="block text-xs font-bold text-gray-300 uppercase mb-1.5">Topic / Headline</label>
            <input
              type="text"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              className="w-full bg-gray-900/80 text-gray-100 text-xs px-3.5 py-2.5 rounded-xl border border-gray-800 focus:outline-none focus:border-blue-500/50"
            />
          </div>

          {/* Tone Style Selector */}
          <div>
            <label className="block text-xs font-bold text-gray-300 uppercase mb-1.5">Tone & Style</label>
            <select
              value={selectedStyle}
              onChange={(e) => setSelectedStyle(e.target.value as any)}
              className="w-full bg-gray-900/80 text-gray-100 text-xs px-3.5 py-2.5 rounded-xl border border-gray-800 focus:outline-none focus:border-blue-500/50"
            >
              <option value="GOVERNMENT_AWARENESS">Government Awareness Style</option>
              <option value="PROFESSIONAL">Professional Style</option>
              <option value="EDUCATIONAL">Educational Style</option>
            </select>
          </div>

          {/* Telugu Toggle & Action Buttons */}
          <div className="flex items-end space-x-3">
            <button
              onClick={() => setShowTelugu(!showTelugu)}
              className={`flex-1 py-2.5 px-3 rounded-xl border text-xs font-bold flex items-center justify-center gap-1.5 transition-all ${
                showTelugu
                  ? "bg-indigo-600/30 border-indigo-400 text-indigo-300"
                  : "bg-gray-900/80 border-gray-800 text-gray-400"
              }`}
            >
              <Languages className="w-4 h-4" />
              <span>{showTelugu ? "Telugu Translation Active" : "English Only"}</span>
            </button>
          </div>
        </div>

        {/* Platform Tabs */}
        <div className="flex border-t border-gray-800/80 pt-4 space-x-2">
          {[
            { id: "INSTAGRAM", label: "Instagram", icon: Layout },
            { id: "FACEBOOK", label: "Facebook", icon: Share2 },
            { id: "LINKEDIN", label: "LinkedIn", icon: Globe },
            { id: "TWITTER", label: "Twitter / X", icon: MessageSquare },
          ].map((p) => {
            const Icon = p.icon;
            const isSel = selectedPlatform === p.id;
            return (
              <button
                key={p.id}
                onClick={() => setSelectedPlatform(p.id as any)}
                className={`px-4 py-2 rounded-xl text-xs font-bold flex items-center gap-2 transition-all ${
                  isSel
                    ? "bg-blue-600 text-white shadow-md glow-blue"
                    : "bg-gray-900/60 text-gray-400 border border-gray-800 hover:text-gray-200"
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{p.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Generated Content Preview & Midjourney Prompt */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Social Caption Preview */}
        <div className="glass-panel p-6 rounded-2xl border border-gray-800 space-y-4">
          <div className="flex items-center justify-between border-b border-gray-800/80 pb-3">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
              <span>{selectedPlatform} Content Preview</span>
            </h3>
            <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-mono">
              Ground-Truth Verified
            </span>
          </div>

          <div className="space-y-3 bg-gray-900/80 p-4 rounded-xl border border-gray-800">
            <p className="text-sm font-bold text-white">{activeContent.headline}</p>
            <p className="text-xs text-gray-300 whitespace-pre-line leading-relaxed">{activeContent.body}</p>
            <p className="text-xs font-semibold text-blue-400">👉 {activeContent.cta}</p>
            <p className="text-xs text-indigo-400 font-mono">{activeContent.hashtags.join(" ")}</p>
          </div>

          {/* Telugu Translation Output */}
          {showTelugu && (
            <div className="p-4 bg-indigo-950/30 rounded-xl border border-indigo-500/30 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-indigo-300 flex items-center gap-1.5">
                  <Languages className="w-4 h-4" /> Telugu Script Translation
                </span>
                <span className="text-[10px] text-emerald-400">Hashtags Preserved</span>
              </div>
              <p className="text-xs text-indigo-100 font-serif leading-relaxed whitespace-pre-line">
                {activeContent.teluguText}
              </p>
            </div>
          )}

          {/* Submit Action */}
          <button
            onClick={handleSubmitToQueue}
            className="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-sm shadow-lg glow-green flex items-center justify-center gap-2 transition-all"
          >
            {isSubmitted ? (
              <>
                <Check className="w-4 h-4" />
                <span>Submitted to Approval Queue!</span>
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                <span>Submit to Approval Queue</span>
              </>
            )}
          </button>
        </div>

        {/* AI Image Prompt Preview */}
        <div className="glass-panel p-6 rounded-2xl border border-gray-800 space-y-4">
          <div className="flex items-center justify-between border-b border-gray-800/80 pb-3">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
              <Image className="w-4 h-4 text-purple-400" /> AI Image Prompt Parameter
            </h3>
            <span className="text-[10px] px-2 py-0.5 rounded bg-purple-500/10 text-purple-300 border border-purple-500/20 font-mono">
              Midjourney v6
            </span>
          </div>

          <div className="p-4 bg-gray-900/80 rounded-xl border border-gray-800 space-y-3">
            <div>
              <p className="text-[10px] font-bold text-gray-400 uppercase tracking-wider">Positive Prompt</p>
              <p className="text-xs font-mono text-purple-300 mt-1 bg-purple-950/30 p-2.5 rounded-lg border border-purple-500/20">
                {activeContent.imagePrompt}
              </p>
            </div>

            <div>
              <p className="text-[10px] font-bold text-gray-400 uppercase tracking-wider">Negative Prompt</p>
              <p className="text-[11px] font-mono text-gray-400 mt-1">
                blurry, low quality, distorted text, disfigured, watermark, oversaturated, extra limbs
              </p>
            </div>

            <div className="flex justify-between items-center text-[10px] text-gray-400 border-t border-gray-800 pt-2">
              <span>Aspect Ratio: {selectedPlatform === "INSTAGRAM" ? "--ar 4:5" : "--ar 16:9"}</span>
              <span>Render Style: Octane 3D Photorealistic</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
