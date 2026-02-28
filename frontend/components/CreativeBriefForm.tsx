"use client";

import { useState } from "react";

export interface CreativeBrief {
  product_name: string;
  product_description: string;
  cta_text: string;
  target_audience: string;
  brand_color_primary: string;
  brand_color_accent: string;
  key_stats: string[];
  customer_quotes: string[];
}

interface CreativeBriefFormProps {
  brief: CreativeBrief;
  onChange: (brief: CreativeBrief) => void;
  onNext: () => void;
  onSkip: () => void;
}

export default function CreativeBriefForm({
  brief,
  onChange,
  onNext,
  onSkip,
}: CreativeBriefFormProps) {
  const [newStat, setNewStat] = useState("");
  const [newQuote, setNewQuote] = useState("");

  const update = (field: keyof CreativeBrief, value: string | string[]) => {
    onChange({ ...brief, [field]: value });
  };

  const addStat = () => {
    if (newStat.trim()) {
      update("key_stats", [...brief.key_stats, newStat.trim()]);
      setNewStat("");
    }
  };

  const removeStat = (index: number) => {
    update("key_stats", brief.key_stats.filter((_, i) => i !== index));
  };

  const addQuote = () => {
    if (newQuote.trim()) {
      update("customer_quotes", [...brief.customer_quotes, newQuote.trim()]);
      setNewQuote("");
    }
  };

  const removeQuote = (index: number) => {
    update("customer_quotes", brief.customer_quotes.filter((_, i) => i !== index));
  };

  return (
    <div className="w-full max-w-2xl mx-auto space-y-6">
      <div className="text-center mb-6">
        <h2 className="text-2xl font-bold">Creative Brief</h2>
        <p className="text-foreground/50 text-sm mt-1">
          Help the AI understand your product for better ad copy
        </p>
      </div>

      <div className="space-y-5">
        {/* Product Name */}
        <div>
          <label className="block text-sm font-medium text-foreground/70 mb-1.5">
            Product Name *
          </label>
          <input
            type="text"
            value={brief.product_name}
            onChange={(e) => update("product_name", e.target.value)}
            placeholder="e.g., Acme Dashboard"
            className="w-full bg-surface border border-border rounded-xl px-4 py-3 text-foreground
              placeholder:text-foreground/30 focus:outline-none focus:border-accent/50"
          />
        </div>

        {/* One-liner */}
        <div>
          <label className="block text-sm font-medium text-foreground/70 mb-1.5">
            One-Liner Description
          </label>
          <input
            type="text"
            value={brief.product_description}
            onChange={(e) => update("product_description", e.target.value)}
            placeholder="Describe your product in one sentence"
            className="w-full bg-surface border border-border rounded-xl px-4 py-3 text-foreground
              placeholder:text-foreground/30 focus:outline-none focus:border-accent/50"
          />
        </div>

        {/* CTA */}
        <div>
          <label className="block text-sm font-medium text-foreground/70 mb-1.5">
            Call to Action
          </label>
          <input
            type="text"
            value={brief.cta_text}
            onChange={(e) => update("cta_text", e.target.value)}
            placeholder="e.g., Start Free Trial"
            className="w-full bg-surface border border-border rounded-xl px-4 py-3 text-foreground
              placeholder:text-foreground/30 focus:outline-none focus:border-accent/50"
          />
        </div>

        {/* Target Audience */}
        <div>
          <label className="block text-sm font-medium text-foreground/70 mb-1.5">
            Target Audience
          </label>
          <input
            type="text"
            value={brief.target_audience}
            onChange={(e) => update("target_audience", e.target.value)}
            placeholder="e.g., Startup founders, SaaS marketers"
            className="w-full bg-surface border border-border rounded-xl px-4 py-3 text-foreground
              placeholder:text-foreground/30 focus:outline-none focus:border-accent/50"
          />
        </div>

        {/* Brand Colors */}
        <div>
          <label className="block text-sm font-medium text-foreground/70 mb-1.5">
            Brand Colors
          </label>
          <div className="flex gap-4">
            <div className="flex items-center gap-2 flex-1">
              <input
                type="color"
                value={brief.brand_color_primary}
                onChange={(e) => update("brand_color_primary", e.target.value)}
                className="w-10 h-10 rounded-lg border border-border cursor-pointer bg-transparent"
              />
              <span className="text-sm text-foreground/50">Primary</span>
            </div>
            <div className="flex items-center gap-2 flex-1">
              <input
                type="color"
                value={brief.brand_color_accent}
                onChange={(e) => update("brand_color_accent", e.target.value)}
                className="w-10 h-10 rounded-lg border border-border cursor-pointer bg-transparent"
              />
              <span className="text-sm text-foreground/50">Accent</span>
            </div>
          </div>
        </div>

        {/* Key Stats */}
        <div>
          <label className="block text-sm font-medium text-foreground/70 mb-1.5">
            Key Stats / Metrics
          </label>
          {brief.key_stats.length > 0 && (
            <div className="flex flex-wrap gap-2 mb-2">
              {brief.key_stats.map((stat, i) => (
                <span
                  key={i}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-accent/10 border border-accent/20
                    rounded-lg text-sm text-foreground/80"
                >
                  {stat}
                  <button
                    onClick={() => removeStat(i)}
                    className="text-foreground/40 hover:text-foreground/70 ml-1"
                  >
                    &times;
                  </button>
                </span>
              ))}
            </div>
          )}
          <div className="flex gap-2">
            <input
              type="text"
              value={newStat}
              onChange={(e) => setNewStat(e.target.value)}
              placeholder="e.g., 10,000+ users"
              className="flex-1 bg-surface border border-border rounded-xl px-4 py-2.5 text-sm text-foreground
                placeholder:text-foreground/30 focus:outline-none focus:border-accent/50"
              onKeyDown={(e) => e.key === "Enter" && addStat()}
            />
            <button
              onClick={addStat}
              disabled={!newStat.trim()}
              className="px-4 py-2.5 bg-surface border border-border hover:border-accent/50
                rounded-xl text-sm font-medium transition-colors disabled:opacity-30"
            >
              Add
            </button>
          </div>
        </div>

        {/* Customer Quotes */}
        <div>
          <label className="block text-sm font-medium text-foreground/70 mb-1.5">
            Customer Quotes
            <span className="text-foreground/30 font-normal ml-1">(optional)</span>
          </label>
          {brief.customer_quotes.length > 0 && (
            <div className="space-y-2 mb-2">
              {brief.customer_quotes.map((quote, i) => (
                <div
                  key={i}
                  className="flex items-start gap-2 p-2.5 bg-surface border border-border rounded-lg"
                >
                  <p className="flex-1 text-sm text-foreground/70 italic">
                    &ldquo;{quote}&rdquo;
                  </p>
                  <button
                    onClick={() => removeQuote(i)}
                    className="text-foreground/40 hover:text-foreground/70 text-sm shrink-0"
                  >
                    &times;
                  </button>
                </div>
              ))}
            </div>
          )}
          <div className="flex gap-2">
            <input
              type="text"
              value={newQuote}
              onChange={(e) => setNewQuote(e.target.value)}
              placeholder="e.g., Best tool we&apos;ve ever used - Sarah, CEO"
              className="flex-1 bg-surface border border-border rounded-xl px-4 py-2.5 text-sm text-foreground
                placeholder:text-foreground/30 focus:outline-none focus:border-accent/50"
              onKeyDown={(e) => e.key === "Enter" && addQuote()}
            />
            <button
              onClick={addQuote}
              disabled={!newQuote.trim()}
              className="px-4 py-2.5 bg-surface border border-border hover:border-accent/50
                rounded-xl text-sm font-medium transition-colors disabled:opacity-30"
            >
              Add
            </button>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex gap-3 pt-4">
        <button
          onClick={onSkip}
          className="flex-1 px-6 py-3 bg-surface border border-border hover:border-foreground/20
            rounded-xl font-medium transition-colors text-foreground/60"
        >
          Skip
        </button>
        <button
          onClick={onNext}
          disabled={!brief.product_name.trim()}
          className="flex-1 px-6 py-3 bg-accent hover:bg-accent/80 disabled:opacity-30
            rounded-xl font-medium transition-colors"
        >
          Next
        </button>
      </div>
    </div>
  );
}
