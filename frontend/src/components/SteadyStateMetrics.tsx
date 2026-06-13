"use client";

import React from "react";
import { SimulationResult } from "@/types";

interface SteadyStateMetricsProps {
  result: SimulationResult | null;
}

const fmt = (v: number | null | undefined, digits = 2) =>
  v === null || v === undefined ? "—" : v.toFixed(digits);

/**
 * Displays steady-state peak/trough/average and accumulation ratio.
 * Renders nothing unless the result came from a multiple-dose simulation.
 */
export const SteadyStateMetrics: React.FC<SteadyStateMetricsProps> = ({ result }) => {
  if (!result || !result.is_multidose) return null;

  return (
    <div className="bg-gradient-to-br from-indigo-50 to-purple-50 dark:from-indigo-950/30 dark:to-purple-950/30 p-6 rounded-lg shadow-md border border-indigo-200 dark:border-indigo-800">
      <h2 className="text-lg font-bold text-indigo-900 dark:text-indigo-200 mb-4">
        Steady-State Metrics (last dosing interval)
      </h2>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        <Metric label="Css,max" value={`${fmt(result.css_max)}`} unit="µg/mL" accent="indigo" />
        <Metric label="Css,min" value={`${fmt(result.css_min)}`} unit="µg/mL" accent="purple" />
        <Metric label="Css,avg" value={`${fmt(result.css_avg)}`} unit="µg/mL" accent="blue" />
        <Metric
          label="Accumulation Ratio"
          value={fmt(result.accumulation_ratio)}
          unit="×"
          accent="emerald"
        />
        <Metric
          label="Peak : Trough"
          value={
            result.css_min && result.css_min > 0 && result.css_max
              ? (result.css_max / result.css_min).toFixed(2)
              : "—"
          }
          unit=""
          accent="amber"
        />
        <Metric
          label="Steady State"
          value={
            result.steady_state_reached === null || result.steady_state_reached === undefined
              ? "n/a"
              : result.steady_state_reached
              ? "Reached"
              : "Not yet"
          }
          unit=""
          accent="rose"
        />
      </div>
    </div>
  );
};

const ACCENTS: Record<string, string> = {
  indigo: "bg-indigo-100 dark:bg-indigo-900/40 border-indigo-500 text-indigo-900 dark:text-indigo-200",
  purple: "bg-purple-100 dark:bg-purple-900/40 border-purple-500 text-purple-900 dark:text-purple-200",
  blue: "bg-blue-100 dark:bg-blue-900/40 border-blue-500 text-blue-900 dark:text-blue-200",
  emerald: "bg-emerald-100 dark:bg-emerald-900/40 border-emerald-500 text-emerald-900 dark:text-emerald-200",
  amber: "bg-amber-100 dark:bg-amber-900/40 border-amber-500 text-amber-900 dark:text-amber-200",
  rose: "bg-rose-100 dark:bg-rose-900/40 border-rose-500 text-rose-900 dark:text-rose-200",
};

const Metric: React.FC<{ label: string; value: string; unit: string; accent: string }> = ({
  label,
  value,
  unit,
  accent,
}) => (
  <div className={`p-4 rounded-lg border-l-4 ${ACCENTS[accent]}`}>
    <p className="text-xs font-semibold mb-1 opacity-80">{label}</p>
    <p className="text-2xl font-bold">{value}</p>
    {unit && <p className="text-xs mt-1 opacity-70">{unit}</p>}
  </div>
);
