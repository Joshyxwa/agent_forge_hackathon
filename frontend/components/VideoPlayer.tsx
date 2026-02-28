"use client";

interface VideoPlayerProps {
  src: string;
  title?: string;
}

export default function VideoPlayer({ src, title }: VideoPlayerProps) {
  return (
    <div className="w-full max-w-4xl mx-auto">
      <video
        src={src}
        controls
        className="w-full rounded-2xl border border-border bg-black"
        title={title}
      >
        Your browser does not support the video tag.
      </video>
    </div>
  );
}
