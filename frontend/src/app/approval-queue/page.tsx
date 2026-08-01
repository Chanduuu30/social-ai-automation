"use client";

import { useState } from "react";
import { CheckCircle2, XCircle, AlertCircle, Clock, ShieldCheck, Languages, Check, X } from "lucide-react";

interface QueueItem {
  id: string;
  topic: string;
  caption: string;
  teluguCaption: string;
  imagePrompt: string;
  platform: string;
  style: string;
  status: "PENDING_APPROVAL" | "APPROVED" | "REJECTED";
  rejectionReason?: string;
}

export default function ApprovalQueuePage() {
  const [items, setItems] = useState<QueueItem[]>([
    {
      id: "post_1",
      topic: "National Clean Energy Scheme 2026",
      caption: "📢 Major Announcement: National Clean Energy Scheme 2026! ☀️🌱\nRooftop solar subsidies increased up to 40%. Call 1800-180-3333.",
      teluguCaption: "ముఖ్యమైన ప్రకటన: జాతీయ స్వచ్ఛ ఇంధన పథకం 2026! 40% సబ్సిడీ సాయం.",
      imagePrompt: "High impact rooftop solar panels --ar 4:5",
      platform: "INSTAGRAM",
      style: "GOVERNMENT_AWARENESS",
      status: "PENDING_APPROVAL",
    },
    {
      id: "post_2",
      topic: "Cyber Crime Helpline 1930",
      caption: "🚨 Financial Fraud Warning: Report unauthorized transactions within 24 hours on 1930 for immediate freeze.",
      teluguCaption: "ఆర్ధిక మోసాల హెచ్చరిక: 24 గంటల్లో 1930 హెల్ప్‌లైన్ నెంబరుకు ఫిర్యాదు చేయండి.",
      imagePrompt: "Digital security lock aesthetic 3D graphic --ar 16:9",
      platform: "FACEBOOK",
      style: "GOVERNMENT_AWARENESS",
      status: "PENDING_APPROVAL",
    },
  ]);

  const [rejectingId, setRejectingId] = useState<string | null>(null);
  const [rejectReason, setRejectReason] = useState("");

  const handleApprove = (id: string) => {
    setItems((prev) =>
      prev.map((item) => (item.id === id ? { ...item, status: "APPROVED" } : item))
    );
  };

  const handleConfirmReject = () => {
    if (!rejectingId) return;
    setItems((prev) =>
      prev.map((item) =>
        item.id === rejectingId
          ? { ...item, status: "REJECTED", rejectionReason: rejectReason || "Fact verification threshold mismatch." }
          : item
      )
    );
    setRejectingId(null);
    setRejectReason("");
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white flex items-center gap-2">
          Human-in-the-Loop Approval Queue <CheckCircle2 className="w-5 h-5 text-amber-400" />
        </h2>
        <p className="text-sm text-gray-400 mt-1">
          Review generated captions, ground-truth facts, and translated content before publishing to live social channels.
        </p>
      </div>

      {/* Queue Items */}
      <div className="space-y-4">
        {items.map((item) => (
          <div
            key={item.id}
            className={`glass-panel p-6 rounded-2xl border transition-all ${
              item.status === "APPROVED"
                ? "border-emerald-500/30 bg-emerald-950/10"
                : item.status === "REJECTED"
                ? "border-rose-500/30 bg-rose-950/10"
                : "border-gray-800"
            }`}
          >
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-3 border-b border-gray-800/80 pb-3 mb-4">
              <div>
                <span className="text-xs font-bold text-blue-400 uppercase tracking-wider">{item.platform}</span>
                <h3 className="text-base font-bold text-white mt-0.5">{item.topic}</h3>
              </div>

              <div className="flex items-center gap-2">
                <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-blue-500/10 text-blue-300 border border-blue-500/20">
                  {item.style}
                </span>

                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold border flex items-center gap-1 ${
                    item.status === "PENDING_APPROVAL"
                      ? "bg-amber-500/10 text-amber-300 border-amber-500/20"
                      : item.status === "APPROVED"
                      ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                      : "bg-rose-500/10 text-rose-400 border-rose-500/20"
                  }`}
                >
                  <Clock className="w-3.5 h-3.5" />
                  <span>{item.status}</span>
                </span>
              </div>
            </div>

            {/* Content & Telugu Preview Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div className="p-4 bg-gray-900/60 rounded-xl border border-gray-800 space-y-2">
                <p className="text-[10px] font-bold text-gray-400 uppercase">English Caption</p>
                <p className="text-xs text-gray-200 leading-relaxed whitespace-pre-line">{item.caption}</p>
              </div>

              <div className="p-4 bg-indigo-950/20 rounded-xl border border-indigo-500/20 space-y-2">
                <p className="text-[10px] font-bold text-indigo-300 uppercase flex items-center gap-1">
                  <Languages className="w-3.5 h-3.5" /> Telugu Translation
                </p>
                <p className="text-xs text-indigo-100 font-serif leading-relaxed whitespace-pre-line">{item.teluguCaption}</p>
              </div>
            </div>

            {/* Rejection Audit Reason if Rejected */}
            {item.status === "REJECTED" && (
              <div className="mb-4 p-3 bg-rose-950/30 border border-rose-500/30 rounded-xl text-xs text-rose-300 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-rose-400 flex-shrink-0" />
                <span>Rejection Reason: {item.rejectionReason}</span>
              </div>
            )}

            {/* Action Buttons if Pending */}
            {item.status === "PENDING_APPROVAL" && (
              <div className="flex items-center justify-end space-x-3 pt-2">
                <button
                  onClick={() => setRejectingId(item.id)}
                  className="px-4 py-2 rounded-xl bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 border border-rose-500/30 text-xs font-bold flex items-center gap-1.5 transition-all"
                >
                  <XCircle className="w-4 h-4" /> Reject Post
                </button>
                <button
                  onClick={() => handleApprove(item.id)}
                  className="px-5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs shadow-md glow-green flex items-center gap-1.5 transition-all"
                >
                  <CheckCircle2 className="w-4 h-4" /> Approve & Queue for Publishing
                </button>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Rejection Modal */}
      {rejectingId && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="glass-panel p-6 rounded-2xl border border-gray-800 max-w-md w-full space-y-4">
            <h3 className="text-lg font-bold text-white">Reject Post Item</h3>
            <p className="text-xs text-gray-400">
              Provide a reason for rejecting this post. The item will be audited in system logs.
            </p>
            <textarea
              rows={3}
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              placeholder="e.g. Unverified helpline number, edit tone style..."
              className="w-full bg-gray-900 text-xs text-gray-200 p-3 rounded-xl border border-gray-800 focus:outline-none focus:border-rose-500/50"
            />
            <div className="flex justify-end space-x-3">
              <button
                onClick={() => setRejectingId(null)}
                className="px-4 py-2 rounded-xl text-xs font-semibold text-gray-400 hover:text-white"
              >
                Cancel
              </button>
              <button
                onClick={handleConfirmReject}
                className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-bold text-xs"
              >
                Confirm Rejection
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
