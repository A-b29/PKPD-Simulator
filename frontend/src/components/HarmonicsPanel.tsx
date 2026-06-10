"use client";

import React from "react";
import { useSimulationStore } from "@/store/simulationStore";

export const HarmonicsPanel: React.FC = () => {
  const params = useSimulationStore((state) => state.params);
  const setParams = useSimulationStore((state) => state.setParams);

  return (
    <div className="bg-gradient-to-br from-purple-50 to-pink-50 p-6 rounded-lg shadow-md border border-purple-200">
      <h2 className="text-lg font-bold text-purple-900 mb-6 flex items-center gap-2">
        <span>🌊</span> Harmonic Parameter Modulation
      </h2>

      <p className="text-sm text-purple-700 mb-6">
        Add time-varying sinusoidal fluctuations to absorption and elimination parameters to model physiological rhythms
      </p>

      {/* Ka Harmonics */}
      <div className="mb-8 pb-6 border-b border-purple-200">
        <div className="flex items-center gap-3 mb-4">
          <input
            type="checkbox"
            id="ka_harmonic"
            checked={params.ka_harmonic}
            onChange={(e) => setParams({ ka_harmonic: e.target.checked })}
            className="w-5 h-5 text-purple-600 cursor-pointer"
          />
          <label htmlFor="ka_harmonic" className="text-md font-semibold text-purple-900 cursor-pointer">
            Harmonic Absorption (ka)
          </label>
        </div>

        {params.ka_harmonic && (
          <div className="grid grid-cols-2 gap-4 ml-8">
            <div>
              <label className="block text-sm font-medium text-purple-700 mb-2">
                Amplitude: <span className="text-purple-600 font-bold">{(params.ka_harmonic_amplitude * 100).toFixed(0)}%</span>
              </label>
              <input
                type="range"
                min="0"
                max="0.5"
                step="0.01"
                value={params.ka_harmonic_amplitude}
                onChange={(e) => setParams({ ka_harmonic_amplitude: parseFloat(e.target.value) })}
                className="w-full h-2 bg-purple-300 rounded-lg"
              />
              <p className="text-xs text-gray-500 mt-1">Variation factor: 0-50%</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-purple-700 mb-2">
                Frequency: <span className="text-purple-600 font-bold">{params.ka_harmonic_frequency.toFixed(2)} cycles/h</span>
              </label>
              <input
                type="range"
                min="0.01"
                max="0.5"
                step="0.01"
                value={params.ka_harmonic_frequency}
                onChange={(e) => setParams({ ka_harmonic_frequency: parseFloat(e.target.value) })}
                className="w-full h-2 bg-purple-300 rounded-lg"
              />
              <p className="text-xs text-gray-500 mt-1">Period: {(1 / params.ka_harmonic_frequency).toFixed(1)} hours</p>
            </div>
          </div>
        )}
      </div>

      {/* Ke Harmonics */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-4">
          <input
            type="checkbox"
            id="ke_harmonic"
            checked={params.ke_harmonic}
            onChange={(e) => setParams({ ke_harmonic: e.target.checked })}
            className="w-5 h-5 text-purple-600 cursor-pointer"
          />
          <label htmlFor="ke_harmonic" className="text-md font-semibold text-purple-900 cursor-pointer">
            Harmonic Elimination (ke)
          </label>
        </div>

        {params.ke_harmonic && (
          <div className="grid grid-cols-2 gap-4 ml-8">
            <div>
              <label className="block text-sm font-medium text-purple-700 mb-2">
                Amplitude: <span className="text-purple-600 font-bold">{(params.ke_harmonic_amplitude * 100).toFixed(0)}%</span>
              </label>
              <input
                type="range"
                min="0"
                max="0.5"
                step="0.01"
                value={params.ke_harmonic_amplitude}
                onChange={(e) => setParams({ ke_harmonic_amplitude: parseFloat(e.target.value) })}
                className="w-full h-2 bg-purple-300 rounded-lg"
              />
              <p className="text-xs text-gray-500 mt-1">Variation factor: 0-50%</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-purple-700 mb-2">
                Frequency: <span className="text-purple-600 font-bold">{params.ke_harmonic_frequency.toFixed(2)} cycles/h</span>
              </label>
              <input
                type="range"
                min="0.01"
                max="0.5"
                step="0.01"
                value={params.ke_harmonic_frequency}
                onChange={(e) => setParams({ ke_harmonic_frequency: parseFloat(e.target.value) })}
                className="w-full h-2 bg-purple-300 rounded-lg"
              />
              <p className="text-xs text-gray-500 mt-1">Period: {(1 / params.ke_harmonic_frequency).toFixed(1)} hours</p>
            </div>
          </div>
        )}
      </div>

      <div className="bg-purple-100 p-4 rounded border border-purple-300 text-sm text-purple-800">
        <p className="font-semibold mb-2">💡 Common Use Cases:</p>
        <ul className="list-disc list-inside space-y-1 text-xs">
          <li>Circadian rhythm effects on drug absorption/elimination</li>
          <li>Ultradian rhythms (12-hour cycles)</li>
          <li>Variable GI motility affecting oral bioavailability</li>
        </ul>
      </div>
    </div>
  );
};
