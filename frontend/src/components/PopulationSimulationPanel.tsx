"use client";

import React, { useMemo, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { useSimulationStore } from "@/store/simulationStore";
import { simulatePopulation, APIError } from "@/lib/api";
import { Plot } from "@/components/LazyPlot";

const FILL_LIGHT = "rgba(253, 126, 20, 0.2)";
const FILL_MID = "rgba(253, 126, 20, 0.4)";
const FILL_TRANSPARENT = "rgba(253, 126, 20, 0)";

export const PopulationSimulationPanel: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const populationResult = useSimulationStore((state) => state.populationResult);
  const setPopulationResult = useSimulationStore((state) => state.setPopulationResult);
  const populationCVs = useSimulationStore((state) => state.populationCVs);
  const populationNSimulations = useSimulationStore((state) => state.populationNSimulations);
  const therapeuticMin = useSimulationStore((state) => state.therapeuticMin);
  const therapeuticMax = useSimulationStore((state) => state.therapeuticMax);
  const setPopulationCVs = useSimulationStore((state) => state.setPopulationCVs);
  const setPopulationNSimulations = useSimulationStore((state) => state.setPopulationNSimulations);
  const setTherapeuticRange = useSimulationStore((state) => state.setTherapeuticRange);

  const [cvExpanded, setCvExpanded] = useState(false);

  const mutation = useMutation({
    mutationFn: () =>
      simulatePopulation(params, populationNSimulations, populationCVs, therapeuticMin, therapeuticMax),
    onSuccess: setPopulationResult,
  });

  const plotData = useMemo(() => {
    if (!populationResult) return [];
    return [
      band(populationResult.time, populationResult.p95_concentration, FILL_LIGHT, "95th percentile"),
      band(populationResult.time, populationResult.p75_concentration, FILL_MID, "75th percentile"),
      {
        x: populationResult.time,
        y: populationResult.median_concentration,
        line: { color: "rgb(253, 126, 20)", width: 3 },
        name: "Median",
      },
      band(populationResult.time, populationResult.p25_concentration, FILL_MID, "25th percentile"),
      band(populationResult.time, populationResult.p5_concentration, FILL_LIGHT, "5th percentile"),
    ];
  }, [populationResult]);

  const plotLayout = useMemo(
    () => ({
      title: "Population Concentration Distribution",
      xaxis: { title: "Time (h)" },
      yaxis: { title: "Concentration (ng/mL)" },
      hovermode: "x unified" as const,
      margin: { l: 60, r: 60, t: 40, b: 60 },
    }),
    []
  );

  const errorMsg = mutation.error
    ? mutation.error instanceof APIError
      ? mutation.error.detail
      : (mutation.error as Error).message
    : null;

  if (!populationResult) {
    return (
      <div className="bg-gradient-to-r from-orange-50 to-amber-50 dark:from-orange-950/30 dark:to-amber-950/30 border border-orange-200 dark:border-orange-900 p-6 rounded-lg shadow-md space-y-4">
        <h3 className="font-bold text-orange-900 dark:text-orange-200 mb-4 flex items-center gap-2">
          👥 Population Variability Analysis (Monte Carlo)
        </h3>

        <div className="bg-white dark:bg-gray-900 p-4 rounded-lg border border-orange-100 dark:border-orange-900/40 space-y-4">
          <div>
            <label className="text-sm font-semibold text-gray-700 dark:text-gray-200 block mb-2">
              Number of Simulations: {populationNSimulations}
            </label>
            <input
              type="range"
              min={100}
              max={5000}
              step={100}
              value={populationNSimulations}
              onChange={(e) => setPopulationNSimulations(parseInt(e.target.value))}
              className="w-full"
            />
          </div>

          <button
            onClick={() => setCvExpanded(!cvExpanded)}
            aria-expanded={cvExpanded}
            className="w-full px-4 py-2 bg-orange-500 text-white rounded-lg hover:bg-orange-600 transition-all font-semibold text-sm"
          >
            {cvExpanded ? "▼" : "▶"} Parameter Variability (CV%)
          </button>

          {cvExpanded && (
            <div className="grid grid-cols-2 gap-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
              {Object.entries(populationCVs).map(([param, cv]) => (
                <div key={param}>
                  <label className="text-xs font-semibold text-gray-700 dark:text-gray-200 mb-1 block capitalize">
                    {param}: {(cv * 100).toFixed(0)}%
                  </label>
                  <input
                    type="range"
                    min={0}
                    max={0.5}
                    step={0.05}
                    value={cv}
                    onChange={(e) =>
                      setPopulationCVs({ ...populationCVs, [param]: parseFloat(e.target.value) })
                    }
                    className="w-full"
                  />
                </div>
              ))}
            </div>
          )}

          <div className="grid grid-cols-2 gap-4">
            <NumField
              label="Therapeutic Min"
              value={therapeuticMin}
              onChange={(v) => setTherapeuticRange(v, therapeuticMax)}
            />
            <NumField
              label="Therapeutic Max"
              value={therapeuticMax}
              onChange={(v) => setTherapeuticRange(therapeuticMin, v)}
            />
          </div>

          <button
            onClick={() => mutation.mutate()}
            disabled={mutation.isPending}
            className="w-full px-4 py-3 bg-gradient-to-r from-orange-500 to-amber-600 text-white rounded-lg hover:from-orange-600 hover:to-amber-700 disabled:opacity-50 transition-all font-bold"
          >
            {mutation.isPending ? "Running..." : "Run Population Simulation"}
          </button>

          {errorMsg && (
            <div className="text-xs px-3 py-2 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 text-red-700 dark:text-red-300 rounded">
              {errorMsg}
            </div>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-r from-orange-50 to-amber-50 dark:from-orange-950/30 dark:to-amber-950/30 border border-orange-200 dark:border-orange-900 p-6 rounded-lg shadow-md space-y-4">
      <h3 className="font-bold text-orange-900 dark:text-orange-200 mb-4">
        👥 Population Variability Results (n={populationNSimulations})
      </h3>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-white dark:bg-gray-900 p-4 rounded-lg border border-orange-100 dark:border-orange-900/40">
        <Stat label="Mean Cmax" value={populationResult.mean_cmax.toFixed(1)} />
        <Stat label="Mean AUC" value={populationResult.mean_auc.toFixed(1)} />
        <Stat label="Mean t½" value={`${populationResult.mean_half_life.toFixed(2)} h`} />
        <Stat
          label="PTA"
          value={`${populationResult.pta.toFixed(1)}%`}
          accent="text-green-700 dark:text-green-300"
        />
      </div>

      <div
        className="bg-white dark:bg-gray-900 p-4 rounded-lg border border-orange-100 dark:border-orange-900/40"
        style={{ height: "400px" }}
      >
        <Plot data={plotData as any} layout={plotLayout as any} style={{ width: "100%", height: "100%" }} />
      </div>

      <button
        onClick={() => mutation.mutate()}
        disabled={mutation.isPending}
        className="w-full px-4 py-2 bg-orange-500 text-white rounded-lg hover:bg-orange-600 disabled:opacity-50 transition-all font-semibold"
      >
        {mutation.isPending ? "Rerunning..." : "Rerun Simulation"}
      </button>
    </div>
  );
};

function band(time: number[], y: number[], fillcolor: string, name: string) {
  return {
    x: time,
    y,
    fill: "tozeroy",
    fillcolor,
    line: { color: FILL_TRANSPARENT },
    name,
  };
}

const Stat: React.FC<{ label: string; value: string; accent?: string }> = ({
  label,
  value,
  accent = "text-orange-700 dark:text-orange-300",
}) => (
  <div className="text-center">
    <div className="text-xs text-gray-600 dark:text-gray-400">{label}</div>
    <div className={`text-lg font-bold ${accent}`}>{value}</div>
  </div>
);

const NumField: React.FC<{ label: string; value: number; onChange: (v: number) => void }> = ({
  label,
  value,
  onChange,
}) => (
  <div>
    <label className="text-sm font-semibold text-gray-700 dark:text-gray-200 block mb-1">
      {label}: {value.toFixed(1)}
    </label>
    <input
      type="number"
      value={value}
      onChange={(e) => {
        const next = parseFloat(e.target.value);
        if (Number.isFinite(next)) onChange(next);
      }}
      className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg"
    />
  </div>
);
