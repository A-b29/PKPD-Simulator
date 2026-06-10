"use client";

import React from "react";
import { useSimulationStore } from "@/store/simulationStore";
import { SimulationParams } from "@/types";

const PRESETS: Array<{ name: string; description: string; params: Partial<SimulationParams> }> = [
  {
    name: "Fast Elimination",
    description: "High clearance, short half-life",
    params: {
      ke: 0.8,
      cl: 30,
      vd: 50,
      duration: 24,
    },
  },
  {
    name: "Slow Elimination",
    description: "Low clearance, long half-life",
    params: {
      ke: 0.1,
      cl: 2,
      vd: 100,
      duration: 168,
    },
  },
  {
    name: "Highly Protein-Bound",
    description: "High Vd, moderate clearance",
    params: {
      vd: 300,
      cl: 15,
      ke: 0.05,
    },
  },
  {
    name: "Rapidly Absorbed (Oral)",
    description: "Fast oral absorption profile",
    params: {
      route: "Oral",
      ka: 2.5,
      tlag: 0.2,
      absorption_type: "first_order",
    },
  },
  {
    name: "Slowly Absorbed (Oral)",
    description: "Slow oral absorption, transit model",
    params: {
      route: "Oral",
      ka: 0.5,
      tlag: 1.0,
      absorption_type: "transit",
      n_transit: 8,
    },
  },
  {
    name: "Multi-Compartment",
    description: "2-compartment model with peripheral distribution",
    params: {
      compartments: 2,
      vd: 50,
      cl: 5,
      compartment_params: { k12: 1.5, k21: 0.5 },
    },
  },
  {
    name: "Direct Emax Response",
    description: "Direct pharmacodynamic effect model",
    params: {
      pd_model: "emax",
      emax: 100,
      ec50: 10,
      e0: 0,
    },
  },
];

export const PresetSelector: React.FC = () => {
  const setParams = useSimulationStore((state) => state.setParams);

  const handlePresetSelect = (preset: (typeof PRESETS)[0]) => {
    setParams(preset.params);
  };

  return (
    <div className="bg-gradient-to-r from-emerald-50 to-teal-50 border border-emerald-200 p-6 rounded-lg shadow-md">
      <h3 className="font-bold text-emerald-900 mb-4 flex items-center gap-2">
        🎯 Parameter Presets
      </h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
        {PRESETS.map((preset) => (
          <button
            key={preset.name}
            onClick={() => handlePresetSelect(preset)}
            className="p-3 text-left bg-white border border-emerald-300 rounded-lg hover:bg-emerald-100 hover:border-emerald-500 transition-all shadow-sm group"
          >
            <div className="font-semibold text-emerald-800 group-hover:text-emerald-900">
              {preset.name}
            </div>
            <div className="text-xs text-gray-600 group-hover:text-gray-700">
              {preset.description}
            </div>
          </button>
        ))}
      </div>
      <p className="text-xs text-gray-600 mt-3 italic">
        💡 Click any preset to quickly apply predefined pharmacokinetic profiles
      </p>
    </div>
  );
};
