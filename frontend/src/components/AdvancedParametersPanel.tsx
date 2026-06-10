"use client";

import React from "react";
import { useSimulationStore } from "@/store/simulationStore";

export const AdvancedParametersPanel: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const setParams = useSimulationStore((state) => state.setParams);

  return (
    <div className="bg-white p-6 rounded-lg shadow-md border border-gray-200">
      <h2 className="text-lg font-bold text-gray-900 mb-6">Advanced Parameters</h2>

      {/* Compartment Configuration */}
      <div className="mb-8">
        <h3 className="text-md font-semibold text-gray-800 mb-4">Compartment Configuration</h3>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Number of Compartments
          </label>
          <input
            type="range"
            min="1"
            max="5"
            value={params.compartments}
            onChange={(e) => setParams({ compartments: parseInt(e.target.value) })}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
          />
          <div className="flex justify-between text-sm text-gray-500 mt-1">
            <span>1</span>
            <span className="text-blue-600 font-semibold">{params.compartments}</span>
            <span>5</span>
          </div>
        </div>

        {/* Inter-compartmental Rate Constants */}
        {params.compartments > 1 && (
          <div className="grid grid-cols-2 gap-4 mt-4">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-2">
                k12 (Central → Peripheral)
              </label>
              <input
                type="number"
                step="0.1"
                value={params.compartment_params?.k12 || 1.5}
                onChange={(e) =>
                  setParams({
                    compartment_params: {
                      ...params.compartment_params,
                      k12: parseFloat(e.target.value),
                    },
                  })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-2">
                k21 (Peripheral → Central)
              </label>
              <input
                type="number"
                step="0.1"
                value={params.compartment_params?.k21 || 0.5}
                onChange={(e) =>
                  setParams({
                    compartment_params: {
                      ...params.compartment_params,
                      k21: parseFloat(e.target.value),
                    },
                  })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded text-sm"
              />
            </div>
          </div>
        )}

        {params.compartments >= 3 && (
          <div className="grid grid-cols-2 gap-4 mt-4">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-2">
                k13 (Central → Deep)
              </label>
              <input
                type="number"
                step="0.1"
                value={params.compartment_params?.k13 || 0.8}
                onChange={(e) =>
                  setParams({
                    compartment_params: {
                      ...params.compartment_params,
                      k13: parseFloat(e.target.value),
                    },
                  })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-2">
                k31 (Deep → Central)
              </label>
              <input
                type="number"
                step="0.1"
                value={params.compartment_params?.k31 || 0.3}
                onChange={(e) =>
                  setParams({
                    compartment_params: {
                      ...params.compartment_params,
                      k31: parseFloat(e.target.value),
                    },
                  })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded text-sm"
              />
            </div>
          </div>
        )}
      </div>

      {/* Absorption Options */}
      {params.route === "Oral" && (
        <div className="mb-8">
          <h3 className="text-md font-semibold text-gray-800 mb-4">Absorption Profile</h3>

          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Absorption Type
            </label>
            <select
              value={params.absorption_type}
              onChange={(e) => setParams({ absorption_type: e.target.value as any })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
            >
              <option value="first_order">First Order</option>
              <option value="zero_order">Zero Order</option>
              <option value="transit">Transit Compartments</option>
            </select>
          </div>

          {params.absorption_type === "transit" && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Transit Compartments: <span className="text-blue-600 font-semibold">{params.n_transit}</span>
              </label>
              <input
                type="range"
                min="2"
                max="10"
                value={params.n_transit}
                onChange={(e) => setParams({ n_transit: parseInt(e.target.value) })}
                className="w-full h-2 bg-gray-200 rounded-lg"
              />
            </div>
          )}
        </div>
      )}

      {/* Post-Duration Settings */}
      <div>
        <h3 className="text-md font-semibold text-gray-800 mb-4">Post-Duration Analysis</h3>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Calculate concentration for: <span className="text-blue-600 font-semibold">{params.post_duration_hours} hours</span> after duration
          </label>
          <input
            type="range"
            min="1"
            max="120"
            value={params.post_duration_hours}
            onChange={(e) => setParams({ post_duration_hours: parseInt(e.target.value) })}
            className="w-full h-2 bg-gray-200 rounded-lg"
          />
        </div>
      </div>
    </div>
  );
};
