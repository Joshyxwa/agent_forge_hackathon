"use client";

import { useEffect, useState, useRef, use } from "react";
import { useRouter } from "next/navigation";
import ProgressTimeline from "@/components/ProgressTimeline";
import ChatMessage from "@/components/ChatMessage";
import StoryboardViewer from "@/components/StoryboardViewer";
import { connectWebSocket, getStatus, getStoryboard, uploadSceneAssets } from "@/lib/api";

interface Message {
  id: number;
  text: string;
  type: "info" | "success" | "error";
  timestamp: string;
}

export default function ProjectPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id: projectId } = use(params);
  const router = useRouter();
  const [status, setStatus] = useState("pending");
  const [progress, setProgress] = useState(0);
  const [messages, setMessages] = useState<Message[]>([]);
  const [storyboard, setStoryboard] = useState<any>(null);
  const [finalVideoUrl, setFinalVideoUrl] = useState<string | null>(null);
  const [sceneFiles, setSceneFiles] = useState<Record<number, File>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const msgIdRef = useRef(0);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const isAwaitingAssets = status === "awaiting_assets";

  const addMessage = (text: string, type: Message["type"] = "info") => {
    msgIdRef.current += 1;
    const msg: Message = {
      id: msgIdRef.current,
      text,
      type,
      timestamp: new Date().toLocaleTimeString(),
    };
    setMessages((prev) => [...prev, msg]);
  };

  const handleSceneFileChange = (sceneNumber: number, file: File) => {
    setSceneFiles((prev) => ({ ...prev, [sceneNumber]: file }));
  };

  const handleSubmitAssets = async () => {
    if (Object.keys(sceneFiles).length === 0) return;
    setIsSubmitting(true);
    try {
      await uploadSceneAssets(projectId, sceneFiles);
      addMessage("Assets uploaded! Generating your video...", "success");
    } catch (err) {
      addMessage(
        err instanceof Error ? err.message : "Failed to upload assets",
        "error"
      );
      setIsSubmitting(false);
    }
  };

  useEffect(() => {
    const ws = connectWebSocket(projectId, (data) => {
      setStatus(data.status);
      setProgress(data.progress);

      if (data.message) {
        const type =
          data.status === "completed"
            ? "success"
            : data.status === "failed"
            ? "error"
            : "info";
        addMessage(data.message, type);
      }

      // Fetch storyboard when it becomes available
      if (
        (data.status === "awaiting_assets") ||
        (data.status === "storyboarding" && data.progress >= 33)
      ) {
        getStoryboard(projectId).then((sb) => {
          if (sb) setStoryboard(sb);
        });
      }

      if (data.status === "completed") {
        getStatus(projectId).then((s) => {
          if (s.final_video_url) setFinalVideoUrl(s.final_video_url);
        });
      }
    });

    // Poll as fallback
    const pollInterval = setInterval(async () => {
      try {
        const s = await getStatus(projectId);
        setStatus(s.status);
        setProgress(s.progress);
        if (s.final_video_url) setFinalVideoUrl(s.final_video_url);

        // Fetch storyboard if awaiting assets and we don't have it yet
        if (s.status === "awaiting_assets" && !storyboard) {
          const sb = await getStoryboard(projectId);
          if (sb) setStoryboard(sb);
        }

        if (s.status === "completed" || s.status === "failed") {
          clearInterval(pollInterval);
        }
      } catch {
        // ignore
      }
    }, 5000);

    addMessage("Starting your AI Creative Director session...");

    return () => {
      ws.close();
      clearInterval(pollInterval);
    };
  }, [projectId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Count required image scenes
  const imageScenes = storyboard?.scenes?.filter(
    (s: any) => s.type === "image_scene"
  ) || [];
  const uploadedCount = Object.keys(sceneFiles).length;
  const requiredCount = imageScenes.length;

  return (
    <main className="min-h-screen flex flex-col max-w-3xl mx-auto px-6 py-8">
      {/* Header */}
      <div className="mb-8">
        <button
          onClick={() => router.push("/")}
          className="text-foreground/40 hover:text-foreground/70 text-sm mb-4 transition-colors"
        >
          &larr; New Project
        </button>
        <h1 className="text-2xl font-bold">Director&apos;s Studio</h1>
        <p className="text-foreground/50 text-sm mt-1">
          {isAwaitingAssets
            ? "Upload images for each scene to continue"
            : "Your AI is crafting your video"}
        </p>
      </div>

      {/* Progress */}
      <ProgressTimeline currentStatus={status} progress={progress} />

      {/* Chat messages */}
      <div className="flex-1 mt-8 space-y-3 overflow-y-auto">
        {messages.map((msg) => (
          <ChatMessage
            key={msg.id}
            message={msg.text}
            type={msg.type}
            timestamp={msg.timestamp}
          />
        ))}

        {/* Storyboard with upload slots when awaiting assets */}
        {storyboard && (
          <div className="p-4 rounded-xl bg-surface border border-accent/20">
            <div className="flex items-center justify-between mb-3">
              <p className="text-xs text-accent-light font-medium">
                STORYBOARD
              </p>
              {isAwaitingAssets && (
                <p className="text-xs text-foreground/40">
                  {uploadedCount}/{requiredCount} images uploaded
                </p>
              )}
            </div>
            <StoryboardViewer
              storyboard={storyboard}
              isEditable={isAwaitingAssets}
              sceneFiles={sceneFiles}
              onSceneFileChange={handleSceneFileChange}
            />
          </div>
        )}

        {/* Generate button when awaiting assets */}
        {isAwaitingAssets && storyboard && (
          <div className="animate-fade-in p-4 rounded-xl bg-accent/10 border border-accent/20 text-center space-y-3">
            <p className="text-sm text-foreground/70">
              {uploadedCount === 0
                ? "Upload images for each scene above to continue"
                : `${uploadedCount} of ${requiredCount} images ready`}
            </p>
            <button
              onClick={handleSubmitAssets}
              disabled={uploadedCount === 0 || isSubmitting}
              className="px-8 py-3 bg-accent hover:bg-accent/80 disabled:opacity-30
                rounded-xl font-medium transition-colors"
            >
              {isSubmitting ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Uploading...
                </span>
              ) : (
                "Generate Video"
              )}
            </button>
          </div>
        )}

        {/* Completion CTA */}
        {finalVideoUrl && (
          <div className="animate-fade-in p-6 rounded-xl bg-gradient-to-br from-accent/10 to-purple-500/10 border border-accent/30 text-center space-y-4">
            <p className="text-lg font-medium">Your video is ready!</p>
            <button
              onClick={() => router.push(`/project/${projectId}/download`)}
              className="px-8 py-3 bg-accent hover:bg-accent/80 rounded-xl font-medium transition-colors"
            >
              View & Download
            </button>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>
    </main>
  );
}
