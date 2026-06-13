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

  // Nonlinear (Michaelis-Menten) elimination
  elimination_model?: "linear" | "michaelis_menten";
  vmax?: number; // µg/mL/h
  km?: number; // µg/mL

  // Multiple dosing / steady state
  n_doses?: number;
  dosing_interval?: number; // h

  // Patient covariates (optional individualization)
  covariates?: PatientCovariates | null;
}

export interface PatientCovariates {
  weight: number; // kg
  age: number; // years
  sex: "male" | "female";
  serum_creatinine?: number | null; // mg/dL
  crcl?: number | null; // mL/min
  renal_fraction: number; // 0-1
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

  // Multi-dose / steady-state metrics (present when n_doses > 1)
  is_multidose?: boolean;
  css_max?: number | null;
  css_min?: number | null;
  css_avg?: number | null;
  accumulation_ratio?: number | null;
  steady_state_reached?: boolean | null;

  // Covariate-adjusted parameters (present when covariates supplied)
  adjusted_vd?: number | null;
  adjusted_cl?: number | null;
  estimated_crcl?: number | null;
}

export interface DrugInteraction {
  drug_a: string;
  drug_b: string;
  severity: "major" | "moderate" | "minor";
  mechanism: string;
  effect: string;
  management: string;
}

export interface InteractionCheckResult {
  interactions: DrugInteraction[];
  count: number;
  highest_severity: "major" | "moderate" | "minor" | null;
}

export interface CovariateAdjustment {
  original_vd: number;
  original_cl: number;
  adjusted_vd: number;
  adjusted_cl: number;
  estimated_crcl: number | null;
  original_half_life: number;
  adjusted_half_life: number;
}

export interface SimulationRecordSummary {
  id: number;
  label: string;
  drug_name: string;
  cmax: number | null;
  auc: number | null;
  half_life: number | null;
  created_at: string;
}

export interface SimulationRecordDetail extends SimulationRecordSummary {
  parameters: Record<string, any>;
  results: Record<string, any>;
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
