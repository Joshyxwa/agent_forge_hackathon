"use client";

const STAGES = [
  { key: "transcribing", label: "Analyze", icon: "\uD83C\uDFA4" },
  { key: "storyboarding", label: "Storyboard", icon: "\uD83C\uDFAC" },
  { key: "awaiting_assets", label: "Assets", icon: "\uD83D\uDDBC\uFE0F" },
  { key: "generating_assets", label: "Voiceover", icon: "\u2728" },
  { key: "stitching", label: "Stitch", icon: "\uD83C\uDFAC" },
  { key: "completed", label: "Done", icon: "\u2705" },
] as const;

interface ProgressTimelineProps {
  currentStatus: string;
  progress: number;
}

export default function ProgressTimeline({
  currentStatus,
  progress,
}: ProgressTimelineProps) {
  const currentIndex = STAGES.findIndex((s) => s.key === currentStatus);

  return (
    <div className="w-full">
      {/* Progress bar */}
      <div className="h-1.5 bg-surface rounded-full overflow-hidden mb-6">
        <div
          className="h-full bg-gradient-to-r from-accent to-accent-light rounded-full transition-all duration-700 ease-out"
          style={{ width: `${Math.max(progress, 0)}%` }}
        />
      </div>

      {/* Stage indicators */}
      <div className="flex justify-between">
        {STAGES.map((stage, i) => {
          const isActive = stage.key === currentStatus;
          const isDone = currentIndex > i || currentStatus === "completed";

          return (
            <div key={stage.key} className="flex flex-col items-center gap-1.5">
              <div
                className={`
                  w-10 h-10 rounded-full flex items-center justify-center text-lg
                  transition-all duration-300
                  ${isDone
                    ? "bg-accent/20 ring-2 ring-accent"
                    : isActive
                    ? "bg-accent/30 ring-2 ring-accent-light animate-pulse"
                    : "bg-surface ring-1 ring-border"
                  }
                `}
              >
                {stage.icon}
              </div>
              <span
                className={`text-xs ${
                  isActive
                    ? "text-accent-light font-medium"
                    : isDone
                    ? "text-foreground/70"
                    : "text-foreground/30"
                }`}
              >
                {stage.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
