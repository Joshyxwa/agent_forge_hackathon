"use client";

import { useEffect, useState, use } from "react";
import { useRouter } from "next/navigation";
import VideoPlayer from "@/components/VideoPlayer";
import { getStatus } from "@/lib/api";

export default function DownloadPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id: projectId } = use(params);
  const router = useRouter();
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [projectName, setProjectName] = useState("Your Video");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getStatus(projectId)
      .then((s) => {
        setVideoUrl(s.final_video_url);
        setProjectName(s.name);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [projectId]);

  if (loading) {
    return (
      <main className="min-h-screen flex items-center justify-center">
        <div className="flex items-center gap-3">
          <div className="w-5 h-5 border-2 border-accent border-t-transparent rounded-full animate-spin" />
          <span className="text-foreground/50">Loading...</span>
        </div>
      </main>
    );
  }

  if (!videoUrl) {
    return (
      <main className="min-h-screen flex flex-col items-center justify-center gap-4">
        <p className="text-foreground/50">Video not ready yet.</p>
        <button
          onClick={() => router.push(`/project/${projectId}`)}
          className="px-6 py-2 bg-surface border border-border rounded-xl hover:border-accent/50 transition-colors"
        >
          Back to Studio
        </button>
      </main>
    );
  }

  return (
    <main className="min-h-screen flex flex-col items-center justify-center px-6 py-12 gap-8">
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold">{projectName}</h1>
        <p className="text-foreground/50">
          Your AI-directed video is ready
        </p>
      </div>

      <VideoPlayer src={videoUrl} title={projectName} />

      <div className="flex gap-4">
        <a
          href={videoUrl}
          download
          className="px-8 py-3 bg-accent hover:bg-accent/80 rounded-xl font-medium transition-colors"
        >
          Download MP4
        </a>
        <button
          onClick={() => {
            navigator.clipboard.writeText(videoUrl);
          }}
          className="px-6 py-3 bg-surface border border-border hover:border-accent/50 rounded-xl transition-colors"
        >
          Copy Link
        </button>
      </div>

      <button
        onClick={() => router.push("/")}
        className="text-foreground/40 hover:text-foreground/70 text-sm transition-colors"
      >
        Start New Project
      </button>
    </main>
  );
}
