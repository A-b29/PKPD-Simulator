"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Save, Trash2, RotateCcw, Clock } from "lucide-react";
import { useSimulationStore } from "@/store/simulationStore";
import {
  fetchHistory,
  fetchHistoryItem,
  saveSimulation,
  deleteHistory,
} from "@/lib/api";
import { SimulationParams, SimulationRecordSummary, SimulationResult } from "@/types";

export const SimulationHistoryPanel: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const result = useSimulationStore((state) => state.result);
  const selectedDrug = useSimulationStore((state) => state.selectedDrug);
  const setParams = useSimulationStore((state) => state.setParams);
  const setResult = useSimulationStore((state) => state.setResult);

  const [records, setRecords] = useState<SimulationRecordSummary[]>([]);
  const [label, setLabel] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async () => {
    try {
      setRecords(await fetchHistory());
      setError(null);
    } catch {
      setError("Could not load saved simulations. Is the backend running?");
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const handleSave = async () => {
    if (!result) return;
    setBusy(true);
    try {
      await saveSimulation(params, result, label || "Untitled run", selectedDrug?.name ?? "");
      setLabel("");
      await refresh();
    } catch {
      setError("Failed to save simulation.");
    } finally {
      setBusy(false);
    }
  };

  const handleLoad = async (id: number) => {
    try {
      const record = await fetchHistoryItem(id);
      setParams(record.parameters as Partial<SimulationParams>);
      setResult(record.results as SimulationResult);
    } catch {
      setError("Failed to load simulation.");
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await deleteHistory(id);
      await refresh();
    } catch {
      setError("Failed to delete simulation.");
    }
  };

  return (
    <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-md border border-gray-200 dark:border-gray-700">
      <h2 className="text-lg font-bold text-gray-900 dark:text-gray-100 mb-2 flex items-center gap-2">
        <Clock className="w-5 h-5" /> Saved Simulations
      </h2>
      <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
        Persist runs to the backend database and reload them later.
      </p>

      {error && (
        <div className="mb-4 text-sm text-red-700 dark:text-red-300 bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-800 rounded p-3">
          {error}
        </div>
      )}

      <div className="flex flex-col sm:flex-row gap-2 mb-6">
        <input
          type="text"
          value={label}
          onChange={(e) => setLabel(e.target.value)}
          placeholder="Label for this run"
          className="flex-1 px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded text-sm"
        />
        <button
          onClick={handleSave}
          disabled={!result || busy}
          className="px-4 py-2 bg-green-600 text-white rounded-md font-semibold disabled:opacity-50 hover:bg-green-700 transition flex items-center justify-center gap-2"
        >
          <Save className="w-4 h-4" />
          {busy ? "Saving…" : "Save current"}
        </button>
      </div>

      {!result && (
        <p className="text-xs text-gray-500 dark:text-gray-400 mb-4">
          Run a simulation first to enable saving.
        </p>
      )}

      {records.length === 0 ? (
        <p className="text-sm text-gray-500 dark:text-gray-400">No saved simulations yet.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 dark:text-gray-400 border-b border-gray-200 dark:border-gray-700">
                <th className="py-2 pr-3">Label</th>
                <th className="py-2 pr-3">Drug</th>
                <th className="py-2 pr-3">Cmax</th>
                <th className="py-2 pr-3">AUC</th>
                <th className="py-2 pr-3">Saved</th>
                <th className="py-2" />
              </tr>
            </thead>
            <tbody>
              {records.map((r) => (
                <tr
                  key={r.id}
                  className="border-b border-gray-100 dark:border-gray-800 text-gray-800 dark:text-gray-200"
                >
                  <td className="py-2 pr-3 font-medium">{r.label || "Untitled"}</td>
                  <td className="py-2 pr-3">{r.drug_name || "—"}</td>
                  <td className="py-2 pr-3">{r.cmax != null ? r.cmax.toFixed(2) : "—"}</td>
                  <td className="py-2 pr-3">{r.auc != null ? r.auc.toFixed(1) : "—"}</td>
                  <td className="py-2 pr-3 whitespace-nowrap text-xs text-gray-500 dark:text-gray-400">
                    {new Date(r.created_at).toLocaleString()}
                  </td>
                  <td className="py-2 flex items-center gap-2">
                    <button
                      onClick={() => handleLoad(r.id)}
                      title="Load"
                      className="text-blue-600 dark:text-blue-400 hover:underline flex items-center gap-1"
                    >
                      <RotateCcw className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleDelete(r.id)}
                      title="Delete"
                      className="text-red-600 dark:text-red-400 hover:underline flex items-center gap-1"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
