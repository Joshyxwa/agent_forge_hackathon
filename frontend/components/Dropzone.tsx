"use client";

import { useState, useRef, DragEvent, ChangeEvent } from "react";

interface DropzoneProps {
  onFileSelect: (file: File) => void;
  onUrlSubmit: (url: string) => void;
  isUploading: boolean;
}

export default function Dropzone({
  onFileSelect,
  onUrlSubmit,
  isUploading,
}: DropzoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [urlInput, setUrlInput] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = (e: DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file && file.type.startsWith("video/")) {
      setSelectedFile(file);
      onFileSelect(file);
    }
  };

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      onFileSelect(file);
    }
  };

  const handleUrlSubmit = () => {
    if (urlInput.trim()) {
      onUrlSubmit(urlInput.trim());
    }
  };

  return (
    <div className="w-full max-w-2xl mx-auto space-y-6">
      {/* Drop area */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => !isUploading && fileInputRef.current?.click()}
        className={`
          relative border-2 border-dashed rounded-2xl p-16 text-center cursor-pointer
          transition-all duration-300
          ${isDragging
            ? "border-accent-light bg-accent/10 scale-[1.02]"
            : "border-border hover:border-accent/50 hover:bg-surface-light"
          }
          ${isUploading ? "opacity-50 pointer-events-none" : ""}
        `}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept="video/mp4,video/quicktime,video/webm,video/mov"
          onChange={handleFileChange}
          className="hidden"
        />

        <div className="space-y-4">
          <div className="text-5xl">
            {selectedFile ? "\u2705" : "\uD83C\uDFA5"}
          </div>
          {selectedFile ? (
            <div>
              <p className="text-lg font-medium">{selectedFile.name}</p>
              <p className="text-sm text-foreground/50">
                {(selectedFile.size / (1024 * 1024)).toFixed(1)} MB
              </p>
            </div>
          ) : (
            <div>
              <p className="text-lg font-medium">
                Drop your raw video here
              </p>
              <p className="text-sm text-foreground/50 mt-1">
                MP4, MOV, or WebM up to 100MB
              </p>
            </div>
          )}
        </div>

        {isUploading && (
          <div className="absolute inset-0 flex items-center justify-center bg-background/80 rounded-2xl">
            <div className="flex items-center gap-3">
              <div className="w-5 h-5 border-2 border-accent border-t-transparent rounded-full animate-spin" />
              <span className="text-accent-light">Processing...</span>
            </div>
          </div>
        )}
      </div>

      {/* Divider */}
      <div className="flex items-center gap-4">
        <div className="flex-1 h-px bg-border" />
        <span className="text-foreground/40 text-sm">or paste a URL</span>
        <div className="flex-1 h-px bg-border" />
      </div>

      {/* URL input */}
      <div className="flex gap-3">
        <input
          type="url"
          value={urlInput}
          onChange={(e) => setUrlInput(e.target.value)}
          placeholder="https://example.com or video URL..."
          disabled={isUploading}
          className="flex-1 bg-surface border border-border rounded-xl px-4 py-3 text-foreground
            placeholder:text-foreground/30 focus:outline-none focus:border-accent/50
            disabled:opacity-50"
          onKeyDown={(e) => e.key === "Enter" && handleUrlSubmit()}
        />
        <button
          onClick={handleUrlSubmit}
          disabled={isUploading || !urlInput.trim()}
          className="px-6 py-3 bg-accent hover:bg-accent/80 disabled:opacity-30
            rounded-xl font-medium transition-colors"
        >
          Go
        </button>
      </div>
    </div>
  );
}
