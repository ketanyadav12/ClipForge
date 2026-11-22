"use client";

import { useEffect, useState } from "react";
import { useRouter, useParams } from "next/navigation";
import { Progress } from "@/components/ui/progress";
import { useSSE } from "@/hooks/useSSE";

const STAGES = [
  { key: "ingest",     label: "Downloading",         icon: "⬇️" },
  { key: "transcribe", label: "Transcribing",         icon: "🎙️" },
  { key: "select",     label: "Finding best moments", icon: "✨" },
  { key: "reframe",    label: "Reframing to vertical",icon: "📱" },
  { key: "caption",    label: "Adding captions",      icon: "✍️" },
  { key: "export",     label: "Exporting clips",      icon: "🎬" },
  { key: "done",       label: "Complete!",            icon: "🎉" },
];

function stageIndex(stage: string) {
  return STAGES.findIndex((s) => s.key === stage);
}

export default function ProcessingPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params?.id as string;
  const { event } = useSSE(projectId);
  const [localProgress, setLocalProgress] = useState(0);

  useEffect(() => {
    if (!event) return;
    setLocalProgress(event.progress);
    if (event.done && !event.error) {
      setTimeout(() => router.push(`/projects/${projectId}/clips`), 1200);
    }
  }, [event, projectId, router]);

  const currentStage = event?.stage || "ingest";
  const currentIdx = stageIndex(currentStage);
  const isError = !!event?.error;
  const isDone = event?.done && !isError;

  return (
    <main className="min-h-screen flex items-center justify-center p-6">
      <div className="max-w-lg w-full space-y-10">
        {/* Title */}
        <div className="text-center">
          <h1 className="text-3xl font-display font-bold text-white mb-2">
            {isDone ? "Clips Ready! 🎉" : isError ? "Something went wrong" : "Processing…"}
          </h1>
          <p className="text-white/50 text-sm">
            {isError
              ? event?.error
              : event?.message || "Starting up…"}
          </p>
          {event?.clip_count != null && !isError && (
            <p className="text-brand-400 font-semibold mt-1">
              {event.clip_count} clip{event.clip_count !== 1 ? "s" : ""} selected
            </p>
          )}
        </div>

        {/* Progress bar */}
        <div className="space-y-2">
          <Progress value={localProgress} />
          <div className="flex justify-between text-xs text-white/30">
            <span>{localProgress}%</span>
            <span>{isDone ? "Done" : isError ? "Error" : "Processing"}</span>
          </div>
        </div>

        {/* Stage tracker */}
        <div className="glass rounded-2xl p-6 space-y-3">
          {STAGES.filter((s) => s.key !== "done").map((stage, i) => {
            const done = i < currentIdx || isDone;
            const active = stage.key === currentStage && !isDone && !isError;
            return (
              <div
                key={stage.key}
                className={`flex items-center gap-4 p-3 rounded-xl transition-all duration-300 ${
                  active ? "bg-white/10" : "bg-transparent"
                }`}
              >
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center text-sm flex-shrink-0 ${
                    done
                      ? "bg-green-500/20 text-green-400"
                      : active
                      ? "bg-brand-500/20 text-brand-400"
                      : "bg-white/5 text-white/20"
                  }`}
                >
                  {done ? "✓" : stage.icon}
                </div>
                <span
                  className={`text-sm font-medium ${
                    done
                      ? "text-green-400"
                      : active
                      ? "text-white"
                      : "text-white/30"
                  }`}
                >
                  {stage.label}
                </span>
                {active && (
                  <div className="ml-auto flex gap-1">
                    {[0, 1, 2].map((d) => (
                      <div
                        key={d}
                        className="w-1.5 h-1.5 rounded-full bg-brand-400 animate-bounce"
                        style={{ animationDelay: `${d * 0.15}s` }}
                      />
                    ))}
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {isError && (
          <div className="text-center">
            <a
              href="/dashboard"
              className="text-brand-400 underline text-sm hover:text-brand-300"
            >
              ← Back to dashboard
            </a>
          </div>
        )}

        {isDone && (
          <div className="text-center">
            <p className="text-white/50 text-sm">Redirecting to your clips…</p>
          </div>
        )}
      </div>
    </main>
  );
}
