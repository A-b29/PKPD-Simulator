import { create } from "zustand";
import {
  SimulationParams,
  SimulationResult,
  Drug,
  PopulationSimulationResult,
  SensitivityAnalysisResult,
  SimulationComparison,
  MetricsCalculation,
} from "@/types";

interface SimulationStore {
  // Core simulation state
  params: SimulationParams;
  result: SimulationResult | null;
  loading: boolean;
  selectedDrug: Drug | null;

  // UI toggles still owned by the layout
  showAdvancedOptions: boolean;
  showHarmonics: boolean;

  // Heavy-analysis results (server data lives here; loading state is owned by mutations)
  populationResult: PopulationSimulationResult | null;
  sensitivityResult: SensitivityAnalysisResult | null;

  // Comparison list
  comparisons: SimulationComparison[];

  // Cached metrics (debounced query result)
  metrics: MetricsCalculation | null;

  // Population analysis configuration
  populationCVs: Record<string, number>;
  populationNSimulations: number;
  therapeuticMin: number;
  therapeuticMax: number;

  // Mutators
  setParams: (params: Partial<SimulationParams>) => void;
  setResult: (result: SimulationResult) => void;
  setLoading: (loading: boolean) => void;
  setSelectedDrug: (drug: Drug | null) => void;
  toggleAdvancedOptions: () => void;
  toggleHarmonics: () => void;

  setPopulationResult: (result: PopulationSimulationResult | null) => void;
  setSensitivityResult: (result: SensitivityAnalysisResult | null) => void;

  addComparison: (comparison: SimulationComparison) => void;
  removeComparison: (id: string) => void;
  clearComparisons: () => void;

  setMetrics: (metrics: MetricsCalculation | null) => void;
  setPopulationCVs: (cvs: Record<string, number>) => void;
  setPopulationNSimulations: (n: number) => void;
  setTherapeuticRange: (min: number, max: number) => void;
}

const defaultParams: SimulationParams = {
  dose: 1000,
  route: "IV",
  compartments: 1,
  vd: 50,
  cl: 5,
  ke: 0.1,
  ke_tlag: 0,
  ka: 1.5,
  tlag: 0,
  compartment_params: { k12: 1.5, k21: 0.5 },
  absorption_type: "first_order",
  n_transit: 4,
  duration: 48,
  time_points: 500,
  post_duration_hours: 24,
  pd_model: "emax",
  emax: 100,
  ec50: 10,
  gamma: 1,
  e0: 0,
  kin: 0.1,
  kout: 0.05,
  ka_harmonic: false,
  ka_harmonic_amplitude: 0.1,
  ka_harmonic_frequency: 0.1,
  ke_harmonic: false,
  ke_harmonic_amplitude: 0.1,
  ke_harmonic_frequency: 0.1,
  elimination_model: "linear",
  vmax: 0,
  km: 0,
  n_doses: 1,
  dosing_interval: 24,
  covariates: null,
};

const defaultCVs: Record<string, number> = {
  vd: 0.25,
  cl: 0.3,
  ke: 0.3,
  ka: 0.25,
};

export const useSimulationStore = create<SimulationStore>((set) => ({
  params: defaultParams,
  result: null,
  loading: false,
  selectedDrug: null,
  showAdvancedOptions: false,
  showHarmonics: false,

  populationResult: null,
  sensitivityResult: null,

  comparisons: [],
  metrics: null,

  populationCVs: defaultCVs,
  populationNSimulations: 1000,
  therapeuticMin: 0,
  therapeuticMax: 100,

  setParams: (newParams) => set((state) => ({ params: { ...state.params, ...newParams } })),
  setResult: (result) => set({ result }),
  setLoading: (loading) => set({ loading }),

  setSelectedDrug: (drug) => {
    if (!drug) {
      set({ selectedDrug: null });
      return;
    }
    set((state) => ({
      selectedDrug: drug,
      params: {
        ...state.params,
        vd: drug.vd,
        cl: drug.cl,
        ka: drug.ka,
        route: (drug.route === "IM" || drug.route === "SC" ? "IV" : drug.route) as "IV" | "Oral",
        compartments: drug.compartments || 1,
      },
    }));
  },

  toggleAdvancedOptions: () =>
    set((state) => ({ showAdvancedOptions: !state.showAdvancedOptions })),
  toggleHarmonics: () => set((state) => ({ showHarmonics: !state.showHarmonics })),

  setPopulationResult: (result) => set({ populationResult: result }),
  setSensitivityResult: (result) => set({ sensitivityResult: result }),

  addComparison: (comparison) =>
    set((state) => ({ comparisons: [...state.comparisons, comparison] })),
  removeComparison: (id) =>
    set((state) => ({ comparisons: state.comparisons.filter((c) => c.id !== id) })),
  clearComparisons: () => set({ comparisons: [] }),

  setMetrics: (metrics) => set({ metrics }),
  setPopulationCVs: (cvs) => set({ populationCVs: cvs }),
  setPopulationNSimulations: (n) => set({ populationNSimulations: n }),
  setTherapeuticRange: (min, max) => set({ therapeuticMin: min, therapeuticMax: max }),
}));
