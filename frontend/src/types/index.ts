// Type definitions for PK/PD Simulator v2.0

export interface SimulationParams {
  // Compartment parameters
  dose: number;
  route: "IV" | "Oral";
  compartments: number; // 1 to N compartments

  // PK parameters (customizable)
  vd: number;
  cl: number;
  ke: number; // Elimination rate constant
  ke_tlag: number; // Lag time for ke activation (elimination delay)
  ka: number;
  tlag: number;

  // Multi-compartment rate constants
  compartment_params: Record<string, number>;

  // Absorption options
  absorption_type: "first_order" | "zero_order" | "transit";
  n_transit: number;

  // Harmonics for parameters
  ka_harmonic: boolean;
  ka_harmonic_amplitude: number;
  ka_harmonic_frequency: number;

  ke_harmonic: boolean;
  ke_harmonic_amplitude: number;
  ke_harmonic_frequency: number;

  // Simulation parameters
  duration: number;
  time_points: number;
  post_duration_hours: number;

  // PD parameters
  pd_model: "none" | "emax" | "sigmoidal" | "indirect" | "dose_response";
  emax: number;
  ec50: number;
  gamma: number;
  e0: number;
  kin: number; // For indirect model
  kout: number; // For indirect model
}

export interface SimulationResult {
  time: number[];
  concentration: number[];
  effect: number[];
  cmax: number;
  tmax: number;
  auc: number;
  half_life: number;
  concentration_at_duration: number;
  post_duration_concentration: number;
}

export interface Drug {
  name: string;
  category?: string;
  vd: number;
  cl: number;
  ka: number;
  route: "IV" | "Oral" | "IM" | "SC";
  therapeutic_min: number;
  therapeutic_max: number;
  toxic_threshold: number;
  dosing_interval: number;
  compartments?: number;
  adverse_effects: string;
  saturation?: boolean;
  [key: string]: any;
}

export interface PopulationSimulationResult {
  mean_concentration: number[];
  median_concentration: number[];
  p5_concentration: number[];
  p95_concentration: number[];
  p25_concentration: number[];
  p75_concentration: number[];
  time: number[];
  individual_simulations: number[][];
  pta: number; // Probability of target attainment (%)
  mean_cmax: number;
  mean_auc: number;
  mean_half_life: number;
}

export interface SensitivityAnalysisResult {
  parameters: string[];
  cmax_sensitivity: number[];
  auc_sensitivity: number[];
  tmax_sensitivity: number[];
}

export interface ParameterEstimationResult {
  estimated_params: Record<string, number>;
  predicted_concentration: number[];
  time: number[];
  rmse: number;
  r_squared: number;
}

export interface ParameterPreset {
  name: string;
  description: string;
  params: Partial<SimulationParams>;
}

export interface SimulationComparison {
  id: string;
  label: string;
  result: SimulationResult;
  params: SimulationParams;
  timestamp: number;
}

export interface MetricsCalculation {
  half_life: number;
  clearance: number;
  volume_of_distribution: number;
  elimination_rate: number;
  absorption_rate: number;
  tmax_estimated: number;
  cl_vd_ratio: number;
  bioavailability: number;
}

export interface ClinicalAlert {
  type: "safe" | "warning" | "danger";
  title: string;
  message: string;
  recommendation?: string;
}
