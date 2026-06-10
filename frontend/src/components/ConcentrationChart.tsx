"use client";

import React, { useState, useEffect, useMemo } from "react";
import { SimulationResult, Drug } from "@/types";
import { Plot } from "@/components/LazyPlot";

interface ConcentrationChartProps {
  result: SimulationResult | null;
  drug: Drug | null;
  loading: boolean;
}

type YScale = "linear" | "log";

export const ConcentrationChart: React.FC<ConcentrationChartProps> = ({
  result,
  drug,
  loading,
}) => {
  const [isClient, setIsClient] = useState(false);
  const [yScale, setYScale] = useState<YScale>("linear");
  const [showWindow, setShowWindow] = useState(true);

  useEffect(() => {
    setIsClient(true);
  }, []);

  const therapeuticMin = drug?.therapeutic_min;
  const therapeuticMax = drug?.therapeutic_max;
  const toxicThreshold = drug?.toxic_threshold;
  const hasWindow =
    showWindow &&
    typeof therapeuticMin === "number" &&
    typeof therapeuticMax === "number" &&
    therapeuticMax > therapeuticMin;

  const { data, layout } = useMemo(() => {
    if (!result) return { data: [] as any[], layout: {} as any };

    const concentrationTrace = {
      x: result.time,
      y: result.concentration,
      type: "scatter",
      mode: "lines",
      name: "Concentration",
      line: { color: "#0284c7", width: 3 },
      hovertemplate:
        "<b>Time:</b> %{x:.2f} h<br><b>Concentration:</b> %{y:.3f} µg/mL<extra></extra>",
    };

    const effectTrace =
      result.effect && result.effect.length > 0
        ? {
            x: result.time,
            y: result.effect,
            type: "scatter",
            mode: "lines",
            name: "Effect",
            line: { color: "#dc2626", width: 2.5 },
            yaxis: "y2",
            hovertemplate:
              "<b>Time:</b> %{x:.2f} h<br><b>Effect:</b> %{y:.2f}<extra></extra>",
          }
        : null;

    const traces: any[] = [concentrationTrace];
    if (effectTrace) traces.push(effectTrace);

    const maxC = Math.max(...result.concentration, 0);
    const minPositive =
      result.concentration.find((v) => v > 0) ?? Math.max(maxC * 1e-3, 1e-3);
    const yMin = yScale === "log" ? Math.max(minPositive / 2, 1e-4) : 0;
    const yMax =
      Math.max(
        maxC,
        toxicThreshold ?? 0,
        therapeuticMax ?? 0
      ) * 1.1 || maxC * 1.1;

    const shapes: any[] = [];
    if (hasWindow) {
      shapes.push({
        type: "rect",
        xref: "paper",
        yref: "y",
        x0: 0,
        x1: 1,
        y0: therapeuticMin,
        y1: therapeuticMax,
        fillcolor: "rgba(16, 185, 129, 0.10)",
        line: { width: 0 },
        layer: "below",
      });
    }
    if (showWindow && typeof toxicThreshold === "number") {
      shapes.push({
        type: "rect",
        xref: "paper",
        yref: "y",
        x0: 0,
        x1: 1,
        y0: toxicThreshold,
        y1: Math.max(yMax, toxicThreshold * 1.2),
        fillcolor: "rgba(239, 68, 68, 0.10)",
        line: { width: 0 },
        layer: "below",
      });
      shapes.push({
        type: "line",
        xref: "paper",
        yref: "y",
        x0: 0,
        x1: 1,
        y0: toxicThreshold,
        y1: toxicThreshold,
        line: { color: "#dc2626", width: 1.5, dash: "dash" },
        layer: "below",
      });
    }

    const annotations: any[] = [];
    if (hasWindow) {
      annotations.push({
        xref: "paper",
        yref: "y",
        x: 0.99,
        y: (therapeuticMin! + therapeuticMax!) / 2,
        xanchor: "right",
        showarrow: false,
        text: "Therapeutic window",
        font: { size: 10, color: "#047857" },
        bgcolor: "rgba(255,255,255,0.6)",
      });
    }
    if (showWindow && typeof toxicThreshold === "number") {
      annotations.push({
        xref: "paper",
        yref: "y",
        x: 0.01,
        y: toxicThreshold,
        xanchor: "left",
        yanchor: "bottom",
        showarrow: false,
        text: `Toxic ≥ ${toxicThreshold}`,
        font: { size: 10, color: "#b91c1c" },
        bgcolor: "rgba(255,255,255,0.6)",
      });
    }

    const yAxis: any = {
      title: "Concentration (µg/mL)",
      gridcolor: "#e5e7eb",
      type: yScale,
      autorange: false,
      range:
        yScale === "log"
          ? [Math.log10(yMin), Math.log10(Math.max(yMax, yMin * 10))]
          : [yMin, yMax],
    };

    const builtLayout: any = {
      title: { text: "", font: { size: 14 } },
      xaxis: { title: "Time (hours)", gridcolor: "#e5e7eb" },
      yaxis: yAxis,
      ...(effectTrace && {
        yaxis2: {
          title: "Effect",
          overlaying: "y",
          side: "right",
          gridcolor: "rgba(0, 0, 0, 0)",
          range: [
            0,
            Math.max(100, Math.max(...(result.effect || [0]))) * 1.1,
          ],
        },
      }),
      hovermode: "x unified",
      plot_bgcolor: "#f9fafb",
      paper_bgcolor: "white",
      font: { family: "system-ui, -apple-system, sans-serif", size: 12 },
      margin: { l: 70, r: effectTrace ? 70 : 20, t: 30, b: 60 },
      showlegend: true,
      legend: { x: 0.02, y: 0.98, bgcolor: "rgba(255, 255, 255, 0.8)" },
      shapes,
      annotations,
    };

    return { data: traces, layout: builtLayout };
  }, [result, yScale, hasWindow, showWindow, therapeuticMin, therapeuticMax, toxicThreshold]);

  if (!isClient) {
    return (
      <div className="w-full h-96 flex items-center justify-center bg-gray-50 dark:bg-gray-800 rounded">
        <div className="animate-pulse text-gray-500 dark:text-gray-400">Loading chart...</div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="w-full h-96 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="w-full h-96 flex items-center justify-center bg-gray-50 dark:bg-gray-800 rounded text-gray-500 dark:text-gray-400">
        <p>Select parameters and click &quot;Simulate&quot; to visualize results</p>
      </div>
    );
  }

  const config = {
    responsive: true,
    displayModeBar: true,
    displaylogo: false,
    modeBarButtonsToRemove: ["select2d", "lasso2d"],
  };

  return (
    <div className="w-full bg-white dark:bg-gray-900 rounded-lg shadow-md p-4 border border-gray-200 dark:border-gray-700">
      {/* Chart controls */}
      <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div className="flex items-center gap-2">
          <span className="text-xs font-medium text-gray-600 dark:text-gray-300">Y-Axis:</span>
          <div className="inline-flex rounded-md border border-gray-300 dark:border-gray-600 overflow-hidden">
            <button
              type="button"
              onClick={() => setYScale("linear")}
              className={`px-3 py-1 text-xs font-semibold transition ${
                yScale === "linear"
                  ? "bg-blue-600 text-white"
                  : "bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-200 hover:bg-gray-50 dark:hover:bg-gray-700"
              }`}
              aria-pressed={yScale === "linear"}
            >
              Linear
            </button>
            <button
              type="button"
              onClick={() => setYScale("log")}
              className={`px-3 py-1 text-xs font-semibold transition ${
                yScale === "log"
                  ? "bg-blue-600 text-white"
                  : "bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-200 hover:bg-gray-50 dark:hover:bg-gray-700"
              }`}
              aria-pressed={yScale === "log"}
            >
              Log
            </button>
          </div>
        </div>
        {drug && (
          <label className="flex items-center gap-2 text-xs text-gray-600 dark:text-gray-300 select-none cursor-pointer">
            <input
              type="checkbox"
              checked={showWindow}
              onChange={(e) => setShowWindow(e.target.checked)}
              className="h-3.5 w-3.5"
            />
            Therapeutic/Toxic overlay
          </label>
        )}
      </div>

      {/* PK metrics chips */}
      <div className="mb-4 grid grid-cols-2 sm:grid-cols-4 gap-2 text-sm">
        <div className="bg-blue-50 dark:bg-blue-950/40 p-2 rounded border border-blue-200 dark:border-blue-900">
          <span className="text-blue-700 dark:text-blue-300 font-semibold">Cmax: </span>
          <span className="text-blue-900 dark:text-blue-100">{result.cmax.toFixed(2)} µg/mL</span>
        </div>
        <div className="bg-green-50 dark:bg-green-950/40 p-2 rounded border border-green-200 dark:border-green-900">
          <span className="text-green-700 dark:text-green-300 font-semibold">AUC: </span>
          <span className="text-green-900 dark:text-green-100">{result.auc.toFixed(1)} h·µg/mL</span>
        </div>
        <div className="bg-purple-50 dark:bg-purple-950/40 p-2 rounded border border-purple-200 dark:border-purple-900">
          <span className="text-purple-700 dark:text-purple-300 font-semibold">Tmax: </span>
          <span className="text-purple-900 dark:text-purple-100">{result.tmax.toFixed(2)} h</span>
        </div>
        <div className="bg-orange-50 dark:bg-orange-950/40 p-2 rounded border border-orange-200 dark:border-orange-900">
          <span className="text-orange-700 dark:text-orange-300 font-semibold">t½: </span>
          <span className="text-orange-900 dark:text-orange-100">{result.half_life.toFixed(2)} h</span>
        </div>
      </div>

      <div className="w-full" style={{ height: "420px" }}>
        <Plot
          data={data as any}
          layout={layout as any}
          config={config as any}
          style={{ width: "100%", height: "100%" }}
        />
      </div>

      {drug && typeof toxicThreshold === "number" && result.cmax > toxicThreshold && (
        <div className="mt-3 text-xs px-3 py-2 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 text-red-700 dark:text-red-300 rounded">
          ⚠️ Cmax ({result.cmax.toFixed(2)}) exceeds the toxic threshold ({toxicThreshold}).
        </div>
      )}
      {drug && typeof therapeuticMin === "number" && result.cmax < therapeuticMin && (
        <div className="mt-3 text-xs px-3 py-2 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900 text-amber-800 dark:text-amber-300 rounded">
          ℹ️ Cmax ({result.cmax.toFixed(2)}) is below the therapeutic minimum ({therapeuticMin}).
        </div>
      )}
    </div>
  );
};
