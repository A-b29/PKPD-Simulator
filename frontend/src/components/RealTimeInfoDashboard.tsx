"use client";

import React, { useEffect, useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { useSimulationStore } from "@/store/simulationStore";
import { calculateMetrics } from "@/lib/api";
import { useDebouncedValue } from "@/hooks/useDebouncedValue";

interface InfoItem {
  label: string;
  value: string;
  unit?: string;
  tooltip?: string;
}

export const RealTimeInfoDashboard: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const setMetrics = useSimulationStore((state) => state.setMetrics);

  // Reduce to a stable, small projection — only the fields the metrics endpoint cares about
  const metricsInput = useMemo(
    () => ({ vd: params.vd, cl: params.cl, ke: params.ke, ka: params.ka }),
    [params.vd, params.cl, params.ke, params.ka]
  );
  const debouncedInput = useDebouncedValue(metricsInput, 300);

  const { data: metrics } = useQuery({
    queryKey: ["metrics", debouncedInput],
    queryFn: () => calculateMetrics(debouncedInput),
    staleTime: 60_000,
  });

  // Mirror into the store so other components that read state.metrics keep working
  useEffect(() => {
    if (metrics) setMetrics(metrics);
  }, [metrics, setMetrics]);

  const items: InfoItem[] = useMemo(() => {
    if (!metrics) return [];
    return [
      {
        label: "Half-Life",
        value: metrics.half_life.toFixed(2),
        unit: "h",
        tooltip: "Time for concentration to reduce by 50%",
      },
      {
        label: "Clearance (CL)",
        value: metrics.clearance.toFixed(3),
        unit: "L/h",
        tooltip: "Rate of drug elimination",
      },
      {
        label: "Volume of Distribution (Vd)",
        value: metrics.volume_of_distribution.toFixed(1),
        unit: "L",
        tooltip: "Theoretical volume drug distributes into",
      },
      {
        label: "Elimination Rate (ke)",
        value: metrics.elimination_rate.toFixed(4),
        unit: "h⁻¹",
        tooltip: "First-order elimination rate constant",
      },
      {
        label: "Absorption Rate (ka)",
        value: metrics.absorption_rate.toFixed(3),
        unit: "h⁻¹",
        tooltip: "First-order absorption rate constant",
      },
      {
        label: "Tmax Estimate",
        value: metrics.tmax_estimated.toFixed(2),
        unit: "h",
        tooltip: "Estimated time to maximum concentration",
      },
      {
        label: "CL/Vd Relationship",
        value: metrics.cl_vd_ratio.toFixed(4),
        unit: "h⁻¹",
        tooltip: "ke = CL/Vd validation",
      },
      {
        label: "Bioavailability",
        value: (metrics.bioavailability * 100).toFixed(0),
        unit: "%",
        tooltip: "Estimated absolute bioavailability",
      },
    ];
  }, [metrics]);

  if (!metrics) {
    return (
      <div className="bg-gray-50 dark:bg-gray-800 p-6 rounded-lg border border-gray-200 dark:border-gray-700">
        <div className="text-center text-gray-500 dark:text-gray-400">Calculating metrics...</div>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-950/30 dark:to-indigo-950/30 border border-blue-200 dark:border-blue-900 p-6 rounded-lg shadow-md">
      <h3 className="font-bold text-blue-900 dark:text-blue-200 mb-4 flex items-center gap-2">
        📊 Real-Time PK Calculations
      </h3>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {items.map((item) => (
          <div
            key={item.label}
            className="bg-white dark:bg-gray-900 p-3 rounded-lg border border-blue-100 dark:border-blue-900/40 hover:border-blue-300 dark:hover:border-blue-700 transition-all cursor-help group relative"
            title={item.tooltip}
          >
            <div className="text-xs font-semibold text-gray-600 dark:text-gray-400 mb-1 group-hover:text-blue-700 dark:group-hover:text-blue-300">
              {item.label}
            </div>
            <div className="text-lg font-bold text-blue-900 dark:text-blue-100">
              {item.value}
              <span className="text-xs ml-1 text-gray-500 dark:text-gray-400">{item.unit}</span>
            </div>
            {item.tooltip && (
              <div className="absolute bottom-full left-0 mb-2 w-48 bg-gray-900 dark:bg-gray-700 text-white text-xs p-2 rounded opacity-0 group-hover:opacity-100 transition-opacity z-10 pointer-events-none">
                {item.tooltip}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
