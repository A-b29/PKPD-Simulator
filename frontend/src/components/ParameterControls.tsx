"use client";

import React from "react";
import { useSimulationStore } from "@/store/simulationStore";

export const ParameterControls: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const setParams = useSimulationStore((state) => state.setParams);

  return (
    <div className="space-y-6">
      <div className="pb-2">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          Route
        </label>
        <select
          value={params.route}
          onChange={(e) =>
            setParams({ route: e.target.value as "IV" | "Oral" })
          }
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          <option value="IV">Intravenous (IV)</option>
          <option value="Oral">Oral</option>
        </select>
      </div>

      <div className="pb-2">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          Compartment Model
        </label>
        <select
          value={params.compartments}
          onChange={(e) =>
            setParams({ compartments: parseInt(e.target.value) as 1 | 2 | 3 })
          }
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          <option value={1}>1-Compartment</option>
          <option value={2}>2-Compartment</option>
          <option value={3}>3-Compartment</option>
        </select>
      </div>

      <div className="pb-3 bg-gray-50 p-3 rounded-lg">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          Dose (mg): <span className="text-blue-600">{params.dose.toFixed(0)}</span>
        </label>
        <input
          type="range"
          min={10}
          max={5000}
          step={10}
          value={params.dose}
          onChange={(e) => setParams({ dose: parseFloat(e.target.value) })}
          className="w-full"
        />
        <p className="text-xs text-gray-500 mt-1">Range: 10 - 5000 mg</p>
      </div>

      <div className="pb-3 bg-gray-50 p-3 rounded-lg">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          Volume of Distribution (Vd): <span className="text-blue-600">{params.vd.toFixed(1)} L</span>
        </label>
        <input
          type="range"
          min={0.1}
          max={500}
          step={1}
          value={params.vd}
          onChange={(e) => setParams({ vd: parseFloat(e.target.value) })}
          className="w-full"
        />
        <p className="text-xs text-gray-500 mt-1">Range: 0.1 - 500 L</p>
      </div>

      <div className="pb-3 bg-gray-50 p-3 rounded-lg">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          Clearance (CL): <span className="text-blue-600">{params.cl.toFixed(2)} L/h</span>
        </label>
        <input
          type="range"
          min={0.01}
          max={100}
          step={0.1}
          value={params.cl}
          onChange={(e) => setParams({ cl: parseFloat(e.target.value) })}
          className="w-full"
        />
        <p className="text-xs text-gray-500 mt-1">Range: 0.01 - 100 L/h</p>
      </div>

      <div className="pb-3 bg-gray-50 p-3 rounded-lg">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          Elimination Rate (ke): <span className="text-blue-600">{params.ke.toFixed(3)} h⁻¹</span>
        </label>
        <input
          type="range"
          min={0.001}
          max={2}
          step={0.01}
          value={params.ke}
          onChange={(e) => setParams({ ke: parseFloat(e.target.value) })}
          className="w-full"
        />
        <p className="text-xs text-gray-500 mt-1">Range: 0.001 - 2 h⁻¹ (Note: ke = CL/Vd)</p>
      </div>

      <div className="pb-3 bg-gray-50 p-3 rounded-lg">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          Elimination Delay (ke_tlag): <span className="text-blue-600">{params.ke_tlag.toFixed(2)} h</span>
        </label>
        <input
          type="range"
          min={0}
          max={4}
          step={0.1}
          value={params.ke_tlag}
          onChange={(e) => setParams({ ke_tlag: parseFloat(e.target.value) })}
          className="w-full"
        />
        <p className="text-xs text-gray-500 mt-1">Delay before elimination starts: 0 - 4 h</p>
      </div>

      {params.route === "Oral" && (
        <>
          <div className="pb-3 bg-gray-50 p-3 rounded-lg">
            <label className="text-sm font-semibold text-gray-700 mb-2 block">
              Absorption Rate (ka): <span className="text-blue-600">{params.ka.toFixed(2)} h⁻¹</span>
            </label>
            <input
              type="range"
              min={0.1}
              max={5}
              step={0.1}
              value={params.ka}
              onChange={(e) => setParams({ ka: parseFloat(e.target.value) })}
              className="w-full"
            />
            <p className="text-xs text-gray-500 mt-1">Range: 0.1 - 5 h⁻¹</p>
          </div>

          <div className="pb-3 bg-gray-50 p-3 rounded-lg">
            <label className="text-sm font-semibold text-gray-700 mb-2 block">
              Lag Time (tlag): <span className="text-blue-600">{params.tlag.toFixed(2)} h</span>
            </label>
            <input
              type="range"
              min={0}
              max={4}
              step={0.1}
              value={params.tlag}
              onChange={(e) => setParams({ tlag: parseFloat(e.target.value) })}
              className="w-full"
            />
            <p className="text-xs text-gray-500 mt-1">Range: 0 - 4 h</p>
          </div>
        </>
      )}

      <div className="pb-2">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          PD Model
        </label>
        <select
          value={params.pd_model}
          onChange={(e) => setParams({ pd_model: e.target.value as any })}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          <option value="none">None</option>
          <option value="emax">Direct Emax</option>
          <option value="sigmoidal">Sigmoidal Emax</option>
          <option value="indirect">Indirect Response</option>
          <option value="dose_response">Dose-Response</option>
        </select>
      </div>

      {params.pd_model !== "none" && (
        <div className="bg-blue-50 p-4 rounded-lg border border-blue-200 space-y-4">
          <h3 className="font-semibold text-blue-900">PD Model Parameters</h3>

          <div className="pb-3">
            <label className="text-sm font-semibold text-gray-700 mb-2 block">
              Emax (Max Effect): <span className="text-blue-600">{params.emax.toFixed(1)}</span>
            </label>
            <input
              type="range"
              min={0}
              max={500}
              step={5}
              value={params.emax}
              onChange={(e) => setParams({ emax: parseFloat(e.target.value) })}
              className="w-full"
            />
          </div>

          <div className="pb-3">
            <label className="text-sm font-semibold text-gray-700 mb-2 block">
              EC50 (Conc @ 50% Emax): <span className="text-blue-600">{params.ec50.toFixed(2)}</span>
            </label>
            <input
              type="range"
              min={0.1}
              max={100}
              step={0.5}
              value={params.ec50}
              onChange={(e) => setParams({ ec50: parseFloat(e.target.value) })}
              className="w-full"
            />
          </div>

          {params.pd_model === "sigmoidal" && (
            <div className="pb-3">
              <label className="text-sm font-semibold text-gray-700 mb-2 block">
                Hill Coefficient (γ): <span className="text-blue-600">{params.gamma.toFixed(2)}</span>
              </label>
              <input
                type="range"
                min={0.5}
                max={4}
                step={0.1}
                value={params.gamma}
                onChange={(e) => setParams({ gamma: parseFloat(e.target.value) })}
                className="w-full"
              />
              <p className="text-xs text-gray-500 mt-1">Controls steepness of response curve</p>
            </div>
          )}

          {params.pd_model === "indirect" && (
            <>
              <div className="pb-3">
                <label className="text-sm font-semibold text-gray-700 mb-2 block">
                  Kin (Input Rate): <span className="text-blue-600">{params.kin.toFixed(3)}</span>
                </label>
                <input
                  type="range"
                  min={0.01}
                  max={1}
                  step={0.01}
                  value={params.kin}
                  onChange={(e) => setParams({ kin: parseFloat(e.target.value) })}
                  className="w-full"
                />
              </div>

              <div className="pb-3">
                <label className="text-sm font-semibold text-gray-700 mb-2 block">
                  Kout (Output Rate): <span className="text-blue-600">{params.kout.toFixed(3)}</span>
                </label>
                <input
                  type="range"
                  min={0.01}
                  max={1}
                  step={0.01}
                  value={params.kout}
                  onChange={(e) => setParams({ kout: parseFloat(e.target.value) })}
                  className="w-full"
                />
              </div>
            </>
          )}

          <div className="pb-3">
            <label className="text-sm font-semibold text-gray-700 mb-2 block">
              E0 (Baseline Effect): <span className="text-blue-600">{params.e0.toFixed(1)}</span>
            </label>
            <input
              type="range"
              min={0}
              max={200}
              step={5}
              value={params.e0}
              onChange={(e) => setParams({ e0: parseFloat(e.target.value) })}
              className="w-full"
            />
          </div>
        </div>
      )}

      <div className="pb-3 bg-gray-50 p-3 rounded-lg">
        <label className="text-sm font-semibold text-gray-700 mb-2 block">
          Duration: <span className="text-blue-600">{params.duration} h</span>
        </label>
        <input
          type="range"
          min={1}
          max={168}
          step={1}
          value={params.duration}
          onChange={(e) => setParams({ duration: parseFloat(e.target.value) })}
          className="w-full"
        />
        <p className="text-xs text-gray-500 mt-1">Range: 1 - 168 hours (1 week)</p>
      </div>
    </div>
  );
};
