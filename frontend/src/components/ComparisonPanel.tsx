"use client";

import React, { useCallback, useMemo } from "react";
import { useSimulationStore } from "@/store/simulationStore";
import { SimulationComparison } from "@/types";
import { Plot } from "@/components/LazyPlot";

export const ComparisonPanel: React.FC = () => {
  const comparisons = useSimulationStore((state) => state.comparisons);
  const removeComparison = useSimulationStore((state) => state.removeComparison);
  const clearComparisons = useSimulationStore((state) => state.clearComparisons);
  const result = useSimulationStore((state) => state.result);
  const params = useSimulationStore((state) => state.params);
  const addComparison = useSimulationStore((state) => state.addComparison);

  const handleAddCurrent = useCallback(() => {
    if (!result) return;
    const next: SimulationComparison = {
      id: `comp_${Date.now()}`,
      label: `Sim #${comparisons.length + 1} (Dose: ${params.dose}mg, Route: ${params.route})`,
      result,
      params,
      timestamp: Date.now(),
    };
    addComparison(next);
  }, [result, params, comparisons.length, addComparison]);

  const traceData = useMemo(
    () =>
      comparisons.map((comp) => ({
        x: comp.result.time,
        y: comp.result.concentration,
        name: comp.label,
        mode: "lines" as const,
        line: { width: 2 },
      })),
    [comparisons]
  );

  const plotLayout = useMemo(
    () => ({
      title: "Concentration Profiles - Comparison",
      xaxis: { title: "Time (h)" },
      yaxis: { title: "Concentration (ng/mL)" },
      hovermode: "x unified" as const,
      margin: { l: 60, r: 60, t: 40, b: 60 },
    }),
    []
  );

  if (comparisons.length === 0) {
    return (
      <div className="bg-gradient-to-r from-cyan-50 to-blue-50 dark:from-cyan-950/30 dark:to-blue-950/30 border border-cyan-200 dark:border-cyan-900 p-6 rounded-lg shadow-md">
        <h3 className="font-bold text-cyan-900 dark:text-cyan-200 mb-4 flex items-center gap-2">
          🔄 Simulation Comparison Mode
        </h3>
        <p className="text-sm text-gray-700 dark:text-gray-300 mb-4">
          Add multiple simulations to compare side-by-side. Useful for dose optimization and route
          comparison.
        </p>
        <button
          onClick={handleAddCurrent}
          disabled={!result}
          className="w-full px-4 py-3 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-lg hover:from-cyan-600 hover:to-blue-700 disabled:opacity-50 transition-all font-bold"
        >
          Add Current Simulation to Comparison
        </button>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-r from-cyan-50 to-blue-50 dark:from-cyan-950/30 dark:to-blue-950/30 border border-cyan-200 dark:border-cyan-900 p-6 rounded-lg shadow-md space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="font-bold text-cyan-900 dark:text-cyan-200 flex items-center gap-2">
          🔄 Comparison: {comparisons.length} Simulations
        </h3>
        <button
          onClick={clearComparisons}
          className="px-3 py-1 bg-red-500 text-white rounded text-sm hover:bg-red-600"
        >
          Clear All
        </button>
      </div>

      <div
        className="bg-white dark:bg-gray-900 p-4 rounded-lg border border-cyan-100 dark:border-cyan-900/40"
        style={{ height: "400px" }}
      >
        <Plot
          data={traceData as any}
          layout={plotLayout as any}
          style={{ width: "100%", height: "100%" }}
        />
      </div>

      <div className="bg-white dark:bg-gray-900 p-4 rounded-lg border border-cyan-100 dark:border-cyan-900/40 overflow-x-auto">
        <table className="w-full text-xs md:text-sm">
          <thead>
            <tr className="border-b border-cyan-200 dark:border-cyan-900">
              <th className="text-left py-2 px-2 font-bold text-cyan-900 dark:text-cyan-200">
                Simulation
              </th>
              <th className="text-center py-2 px-2 font-bold text-cyan-900 dark:text-cyan-200">
                Dose
              </th>
              <th className="text-center py-2 px-2 font-bold text-cyan-900 dark:text-cyan-200">
                Route
              </th>
              <th className="text-center py-2 px-2 font-bold text-blue-700 dark:text-blue-300">
                Cmax
              </th>
              <th className="text-center py-2 px-2 font-bold text-blue-700 dark:text-blue-300">
                Tmax (h)
              </th>
              <th className="text-center py-2 px-2 font-bold text-green-700 dark:text-green-300">
                AUC
              </th>
              <th className="text-center py-2 px-2 font-bold text-gray-700 dark:text-gray-300">
                t½ (h)
              </th>
              <th className="text-center py-2 px-2">Action</th>
            </tr>
          </thead>
          <tbody>
            {comparisons.map((comp) => (
              <tr
                key={comp.id}
                className="border-b border-gray-200 dark:border-gray-700 hover:bg-cyan-50 dark:hover:bg-cyan-950/40"
              >
                <td className="py-2 px-2 font-semibold text-gray-800 dark:text-gray-200 truncate">
                  {comp.label}
                </td>
                <td className="text-center py-2 px-2">{comp.params.dose} mg</td>
                <td className="text-center py-2 px-2">{comp.params.route}</td>
                <td className="text-center py-2 px-2">{comp.result.cmax.toFixed(2)}</td>
                <td className="text-center py-2 px-2">{comp.result.tmax.toFixed(2)}</td>
                <td className="text-center py-2 px-2">{comp.result.auc.toFixed(2)}</td>
                <td className="text-center py-2 px-2">{comp.result.half_life.toFixed(2)}</td>
                <td className="text-center py-2 px-2">
                  <button
                    onClick={() => removeComparison(comp.id)}
                    className="px-2 py-1 bg-red-400 text-white rounded text-xs hover:bg-red-500"
                  >
                    Remove
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <button
        onClick={handleAddCurrent}
        disabled={!result}
        className="w-full px-4 py-2 bg-cyan-500 text-white rounded-lg hover:bg-cyan-600 disabled:opacity-50 transition-all font-semibold"
      >
        Add Another Simulation
      </button>
    </div>
  );
};
