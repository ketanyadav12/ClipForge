import Link from "next/link";

const features = [
  {
    icon: "🎯",
    title: "Smart Clip Selection",
    desc: "LLM + audio energy + scene detection picks your best moments automatically.",
  },
  {
    icon: "📱",
    title: "9:16 Vertical Reframe",
    desc: "AI face tracking keeps the speaker in frame. Blurred background for non-face content.",
  },
  {
    icon: "✍️",
    title: "Animated Captions",
    desc: "Word-by-word highlighting with 5 TikTok-style presets. Burned in with FFmpeg.",
  },
  {
    icon: "🎵",
    title: "Mood-Matched Music",
    desc: "Background music ducked under speech. SFX at key moments. Fully licensed.",
  },
  {
    icon: "⚡",
    title: "One Click",
    desc: "Paste a link, choose length, click Generate. Clips ready in minutes.",
  },
  {
    icon: "🔒",
    title: "Your Content, Your Rights",
    desc: "We only process content you own or have permission to repurpose.",
  },
];

const steps = [
  { n: "01", title: "Drop your video", desc: "Upload a file or paste a YouTube URL." },
  { n: "02", title: "AI does the work", desc: "Transcription, clip scoring, reframing and captioning -- all automatic." },
  { n: "03", title: "Download & post", desc: "Grab your vertical clips with animated captions and music." },
];

export default function LandingPage() {
  return (
    <main className="min-h-screen flex flex-col">
      {/* Hero */}
      <section className="relative flex flex-col items-center justify-center min-h-screen px-4 text-center overflow-hidden">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-brand-500/20 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-accent-500/20 rounded-full blur-3xl pointer-events-none" />

        <div className="relative z-10 max-w-4xl mx-auto space-y-8">
          <div className="inline-flex items-center gap-2 glass px-4 py-2 rounded-full text-sm text-white/70">
            <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
            AI-Powered Video Clip Generator
          </div>

          <h1 className="text-5xl md:text-7xl font-display font-bold tracking-tight leading-none">
            <span className="gradient-text">Turn Hours</span>
            <br />
            <span className="text-white">Into Viral</span>
            <br />
            <span className="gradient-text">Seconds</span>
          </h1>

          <p className="text-lg md:text-xl text-white/60 max-w-2xl mx-auto leading-relaxed">
            Paste a YouTube link or upload a video. ClipForge&apos;s AI finds the best moments,
            reframes to vertical, adds animated captions, background music and sound effects
            &mdash; automatically.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4">
            <Link
              href="/dashboard"
              className="px-8 py-4 rounded-xl font-semibold text-white text-lg relative overflow-hidden"
              style={{ background: "linear-gradient(135deg, #0ea5e9, #8b5cf6)" }}
            >
              Start Creating Free
            </Link>
            <a
              href="http://localhost:8000/health"
              target="_blank"
              rel="noopener noreferrer"
              className="px-8 py-4 rounded-xl font-semibold text-white/80 text-lg glass glass-hover"
            >
              API Health Check &rarr;
            </a>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-24 px-4">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl md:text-4xl font-bold text-center text-white mb-16">
            Everything you need to go <span className="gradient-text">viral</span>
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {features.map((f) => (
              <div key={f.title} className="glass p-6 rounded-2xl space-y-3 glass-hover">
                <div className="text-3xl">{f.icon}</div>
                <h3 className="text-white font-semibold text-lg">{f.title}</h3>
                <p className="text-white/60 text-sm leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-24 px-4 border-t border-white/5">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-3xl md:text-4xl font-bold text-center text-white mb-16">
            How it works
          </h2>
          <div className="flex flex-col md:flex-row gap-8 justify-center">
            {steps.map((s) => (
              <div key={s.n} className="flex-1 glass p-8 rounded-2xl text-center space-y-3">
                <div className="text-5xl font-display gradient-text">{s.n}</div>
                <h3 className="text-white font-bold text-xl">{s.title}</h3>
                <p className="text-white/60 text-sm">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/10 py-8 px-4 mt-auto">
        <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4 text-white/40 text-sm">
          <p>&copy; 2024 ClipForge. All rights reserved.</p>
          <p>
            &nbsp;YouTube downloads are for content you own or have permission to repurpose.{" "}
            <a
              href="https://www.youtube.com/t/terms"
              className="underline"
              target="_blank"
              rel="noopener noreferrer"
            >
              YouTube ToS
            </a>
          </p>
        </div>
      </footer>
    </main>
  );
}
