"use client";

interface ChatMessageProps {
  message: string;
  type?: "info" | "success" | "error";
  timestamp?: string;
}

export default function ChatMessage({
  message,
  type = "info",
  timestamp,
}: ChatMessageProps) {
  const borderColor =
    type === "success"
      ? "border-green-500/30"
      : type === "error"
      ? "border-red-500/30"
      : "border-accent/30";

  const iconColor =
    type === "success"
      ? "text-green-400"
      : type === "error"
      ? "text-red-400"
      : "text-accent-light";

  return (
    <div className={`animate-fade-in flex gap-3 p-4 rounded-xl bg-surface border ${borderColor}`}>
      <div className={`mt-0.5 ${iconColor}`}>
        {type === "success" ? "\u2705" : type === "error" ? "\u274C" : "\uD83E\uDD16"}
      </div>
      <div className="flex-1">
        <p className="text-sm text-foreground/90 leading-relaxed">{message}</p>
        {timestamp && (
          <p className="text-xs text-foreground/30 mt-1">{timestamp}</p>
        )}
      </div>
    </div>
  );
}
