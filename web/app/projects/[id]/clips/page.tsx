"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Clip {
  id: string;
  hook_title: string | null;
  virality_score: number;
  mood: string | null;
  duration: number;
  status: string;
  download_url: string | null;
  thumbnail_url: string | null;
}

function ScoreBadge({ score }: { score: number }) {
  const variant =
    score >= 80 ? "success" : score >= 60 ? "warning" : "default";
  return <Badge variant={variant}>⚡ {score}</Badge>;
}

function MoodBadge({ mood }: { mood: string }) {
  const emojis: Record<string, string> = {
    energetic: "🔥", calm: "🧘", happy: "😊", dramatic: "🎭",
    funny: "😂", motivational: "💪", educational: "📚",
  };
  return (
    <Badge variant="default">
      {emojis[mood] || "🎬"} {mood}
    </Badge>
  );
}

export default function ClipsPage() {
  const params = useParams();
  const projectId = params?.id as string;
  const [clips, setClips] = useState<Clip[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!projectId) return;
    fetch(`${API}/projects/${projectId}/clips`)
      .then((r) => r.json())
      .then((data) => {
        setClips(Array.isArray(data) ? data : []);
        setLoading(false);
      })
      .catch((e) => {
        setError(String(e));
        setLoading(false);
      });
  }, [projectId]);

  if (loading) {
    return (
      <main className="min-h-screen flex items-center justify-center">
        <div className="text-white/50 text-lg">Loading clips…</div>
      </main>
    );
  }

  if (error) {
    return (
      <main className="min-h-screen flex items-center justify-center p-8">
        <div className="text-center space-y-4">
          <p className="text-red-400">{error}</p>
          <Link href="/dashboard" className="text-brand-400 underline">← Back</Link>
        </div>
      </main>
    );
  }

  if (clips.length === 0) {
    return (
      <main className="min-h-screen flex items-center justify-center p-8">
        <div className="text-center space-y-4">
          <div className="text-5xl">🎬</div>
          <p className="text-white/50">No clips ready yet. Check back in a moment.</p>
          <Link href="/dashboard" className="text-brand-400 underline text-sm">← Back to dashboard</Link>
        </div>
      </main>
    );
  }

  return (
    <main className="min-h-screen p-6 md:p-12">
      <div className="max-w-6xl mx-auto space-y-8">
        {/* Header */}
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-4xl font-display font-bold text-white">
              Your <span className="gradient-text">Clips</span>
            </h1>
            <p className="text-white/50 mt-1">
              {clips.length} clip{clips.length !== 1 ? "s" : ""} generated
            </p>
          </div>
          <Link href="/dashboard">
            <Button variant="outline" size="sm">← New Project</Button>
          </Link>
        </div>

        {/* Clips Grid — 9:16 cards */}
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
          {clips.map((clip, i) => (
            <Card
              key={clip.id}
              className="overflow-hidden group cursor-default hover:scale-[1.02] transition-transform duration-300"
            >
              {/* Thumbnail */}
              <div
                className="relative bg-white/5"
                style={{ aspectRatio: "9/16" }}
              >
                {clip.thumbnail_url ? (
                  <img
                    src={`${API}${clip.thumbnail_url}`}
                    alt={clip.hook_title || `Clip ${i + 1}`}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <span className="text-4xl opacity-30">🎬</span>
                  </div>
                )}
                {/* Score overlay */}
                <div className="absolute top-2 right-2">
                  <ScoreBadge score={clip.virality_score} />
                </div>
                {/* Duration */}
                <div className="absolute bottom-2 left-2 bg-black/60 rounded px-2 py-0.5 text-xs text-white">
                  {clip.duration}s
                </div>
              </div>

              <CardContent className="p-3 space-y-2">
                <p className="text-white text-xs font-semibold leading-snug line-clamp-2">
                  {clip.hook_title || `Clip ${i + 1}`}
                </p>
                {clip.mood && <MoodBadge mood={clip.mood} />}

                {clip.download_url && clip.status === "done" ? (
                  <a
                    href={`${API}${clip.download_url}`}
                    download={`clip_${i + 1}.mp4`}
                    className="block w-full"
                  >
                    <Button size="sm" className="w-full text-xs py-2">
                      ⬇ Download
                    </Button>
                  </a>
                ) : (
                  <div className="text-white/30 text-xs text-center py-2">
                    {clip.status === "rendering" ? "⏳ Rendering…" : clip.status}
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </main>
  );
}
