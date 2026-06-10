"use client";

import React, { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { Drug } from "@/types";
import { fetchDrugs, APIError } from "@/lib/api";
import { useSimulationStore } from "@/store/simulationStore";

export const DrugSelector: React.FC = () => {
  const selectedDrug = useSimulationStore((state) => state.selectedDrug);
  const setSelectedDrug = useSimulationStore((state) => state.setSelectedDrug);

  const { data, isLoading, error, refetch, isFetching } = useQuery({
    queryKey: ["drugs"],
    queryFn: fetchDrugs,
    staleTime: 5 * 60 * 1000,
    refetchOnWindowFocus: false,
  });

  const drugs = useMemo<Drug[]>(
    () => (data ? (Object.values(data) as Drug[]) : []),
    [data]
  );

  if (isLoading) {
    return (
      <div>
        <label className="block text-sm font-semibold text-gray-700 dark:text-gray-200 mb-2">
          Select Drug
        </label>
        <div className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-gray-50 dark:bg-gray-800 text-gray-500 dark:text-gray-400 animate-pulse">
          Loading drugs...
        </div>
      </div>
    );
  }

  if (error || (data && drugs.length === 0)) {
    const errMsg =
      error instanceof APIError
        ? error.detail
        : error instanceof Error
          ? error.message
          : drugs.length === 0
            ? "No drugs found from API"
            : "Failed to load drugs";
    return (
      <div>
        <label className="block text-sm font-semibold text-gray-700 dark:text-gray-200 mb-2">
          Select Drug
        </label>
        <div className="w-full px-3 py-2 border border-red-300 dark:border-red-800 rounded-lg bg-red-50 dark:bg-red-950/40 text-red-600 dark:text-red-300 text-sm">
          <div className="font-semibold mb-1">⚠️ Connection Error</div>
          <div className="text-xs">{errMsg}</div>
          <button
            onClick={() => refetch()}
            disabled={isFetching}
            className="mt-2 px-2 py-1 bg-red-600 disabled:bg-red-400 text-white rounded text-xs hover:bg-red-700"
          >
            {isFetching ? "Retrying..." : "Retry"}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div>
      <label className="block text-sm font-semibold text-gray-700 dark:text-gray-200 mb-2">
        Select Drug
      </label>
      <select
        value={selectedDrug?.name || ""}
        onChange={(e) => {
          const drug = drugs.find((d) => d.name === e.target.value);
          if (drug) setSelectedDrug(drug);
        }}
        className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
      >
        <option value="">Choose a drug...</option>
        {drugs.map((drug) => (
          <option key={drug.name} value={drug.name}>
            {drug.name}
          </option>
        ))}
      </select>

      {selectedDrug && (
        <div className="mt-3 p-3 bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-900 rounded text-sm">
          <div className="font-semibold text-blue-900 dark:text-blue-100">{selectedDrug.name}</div>
          <div className="text-xs text-blue-800 dark:text-blue-200 mt-1">
            Vd: {selectedDrug.vd} L | CL: {selectedDrug.cl} L/h
          </div>
        </div>
      )}
    </div>
  );
};
