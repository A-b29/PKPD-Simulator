"use client";

import React from "react";
import { SimulationResult } from "@/types";
import { useSimulationStore } from "@/store/simulationStore";

interface PostDurationMetricsProps {
  result: SimulationResult | null;
  loading: boolean;
}

export const PostDurationMetrics: React.FC<PostDurationMetricsProps> = ({
  result,
  loading,
}) => {
  const params = useSimulationStore((state) => state.params);

  if (loading) {
    return (
      <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200 flex items-center justify-center min-h-40">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="bg-gray-50 p-6 rounded-lg shadow-md border border-gray-200 text-gray-500 text-center min-h-40 flex items-center justify-center">
        <p>Run simulation to see post-duration analysis</p>
      </div>
    );
  }

  // Calculate percentage remaining
  const percentageRemaining = (
    (result.post_duration_concentration / result.cmax) * 100
  ).toFixed(1);

  // Calculate elimination rate
  const concentration_drop = result.concentration_at_duration - result.post_duration_concentration;
  const elimination_rate = (concentration_drop / params.post_duration_hours).toFixed(3);

  return (
    <div className="bg-gradient-to-br from-blue-50 to-cyan-50 p-6 rounded-lg shadow-md border border-blue-200">
      <h2 className="text-lg font-bold text-blue-900 mb-6">Post-Duration Analysis</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        {/* Concentration at Duration */}
        <div className="bg-blue-100 p-4 rounded-lg border-l-4 border-blue-500">
          <p className="text-xs font-semibold text-blue-700 mb-1">At Duration End</p>
          <p className="text-2xl font-bold text-blue-900">
            {result.concentration_at_duration.toFixed(2)}
          </p>
          <p className="text-xs text-blue-600 mt-1">µg/mL (at {params.duration}h)</p>
        </div>

        {/* Post-Duration Concentration */}
        <div className="bg-cyan-100 p-4 rounded-lg border-l-4 border-cyan-500">
          <p className="text-xs font-semibold text-cyan-700 mb-1">
            After {params.post_duration_hours} Additional Hours
          </p>
          <p className="text-2xl font-bold text-cyan-900">
            {result.post_duration_concentration.toFixed(2)}
          </p>
          <p className="text-xs text-cyan-600 mt-1">
            µg/mL (at {params.duration + params.post_duration_hours}h)
          </p>
        </div>

        {/* Percentage Remaining */}
        <div className="bg-purple-100 p-4 rounded-lg border-l-4 border-purple-500">
          <p className="text-xs font-semibold text-purple-700 mb-1">% of Cmax Remaining</p>
          <p className="text-2xl font-bold text-purple-900">{percentageRemaining}%</p>
          <p className="text-xs text-purple-600 mt-1">Relative to peak concentration</p>
        </div>

        {/* Average Elimination Rate */}
        <div className="bg-orange-100 p-4 rounded-lg border-l-4 border-orange-500">
          <p className="text-xs font-semibold text-orange-700 mb-1">Avg Elimination Rate</p>
          <p className="text-2xl font-bold text-orange-900">{elimination_rate}</p>
          <p className="text-xs text-orange-600 mt-1">µg/mL/h during post-duration</p>
        </div>
      </div>

      {/* Visualize the decay */}
      <div className="bg-white p-4 rounded-lg">
        <p className="text-sm font-semibold text-gray-700 mb-3">Concentration Decay</p>
        <div className="flex items-center gap-4">
          <div className="flex-1">
            <div className="relative h-8 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-blue-500 to-blue-600 transition-all"
                style={{
                  width: `${Math.max((result.post_duration_concentration / result.cmax) * 100, 5)}%`,
                }}
              />
            </div>
          </div>
          <span className="text-sm font-semibold text-gray-700 whitespace-nowrap">
            {((result.post_duration_concentration / result.cmax) * 100).toFixed(0)}% of Cmax
          </span>
        </div>
      </div>

      {/* Clinical Interpretation */}
      <div className="mt-4 bg-blue-50 p-4 rounded border-l-4 border-blue-500">
        <p className="text-xs font-semibold text-blue-900 mb-2">📋 Clinical Note:</p>
        <p className="text-xs text-blue-800">
          {result.post_duration_concentration < 1
            ? "Drug concentration is minimal. Dosing intervals can be extended."
            : result.post_duration_concentration < result.cmax * 0.1
            ? "Drug levels are low but still detectable."
            : "Significant drug concentration remains. Monitor for accumulation."
          }
        </p>
      </div>
    </div>
  );
};
