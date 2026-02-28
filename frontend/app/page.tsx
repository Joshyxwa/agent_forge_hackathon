"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Dropzone from "@/components/Dropzone";
import CreativeBriefForm, {
  type CreativeBrief,
} from "@/components/CreativeBriefForm";
import AssetUploader from "@/components/AssetUploader";
import { createProject } from "@/lib/api";

const STEPS = ["Source", "Brief", "Assets"];

export default function Home() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Step 1: Source
  const [sourceFile, setSourceFile] = useState<File | null>(null);
  const [sourceUrl, setSourceUrl] = useState("");

  // Step 2: Brief
  const [brief, setBrief] = useState<CreativeBrief>({
    product_name: "",
    product_description: "",
    cta_text: "",
    target_audience: "",
    brand_color_primary: "#7c3aed",
    brand_color_accent: "#a78bfa",
    key_stats: [],
    customer_quotes: [],
  });

  // Step 3: Assets
  const [screenshots, setScreenshots] = useState<File[]>([]);
  const [logo, setLogo] = useState<File | null>(null);

  const handleFileSelect = (file: File) => {
    setSourceFile(file);
    setSourceUrl("");
    setStep(2);
  };

  const handleUrlSubmit = (url: string) => {
    setSourceUrl(url);
    setSourceFile(null);
    setStep(2);
  };

  const handleSkipBrief = () => {
    setStep(3);
  };

  const handleBriefNext = () => {
    setStep(3);
  };

  const handleGenerate = async () => {
    setIsUploading(true);
    setError(null);
    try {
      const result = await createProject(
        brief,
        screenshots,
        logo,
        sourceFile,
        sourceUrl
      );
      router.push(`/project/${result.project_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create project");
      setIsUploading(false);
    }
  };

  return (
    <main className="min-h-screen flex flex-col items-center justify-center px-6 py-12">
      {/* Header */}
      <div className="text-center mb-8 space-y-4">
        <h1 className="text-5xl font-bold tracking-tight">
          AI Creative{" "}
          <span className="bg-gradient-to-r from-accent to-accent-light bg-clip-text text-transparent">
            Director
          </span>
        </h1>
        <p className="text-foreground/50 text-lg max-w-md mx-auto">
          {step === 1 && "Drop a raw video or paste a URL to get started"}
          {step === 2 && "Tell us about your product for better ad copy"}
          {step === 3 && "Upload product visuals for a polished result"}
        </p>
      </div>

      {/* Step indicator */}
      <div className="flex items-center gap-2 mb-8">
        {STEPS.map((label, i) => (
          <div key={label} className="flex items-center gap-2">
            <div
              className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-medium transition-colors ${
                i + 1 <= step
                  ? "bg-accent text-white"
                  : "bg-surface border border-border text-foreground/30"
              }`}
            >
              {i + 1}
            </div>
            <span
              className={`text-xs ${
                i + 1 <= step ? "text-foreground/70" : "text-foreground/30"
              }`}
            >
              {label}
            </span>
            {i < STEPS.length - 1 && (
              <div
                className={`w-8 h-px mx-1 ${
                  i + 1 < step ? "bg-accent" : "bg-border"
                }`}
              />
            )}
          </div>
        ))}
      </div>

      {/* Step content */}
      {step === 1 && (
        <Dropzone
          onFileSelect={handleFileSelect}
          onUrlSubmit={handleUrlSubmit}
          isUploading={false}
        />
      )}

      {step === 2 && (
        <CreativeBriefForm
          brief={brief}
          onChange={setBrief}
          onNext={handleBriefNext}
          onSkip={handleSkipBrief}
        />
      )}

      {step === 3 && (
        <AssetUploader
          screenshots={screenshots}
          logo={logo}
          onScreenshotsChange={setScreenshots}
          onLogoChange={setLogo}
          onGenerate={handleGenerate}
          onBack={() => setStep(2)}
          isUploading={isUploading}
        />
      )}

      {error && (
        <div className="mt-6 px-4 py-3 bg-red-500/10 border border-red-500/20 rounded-xl text-red-300 text-sm max-w-2xl">
          {error}
        </div>
      )}
    </main>
  );
}
