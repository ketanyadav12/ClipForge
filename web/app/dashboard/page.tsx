"use client";

import { useState, useCallback, useRef } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const CLIP_LENGTHS = [
  { value: "30", label: "30s" },
  { value: "40", label: "40s" },
  { value: "60", label: "60s" },
  { value: "auto", label: "Auto" },
] as const;

export default function DashboardPage() {
  const router = useRouter();
  const fileRef = useRef<HTMLInputElement>(null);

  const [mode, setMode] = useState<"youtube" | "upload">("youtube");
  const [youtubeUrl, setYoutubeUrl] = useState("");
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [clipLength, setClipLength] = useState("auto");
  const [rightsOk, setRightsOk] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const f = e.dataTransfer.files[0];
    if (f && f.type.startsWith("video/")) {
      setUploadedFile(f);
      setMode("upload");
    }
  }, []);

  const handleSubmit = async () => {
    setError(null);
    if (!rightsOk) {
      setError("Please confirm you own this content or have permission to repurpose it.");
      return;
    }
    if (mode === "youtube" && !youtubeUrl.trim()) {
      setError("Please enter a YouTube URL.");
      return;
    }
    if (mode === "upload" && !uploadedFile) {
      setError("Please select a video file.");
      return;
    }

    setLoading(true);
    try {
      const form = new FormData();
      form.append("source_type", mode);
      form.append("clip_length", clipLength);
      form.append("rights_acknowledged", "true");
      if (mode === "youtube") form.append("source_url", youtubeUrl.trim());
      if (mode === "upload" && uploadedFile) form.append("file", uploadedFile);

      const res = await fetch(`${API}/projects`, { method: "POST", body: form });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || "Failed to create project");
      }
      const data = await res.json();
      router.push(`/projects/${data.id}`);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen p-6 md:p-12">
      <div className="max-w-2xl mx-auto space-y-8">
        {/* Header */}
        <div>
          <h1 className="text-4xl font-display font-bold text-white">
            Create <span className="gradient-text">Clips</span>
          </h1>
          <p className="text-white/50 mt-2">
            Paste a YouTube link or upload a video — AI does the rest.
          </p>
        </div>

        {/* Input Card */}
        <Card>
          <CardContent className="space-y-6 pt-6">
            {/* Mode Toggle */}
            <div className="flex gap-2 p-1 bg-white/5 rounded-xl">
              {(["youtube", "upload"] as const).map((m) => (
                <button
                  key={m}
                  onClick={() => setMode(m)}
                  className={`flex-1 py-2 rounded-lg text-sm font-semibold transition-all ${
                    mode === m
                      ? "bg-white/10 text-white"
                      : "text-white/40 hover:text-white/70"
                  }`}
                >
                  {m === "youtube" ? "🔗 YouTube URL" : "📁 Upload File"}
                </button>
              ))}
            </div>

            {/* YouTube Input */}
            {mode === "youtube" && (
              <div>
                <Input
                  type="url"
                  placeholder="https://youtube.com/watch?v=..."
                  value={youtubeUrl}
                  onChange={(e) => setYoutubeUrl(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
                />
                <p className="text-white/30 text-xs mt-2">
                  Only use videos you own or have permission to repurpose.
                </p>
              </div>
            )}

            {/* File Upload */}
            {mode === "upload" && (
              <div
                onDrop={handleDrop}
                onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
                onDragLeave={() => setDragging(false)}
                onClick={() => fileRef.current?.click()}
                className={`border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition-all ${
                  dragging
                    ? "border-brand-500 bg-brand-500/10"
                    : "border-white/20 hover:border-white/40 hover:bg-white/5"
                }`}
              >
                <input
                  ref={fileRef}
                  type="file"
                  accept="video/*"
                  className="hidden"
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    if (f) setUploadedFile(f);
                  }}
                />
                {uploadedFile ? (
                  <div>
                    <div className="text-3xl mb-2">🎬</div>
                    <p className="text-white font-semibold">{uploadedFile.name}</p>
                    <p className="text-white/40 text-sm">
                      {(uploadedFile.size / 1024 / 1024).toFixed(1)} MB
                    </p>
                  </div>
                ) : (
                  <div>
                    <div className="text-4xl mb-3">📂</div>
                    <p className="text-white/60">
                      Drag & drop a video or <span className="text-brand-400">browse</span>
                    </p>
                    <p className="text-white/30 text-sm mt-1">MP4, MOV, AVI — max 500 MB</p>
                  </div>
                )}
              </div>
            )}

            {/* Clip Length */}
            <div>
              <label className="text-white/60 text-sm font-medium block mb-3">
                Clip Length
              </label>
              <div className="grid grid-cols-4 gap-2">
                {CLIP_LENGTHS.map(({ value, label }) => (
                  <button
                    key={value}
                    onClick={() => setClipLength(value)}
                    className={`py-2.5 rounded-xl text-sm font-semibold transition-all ${
                      clipLength === value
                        ? "text-white scale-105"
                        : "text-white/50 hover:text-white/80 glass"
                    }`}
                    style={
                      clipLength === value
                        ? { background: "linear-gradient(135deg, #0ea5e9, #8b5cf6)" }
                        : {}
                    }
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>

            {/* Rights Checkbox */}
            <div
              onClick={() => setRightsOk(!rightsOk)}
              className="flex items-start gap-3 cursor-pointer group"
            >
              <div
                className={`w-5 h-5 rounded flex-shrink-0 mt-0.5 border-2 flex items-center justify-center transition-all ${
                  rightsOk
                    ? "border-brand-500 bg-brand-500"
                    : "border-white/30 group-hover:border-white/60"
                }`}
              >
                {rightsOk && (
                  <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" />
                  </svg>
                )}
              </div>
              <span className="text-white/50 text-sm leading-relaxed">
                I confirm that I own this content or have explicit permission to repurpose it.
                I understand that downloading YouTube videos may violate{" "}
                <a
                  href="https://www.youtube.com/t/terms"
                  target="_blank"
                  rel="noopener noreferrer"
                  onClick={(e) => e.stopPropagation()}
                  className="underline text-white/70 hover:text-white"
                >
                  YouTube&apos;s Terms of Service
                </a>
                .
              </span>
            </div>

            {/* Error */}
            {error && (
              <div className="bg-red-500/10 border border-red-500/30 rounded-xl px-4 py-3 text-red-400 text-sm">
                {error}
              </div>
            )}

            {/* Submit */}
            <Button
              size="lg"
              className="w-full"
              loading={loading}
              disabled={!rightsOk}
              onClick={handleSubmit}
            >
              {loading ? "Starting..." : "⚡ Generate Clips"}
            </Button>
          </CardContent>
        </Card>

        {/* Quick links */}
        <p className="text-white/30 text-sm text-center">
          <a href="http://localhost:8000/docs" target="_blank" rel="noopener noreferrer" className="underline hover:text-white/60">
            API Docs
          </a>
          {" · "}
          <a href="http://localhost:8000/health" target="_blank" rel="noopener noreferrer" className="underline hover:text-white/60">
            Health
          </a>
        </p>
      </div>
    </main>
  );
}
