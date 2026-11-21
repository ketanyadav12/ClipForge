import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ClipForge -- Turn Long Videos Into Viral Clips",
  description:
    "AI-powered tool that transforms long-form videos into short vertical clips with animated subtitles, music, and sound effects.",
  keywords: ["video clips", "AI", "vertical video", "subtitles", "TikTok", "Reels"],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="font-sans">{children}</body>
    </html>
  );
}
