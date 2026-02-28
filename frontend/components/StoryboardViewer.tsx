"use client";

import { useRef, ChangeEvent } from "react";

interface Scene {
  scene_number: number;
  start_time: number;
  end_time: number;
  type: string;
  caption_text?: string | null;
  caption_style?: string | null;
  asset_description?: string | null;
  source: string;
  transition?: string | null;
}

interface NarrationSegment {
  segment_id: number;
  text: string;
  start_time: number;
  end_time: number;
  style?: string;
}

interface StoryboardViewerProps {
  storyboard: {
    title: string;
    template_id?: string | null;
    duration_target: number;
    scenes: Scene[];
    narration_segments?: NarrationSegment[];
  };
  isEditable?: boolean;
  sceneFiles?: Record<number, File>;
  onSceneFileChange?: (sceneNumber: number, file: File) => void;
}

const SCENE_TYPE_CONFIG: Record<string, { label: string; bg: string; text: string; border: string }> = {
  title_card: { label: "TITLE", bg: "bg-purple-500/20", text: "text-purple-300", border: "bg-purple-500/5 border-purple-500/20" },
  image_scene: { label: "IMAGE", bg: "bg-green-500/20", text: "text-green-300", border: "bg-green-500/5 border-green-500/20" },
  raw_footage: { label: "RAW", bg: "bg-cyan-500/20", text: "text-cyan-300", border: "bg-cyan-500/5 border-cyan-500/20" },
};

export default function StoryboardViewer({
  storyboard,
  isEditable = false,
  sceneFiles = {},
  onSceneFileChange,
}: StoryboardViewerProps) {
  return (
    <div className="animate-fade-in space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium text-accent-light">
          {storyboard.title}
        </h3>
        <div className="flex items-center gap-2">
          {storyboard.template_id && (
            <span className="text-xs px-2 py-0.5 rounded bg-accent/10 text-accent-light capitalize">
              {storyboard.template_id.replace(/_/g, " ")}
            </span>
          )}
          <span className="text-xs text-foreground/40">
            {storyboard.duration_target}s target
          </span>
        </div>
      </div>

      {/* Scenes */}
      <div className="space-y-2">
        {storyboard.scenes.map((scene) => {
          const config = SCENE_TYPE_CONFIG[scene.type] || SCENE_TYPE_CONFIG.title_card;
          const uploadedFile = sceneFiles[scene.scene_number];

          return (
            <div
              key={scene.scene_number}
              className={`p-3 rounded-lg border text-sm ${config.border}`}
            >
              <div className="flex items-center gap-2 mb-1">
                <span
                  className={`px-1.5 py-0.5 rounded text-xs font-medium ${config.bg} ${config.text}`}
                >
                  {config.label}
                </span>
                <span className="text-foreground/40 text-xs">
                  {scene.start_time.toFixed(1)}s - {scene.end_time.toFixed(1)}s
                </span>
                {scene.transition === "crossfade" && (
                  <span className="text-foreground/30 text-xs italic">fade</span>
                )}
              </div>

              {scene.caption_text && (
                <p className="font-bold text-sm mt-1.5 bg-white/5 px-2 py-1 rounded inline-block">
                  {scene.caption_text}
                </p>
              )}

              {/* Upload slot for image_scene when editable */}
              {isEditable && scene.type === "image_scene" && (
                <SceneUploadSlot
                  sceneNumber={scene.scene_number}
                  description={scene.asset_description || "Upload an image for this scene"}
                  uploadedFile={uploadedFile}
                  onFileChange={onSceneFileChange}
                />
              )}

              {/* Show asset description in read-only mode */}
              {!isEditable && scene.asset_description && (
                <p className="text-foreground/40 text-xs mt-1">
                  Needs: {scene.asset_description}
                </p>
              )}
            </div>
          );
        })}
      </div>

      {/* Narration segments */}
      {storyboard.narration_segments && storyboard.narration_segments.length > 0 && (
        <div className="mt-4 pt-3 border-t border-border">
          <p className="text-xs font-medium text-foreground/50 mb-2">NARRATION</p>
          <div className="space-y-2">
            {storyboard.narration_segments.map((seg) => (
              <div
                key={seg.segment_id}
                className="p-2.5 rounded-lg bg-orange-500/5 border border-orange-500/15 text-sm"
              >
                <div className="flex items-center gap-2 mb-1">
                  <span className="px-1.5 py-0.5 rounded text-xs font-medium bg-orange-500/20 text-orange-300">
                    VO {seg.segment_id}
                  </span>
                  <span className="text-foreground/40 text-xs">
                    {seg.start_time.toFixed(1)}s - {seg.end_time.toFixed(1)}s
                  </span>
                </div>
                <p className="text-foreground/70 italic text-xs">
                  &ldquo;{seg.text}&rdquo;
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}


function SceneUploadSlot({
  sceneNumber,
  description,
  uploadedFile,
  onFileChange,
}: {
  sceneNumber: number;
  description: string;
  uploadedFile?: File;
  onFileChange?: (sceneNumber: number, file: File) => void;
}) {
  const inputRef = useRef<HTMLInputElement>(null);

  const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && onFileChange) {
      onFileChange(sceneNumber, file);
    }
  };

  return (
    <div className="mt-2">
      <p className="text-xs text-green-300/70 mb-1.5">{description}</p>
      {uploadedFile ? (
        <div className="flex items-center gap-2 p-2 bg-green-500/10 border border-green-500/20 rounded-lg">
          <div className="w-10 h-10 rounded overflow-hidden bg-black/20 shrink-0">
            <img
              src={URL.createObjectURL(uploadedFile)}
              alt={`Scene ${sceneNumber}`}
              className="w-full h-full object-cover"
            />
          </div>
          <span className="text-xs text-foreground/60 truncate">{uploadedFile.name}</span>
          <button
            onClick={() => inputRef.current?.click()}
            className="text-xs text-accent-light hover:text-accent shrink-0 ml-auto"
          >
            Replace
          </button>
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            onChange={handleChange}
            className="hidden"
          />
        </div>
      ) : (
        <button
          onClick={() => inputRef.current?.click()}
          className="w-full p-3 border border-dashed border-green-500/30 hover:border-green-500/50
            rounded-lg text-xs text-foreground/40 hover:text-foreground/60 transition-colors text-center"
        >
          Click to upload image
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            onChange={handleChange}
            className="hidden"
          />
        </button>
      )}
    </div>
  );
}
