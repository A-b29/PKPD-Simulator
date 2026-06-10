"use client";

import React, { useMemo } from "react";
import { useMutation } from "@tanstack/react-query";
import { useSimulationStore } from "@/store/simulationStore";
import { simulate, APIError } from "@/lib/api";
import { calculatePKMetrics } from "@/lib/calculations";
import { validateSimulationParams, FieldIssue } from "@/lib/validation";
import { Play } from "lucide-react";

export const SimulationButton: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const setResult = useSimulationStore((state) => state.setResult);
  const setLoading = useSimulationStore((state) => state.setLoading);

  const validation = useMemo(() => validateSimulationParams(params), [params]);

  const mutation = useMutation({
    mutationFn: simulate,
    onMutate: () => setLoading(true),
    onSuccess: (result) => {
      setResult(result);
    },
    onSettled: () => setLoading(false),
  });

  const handleSimulate = () => {
    if (!validation.ok) return;
    mutation.mutate(validation.sanitized);
  };

  const errorMessage = (() => {
    const err = mutation.error;
    if (!err) return null;
    if (err instanceof APIError) return err.detail;
    if (err instanceof Error) return err.message;
    return "Simulation failed";
  })();

  const errors = validation.issues.filter((i) => i.severity === "error");
  const warnings = validation.issues.filter((i) => i.severity === "warning");

  return (
    <div>
      <button
        onClick={handleSimulate}
        disabled={mutation.isPending || !validation.ok}
        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 dark:disabled:bg-gray-600 text-white font-bold py-3 px-6 rounded-lg shadow-lg transition-all flex items-center justify-center gap-2"
        aria-disabled={mutation.isPending || !validation.ok}
      >
        <Play className="w-5 h-5" />
        {mutation.isPending ? "Running..." : "Run Simulation"}
      </button>

      {errors.length > 0 && <IssueList title="Fix before running" issues={errors} tone="error" />}
      {warnings.length > 0 && (
        <IssueList title="Will adjust on submit" issues={warnings} tone="warning" />
      )}

      {errorMessage && (
        <div className="mt-3 p-3 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 rounded-lg text-sm text-red-600 dark:text-red-300">
          <div className="font-semibold mb-1">Error:</div>
          {errorMessage}
        </div>
      )}
    </div>
  );
};

const IssueList: React.FC<{
  title: string;
  issues: FieldIssue[];
  tone: "error" | "warning";
}> = ({ title, issues, tone }) => {
  const tones = {
    error:
      "bg-red-50 dark:bg-red-950/40 border-red-200 dark:border-red-900 text-red-700 dark:text-red-300",
    warning:
      "bg-amber-50 dark:bg-amber-950/40 border-amber-200 dark:border-amber-900 text-amber-800 dark:text-amber-300",
  };
  return (
    <div className={`mt-3 p-3 border rounded-lg text-xs ${tones[tone]}`}>
      <div className="font-semibold mb-1">{title}</div>
      <ul className="list-disc pl-4 space-y-0.5">
        {issues.map((issue, idx) => (
          <li key={idx}>{issue.message}</li>
        ))}
      </ul>
    </div>
  );
};

export const PKMetricsDisplay: React.FC = () => {
  const result = useSimulationStore((state) => state.result);

  if (!result) {
    return (
      <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg text-gray-500 dark:text-gray-400 text-sm text-center">
        Run simulation to see PK metrics
      </div>
    );
  }

  const metrics = calculatePKMetrics(result);

  return (
    <div>
      <div className="grid grid-cols-2 gap-3">
        <Metric label="Cmax" value={`${metrics.cmax} µg/mL`} tone="blue" />
        <Metric label="AUC" value={`${metrics.auc} h·µg/mL`} tone="blue" />
        <Metric label="Half-life" value={`${metrics.half_life} h`} tone="green" />
        <Metric
          label="Duration"
          value={`${(parseFloat(metrics.half_life) * 3.3).toFixed(1)} h`}
          tone="green"
        />
      </div>
    </div>
  );
};

const Metric: React.FC<{ label: string; value: string; tone: "blue" | "green" }> = ({
  label,
  value,
  tone,
}) => {
  const tones = {
    blue: "bg-blue-50 dark:bg-blue-950/40 border-blue-200 dark:border-blue-900 text-blue-900 dark:text-blue-100",
    green:
      "bg-green-50 dark:bg-green-950/40 border-green-200 dark:border-green-900 text-green-900 dark:text-green-100",
  };
  const headers = {
    blue: "text-blue-700 dark:text-blue-300",
    green: "text-green-700 dark:text-green-300",
  };
  return (
    <div className={`p-4 rounded-lg border ${tones[tone]}`}>
      <div className={`text-xs font-medium mb-1 ${headers[tone]}`}>{label}</div>
      <div className="text-2xl font-bold">{value}</div>
    </div>
  );
};
