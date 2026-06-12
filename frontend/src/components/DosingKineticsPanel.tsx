"use client";

import React from "react";
import { useSimulationStore } from "@/store/simulationStore";

/**
 * Controls for multiple dosing (steady state) and nonlinear
 * Michaelis-Menten elimination.
 */
export const DosingKineticsPanel: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const setParams = useSimulationStore((state) => state.setParams);

  const isMM = params.elimination_model === "michaelis_menten";
  const nDoses = params.n_doses ?? 1;

  return (
    <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-md border border-gray-200 dark:border-gray-700">
      <h2 className="text-lg font-bold text-gray-900 dark:text-gray-100 mb-6">
        Dosing &amp; Elimination Kinetics
      </h2>

      {/* Multiple dosing */}
      <div className="mb-8">
        <h3 className="text-md font-semibold text-gray-800 dark:text-gray-200 mb-4">
          Multiple Dosing (Steady State)
        </h3>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Number of Doses:{" "}
            <span className="text-blue-600 dark:text-blue-400 font-semibold">{nDoses}</span>
          </label>
          <input
            type="range"
            min="1"
            max="30"
            value={nDoses}
            onChange={(e) => setParams({ n_doses: parseInt(e.target.value) })}
            className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-lg appearance-none cursor-pointer"
          />
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
            A single dose disables steady-state metrics.
          </p>
        </div>

        {nDoses > 1 && (
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Dosing Interval τ (h)
            </label>
            <input
              type="number"
              step="0.5"
              min="0.5"
              value={params.dosing_interval ?? 24}
              onChange={(e) =>
                setParams({ dosing_interval: parseFloat(e.target.value) || 0.5 })
              }
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded text-sm"
            />
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
              Set Duration ≥ doses × τ to capture steady state.
            </p>
          </div>
        )}
      </div>

      {/* Nonlinear elimination */}
      <div>
        <h3 className="text-md font-semibold text-gray-800 dark:text-gray-200 mb-4">
          Elimination Model
        </h3>

        <div className="mb-4">
          <select
            value={params.elimination_model ?? "linear"}
            onChange={(e) =>
              setParams({
                elimination_model: e.target.value as "linear" | "michaelis_menten",
                // Seed sensible MM defaults the first time it is enabled.
                ...(e.target.value === "michaelis_menten" && !params.vmax
                  ? { vmax: 5, km: 10 }
                  : {}),
              })
            }
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded-md text-sm"
          >
            <option value="linear">Linear (first-order)</option>
            <option value="michaelis_menten">Michaelis-Menten (saturable)</option>
          </select>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
            Saturable elimination models drugs like phenytoin, where exposure rises
            disproportionately with dose.
          </p>
        </div>

        {isMM && (
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-2">
                Vmax (µg/mL/h)
              </label>
              <input
                type="number"
                step="0.5"
                min="0"
                value={params.vmax ?? 0}
                onChange={(e) => setParams({ vmax: parseFloat(e.target.value) || 0 })}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-2">
                Km (µg/mL)
              </label>
              <input
                type="number"
                step="0.5"
                min="0"
                value={params.km ?? 0}
                onChange={(e) => setParams({ km: parseFloat(e.target.value) || 0 })}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100 rounded text-sm"
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
