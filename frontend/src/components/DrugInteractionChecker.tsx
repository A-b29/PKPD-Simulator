"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, ShieldCheck } from "lucide-react";
import { fetchDrugNames, checkInteractions } from "@/lib/api";
import { DrugInteraction, InteractionCheckResult } from "@/types";

const prettify = (key: string) =>
  key
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());

const SEVERITY_STYLES: Record<string, string> = {
  major: "bg-red-50 dark:bg-red-950/30 border-red-400 text-red-900 dark:text-red-200",
  moderate:
    "bg-amber-50 dark:bg-amber-950/30 border-amber-400 text-amber-900 dark:text-amber-200",
  minor: "bg-blue-50 dark:bg-blue-950/30 border-blue-400 text-blue-900 dark:text-blue-200",
};

const SEVERITY_BADGE: Record<string, string> = {
  major: "bg-red-600",
  moderate: "bg-amber-500",
  minor: "bg-blue-500",
};

export const DrugInteractionChecker: React.FC = () => {
  const [drugKeys, setDrugKeys] = useState<string[]>([]);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [result, setResult] = useState<InteractionCheckResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchDrugNames()
      .then((names) => setDrugKeys([...names].sort()))
      .catch(() => setError("Could not load the drug list."));
  }, []);

  const toggle = (key: string) => {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
    setResult(null);
  };

  const runCheck = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await checkInteractions([...selected]);
      setResult(res);
    } catch (e) {
      setError("Interaction check failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-md border border-gray-200 dark:border-gray-700">
      <h2 className="text-lg font-bold text-gray-900 dark:text-gray-100 mb-2">
        Drug Interaction Checker
      </h2>
      <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
        Select two or more drugs to screen for documented interactions.
      </p>

      {error && (
        <div className="mb-4 text-sm text-red-700 dark:text-red-300 bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-800 rounded p-3">
          {error}
        </div>
      )}

      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2 max-h-64 overflow-y-auto p-1 mb-4 border border-gray-100 dark:border-gray-800 rounded">
        {drugKeys.map((key) => {
          const checked = selected.has(key);
          return (
            <label
              key={key}
              className={`flex items-center gap-2 px-2 py-1.5 rounded cursor-pointer text-sm ${
                checked
                  ? "bg-blue-100 dark:bg-blue-900/40 text-blue-900 dark:text-blue-200"
                  : "hover:bg-gray-50 dark:hover:bg-gray-800 text-gray-700 dark:text-gray-300"
              }`}
            >
              <input
                type="checkbox"
                checked={checked}
                onChange={() => toggle(key)}
                className="accent-blue-600"
              />
              {prettify(key)}
            </label>
          );
        })}
      </div>

      <div className="flex items-center gap-3 mb-4">
        <button
          onClick={runCheck}
          disabled={selected.size < 2 || loading}
          className="px-4 py-2 bg-blue-600 text-white rounded-md font-semibold disabled:opacity-50 hover:bg-blue-700 transition"
        >
          {loading ? "Checking…" : "Check Interactions"}
        </button>
        <span className="text-sm text-gray-500 dark:text-gray-400">
          {selected.size} selected
        </span>
        {selected.size > 0 && (
          <button
            onClick={() => {
              setSelected(new Set());
              setResult(null);
            }}
            className="text-sm text-gray-500 dark:text-gray-400 underline"
          >
            Clear
          </button>
        )}
      </div>

      {result && (
        <div>
          {result.count === 0 ? (
            <div className="flex items-center gap-2 text-green-700 dark:text-green-300 bg-green-50 dark:bg-green-950/30 border border-green-200 dark:border-green-800 rounded p-4">
              <ShieldCheck className="w-5 h-5" />
              No documented interactions among the selected drugs.
            </div>
          ) : (
            <div className="space-y-3">
              <p className="text-sm font-semibold text-gray-700 dark:text-gray-300">
                {result.count} interaction{result.count > 1 ? "s" : ""} found
                {result.highest_severity && ` (highest: ${result.highest_severity})`}
              </p>
              {result.interactions.map((it: DrugInteraction, idx: number) => (
                <div
                  key={idx}
                  className={`border-l-4 rounded p-4 ${SEVERITY_STYLES[it.severity]}`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-bold flex items-center gap-2">
                      <AlertTriangle className="w-4 h-4" />
                      {prettify(it.drug_a)} + {prettify(it.drug_b)}
                    </span>
                    <span
                      className={`text-xs font-semibold text-white px-2 py-0.5 rounded ${SEVERITY_BADGE[it.severity]}`}
                    >
                      {it.severity.toUpperCase()}
                    </span>
                  </div>
                  <p className="text-sm">
                    <strong>Effect:</strong> {it.effect}
                  </p>
                  <p className="text-sm">
                    <strong>Mechanism:</strong> {it.mechanism}
                  </p>
                  <p className="text-sm">
                    <strong>Management:</strong> {it.management}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
