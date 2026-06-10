"use client";

import React, { useMemo } from "react";
import { useMutation } from "@tanstack/react-query";
import { useSimulationStore } from "@/store/simulationStore";
import { analyzeSensitivity, APIError } from "@/lib/api";

type MetricKey = "cmax" | "auc" | "tmax";
const METRICS: { key: MetricKey; label: string; bar: string; head: string }[] = [
  { key: "cmax", label: "Cmax", bar: "bg-blue-500", head: "text-blue-700 dark:text-blue-300" },
  { key: "auc", label: "AUC", bar: "bg-green-500", head: "text-green-700 dark:text-green-300" },
  {
    key: "tmax",
    label: "Tmax",
    bar: "bg-orange-500",
    head: "text-orange-700 dark:text-orange-300",
  },
];

export const SensitivityAnalysisPanel: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const sensitivityResult = useSimulationStore((state) => state.sensitivityResult);
  const setSensitivityResult = useSimulationStore((state) => state.setSensitivityResult);

  const mutation = useMutation({
    mutationFn: () => analyzeSensitivity(params),
    onSuccess: setSensitivityResult,
  });

  const tornadoData = useMemo(() => {
    if (!sensitivityResult) return [];
    const rows = sensitivityResult.parameters.map((param, idx) => ({
      param,
      cmax: sensitivityResult.cmax_sensitivity[idx],
      auc: sensitivityResult.auc_sensitivity[idx],
      tmax: sensitivityResult.tmax_sensitivity[idx],
    }));
    return rows.sort((a, b) => b.auc - a.auc);
  }, [sensitivityResult]);

  const errorMsg = mutation.error
    ? mutation.error instanceof APIError
      ? mutation.error.detail
      : (mutation.error as Error).message
    : null;

  if (!sensitivityResult) {
    return (
      <div className="bg-gradient-to-r from-purple-50 to-pink-50 dark:from-purple-950/30 dark:to-pink-950/30 border border-purple-200 dark:border-purple-900 p-6 rounded-lg shadow-md">
        <h3 className="font-bold text-purple-900 dark:text-purple-200 mb-4 flex items-center gap-2">
          🎯 Sensitivity Analysis (Tornado Plot)
        </h3>
        <p className="text-sm text-gray-700 dark:text-gray-300 mb-4">
          Identify which parameters have the most impact on pharmacokinetic outcomes. Each parameter
          is varied ±1 SD and the effect on Cmax, AUC, and Tmax is measured.
        </p>
        <button
          onClick={() => mutation.mutate()}
          disabled={mutation.isPending}
          className="w-full px-4 py-3 bg-gradient-to-r from-purple-500 to-pink-600 text-white rounded-lg hover:from-purple-600 hover:to-pink-700 disabled:opacity-50 transition-all font-bold"
        >
          {mutation.isPending ? "Analyzing..." : "Run Sensitivity Analysis"}
        </button>
        {errorMsg && (
          <div className="mt-3 text-xs px-3 py-2 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 text-red-700 dark:text-red-300 rounded">
            {errorMsg}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-r from-purple-50 to-pink-50 dark:from-purple-950/30 dark:to-pink-950/30 border border-purple-200 dark:border-purple-900 p-6 rounded-lg shadow-md space-y-4">
      <h3 className="font-bold text-purple-900 dark:text-purple-200 mb-4">
        🎯 Parameter Sensitivity Ranking
      </h3>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {METRICS.map((m) => (
          <div
            key={m.key}
            className="bg-white dark:bg-gray-900 p-4 rounded-lg border border-purple-100 dark:border-purple-900/40"
          >
            <div className="text-sm font-bold text-purple-900 dark:text-purple-200 mb-3">
              {m.label} Sensitivity
            </div>
            <div className="space-y-2">
              {tornadoData.map((item) => {
                const pct = Math.min(100, Math.abs(item[m.key]) * 10);
                return (
                  <div key={item.param}>
                    <div className="text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1 capitalize">
                      {item.param}
                    </div>
                    <div className="relative h-5 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
                      <div style={{ width: `${pct}%` }} className={`h-full ${m.bar}`} />
                    </div>
                    <div className="text-xs text-gray-600 dark:text-gray-400">
                      {(item[m.key] * 10).toFixed(1)}%
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      <div className="bg-white dark:bg-gray-900 p-4 rounded-lg border border-purple-100 dark:border-purple-900/40 overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-purple-200 dark:border-purple-900">
              <th className="text-left py-2 px-3 font-bold text-purple-900 dark:text-purple-200">
                Parameter
              </th>
              {METRICS.map((m) => (
                <th key={m.key} className={`text-center py-2 px-3 font-bold ${m.head}`}>
                  {m.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {tornadoData.map((item) => (
              <tr
                key={item.param}
                className="border-b border-gray-200 dark:border-gray-700 hover:bg-purple-50 dark:hover:bg-purple-950/40"
              >
                <td className="py-2 px-3 capitalize font-semibold text-gray-800 dark:text-gray-200">
                  {item.param}
                </td>
                {METRICS.map((m) => (
                  <td
                    key={m.key}
                    className="text-center py-2 px-3 text-gray-700 dark:text-gray-300"
                  >
                    {(item[m.key] * 10).toFixed(1)}%
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <button
        onClick={() => mutation.mutate()}
        disabled={mutation.isPending}
        className="w-full px-4 py-2 bg-purple-500 text-white rounded-lg hover:bg-purple-600 disabled:opacity-50 transition-all font-semibold"
      >
        {mutation.isPending ? "Rerunning..." : "Rerun Analysis"}
      </button>
    </div>
  );
};
