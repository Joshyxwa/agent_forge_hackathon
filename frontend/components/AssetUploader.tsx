"use client";

import { useRef, DragEvent, ChangeEvent } from "react";

interface AssetUploaderProps {
  screenshots: File[];
  logo: File | null;
  onScreenshotsChange: (files: File[]) => void;
  onLogoChange: (file: File | null) => void;
  onGenerate: () => void;
  onBack: () => void;
  isUploading: boolean;
}

export default function AssetUploader({
  screenshots,
  logo,
  onScreenshotsChange,
  onLogoChange,
  onGenerate,
  onBack,
  isUploading,
}: AssetUploaderProps) {
  const screenshotInputRef = useRef<HTMLInputElement>(null);
  const logoInputRef = useRef<HTMLInputElement>(null);

  const handleScreenshotDrop = (e: DragEvent) => {
    e.preventDefault();
    const files = Array.from(e.dataTransfer.files).filter((f) =>
      f.type.startsWith("image/")
    );
    if (files.length > 0) {
      onScreenshotsChange([...screenshots, ...files].slice(0, 8));
    }
  };

  const handleScreenshotSelect = (e: ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    if (files.length > 0) {
      onScreenshotsChange([...screenshots, ...files].slice(0, 8));
    }
  };

  const removeScreenshot = (index: number) => {
    onScreenshotsChange(screenshots.filter((_, i) => i !== index));
  };

  const handleLogoSelect = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) onLogoChange(file);
  };

  return (
    <div className="w-full max-w-2xl mx-auto space-y-6">
      <div className="text-center mb-6">
        <h2 className="text-2xl font-bold">Upload Assets</h2>
        <p className="text-foreground/50 text-sm mt-1">
          Real product visuals make your ad 10x better
        </p>
      </div>

      {/* Screenshots */}
      <div>
        <label className="block text-sm font-medium text-foreground/70 mb-2">
          Product Screenshots
          <span className="text-foreground/30 font-normal ml-1">
            (up to 8 images)
          </span>
        </label>

        {/* Thumbnail grid */}
        {screenshots.length > 0 && (
          <div className="grid grid-cols-4 gap-2 mb-3">
            {screenshots.map((file, i) => (
              <div key={i} className="relative group">
                <div className="aspect-[9/16] bg-surface border border-border rounded-lg overflow-hidden">
                  <img
                    src={URL.createObjectURL(file)}
                    alt={`Screenshot ${i + 1}`}
                    className="w-full h-full object-cover"
                  />
                </div>
                <button
                  onClick={() => removeScreenshot(i)}
                  className="absolute -top-1.5 -right-1.5 w-5 h-5 bg-red-500 rounded-full
                    text-white text-xs flex items-center justify-center
                    opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  &times;
                </button>
                <span className="absolute bottom-1 left-1 text-[10px] bg-black/60 text-white
                  px-1 rounded">
                  {i + 1}
                </span>
              </div>
            ))}
          </div>
        )}

        {screenshots.length < 8 && (
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleScreenshotDrop}
            onClick={() => screenshotInputRef.current?.click()}
            className="border-2 border-dashed border-border hover:border-accent/50
              rounded-xl p-8 text-center cursor-pointer transition-colors"
          >
            <input
              ref={screenshotInputRef}
              type="file"
              accept="image/png,image/jpeg,image/webp"
              multiple
              onChange={handleScreenshotSelect}
              className="hidden"
            />
            <p className="text-foreground/50 text-sm">
              Drop screenshots here or click to browse
            </p>
            <p className="text-foreground/30 text-xs mt-1">
              PNG, JPG, or WebP
            </p>
          </div>
        )}
      </div>

      {/* Logo */}
      <div>
        <label className="block text-sm font-medium text-foreground/70 mb-2">
          Brand Logo
          <span className="text-foreground/30 font-normal ml-1">(optional)</span>
        </label>

        {logo ? (
          <div className="flex items-center gap-3 p-3 bg-surface border border-border rounded-xl">
            <div className="w-12 h-12 bg-white/5 rounded-lg overflow-hidden flex items-center justify-center">
              <img
                src={URL.createObjectURL(logo)}
                alt="Logo"
                className="max-w-full max-h-full object-contain"
              />
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium">{logo.name}</p>
              <p className="text-xs text-foreground/40">
                {(logo.size / 1024).toFixed(0)} KB
              </p>
            </div>
            <button
              onClick={() => onLogoChange(null)}
              className="text-foreground/40 hover:text-foreground/70 text-sm"
            >
              Remove
            </button>
          </div>
        ) : (
          <div
            onClick={() => logoInputRef.current?.click()}
            className="border-2 border-dashed border-border hover:border-accent/50
              rounded-xl p-6 text-center cursor-pointer transition-colors"
          >
            <input
              ref={logoInputRef}
              type="file"
              accept="image/png,image/svg+xml,image/jpeg"
              onChange={handleLogoSelect}
              className="hidden"
            />
            <p className="text-foreground/50 text-sm">
              Click to upload your logo
            </p>
            <p className="text-foreground/30 text-xs mt-1">
              PNG preferred (with transparency)
            </p>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="flex gap-3 pt-4">
        <button
          onClick={onBack}
          disabled={isUploading}
          className="px-6 py-3 bg-surface border border-border hover:border-foreground/20
            rounded-xl font-medium transition-colors text-foreground/60 disabled:opacity-30"
        >
          Back
        </button>
        <button
          onClick={onGenerate}
          disabled={isUploading}
          className="flex-1 px-6 py-3 bg-accent hover:bg-accent/80 disabled:opacity-50
            rounded-xl font-medium transition-colors"
        >
          {isUploading ? (
            <span className="flex items-center justify-center gap-2">
              <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              Creating...
            </span>
          ) : (
            "Generate Video"
          )}
        </button>
      </div>
    </div>
  );
}
