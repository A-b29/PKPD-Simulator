import axios, { AxiosError } from "axios";
import { SimulationParams, SimulationResult, PopulationSimulationResult, SensitivityAnalysisResult, ParameterEstimationResult, MetricsCalculation, PatientCovariates, CovariateAdjustment, DrugInteraction, InteractionCheckResult, SimulationRecordSummary, SimulationRecordDetail } from "@/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const API_TIMEOUT = parseInt(process.env.NEXT_PUBLIC_API_TIMEOUT || "30000", 10);
const MAX_RETRIES = parseInt(process.env.NEXT_PUBLIC_MAX_RETRIES || "2", 10);
const API_DEBUG = process.env.NEXT_PUBLIC_API_DEBUG === "true";

export class APIError extends Error {
  constructor(
    public status: number,
    public detail: string,
    public originalError: unknown = null
  ) {
    super(detail);
    this.name = "APIError";
  }
}

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: API_TIMEOUT,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request interceptor for debugging
apiClient.interceptors.request.use(
  (config) => {
    if (API_DEBUG) {
      console.debug(`[API] ${config.method?.toUpperCase()} ${config.url}`, {
        baseURL: config.baseURL,
        timeout: config.timeout,
      });
    }
    return config;
  },
  (error) => {
    console.error("[API] Request error:", error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    if (API_DEBUG) {
      console.debug(`[API] Response ${response.status} from ${response.config.url}`);
    }
    return response;
  },
  (error: AxiosError) => {
    // Handle different error types
    if (error.response) {
      // Server responded with error status
      const status = error.response.status;
      const data = error.response.data as any;
      const detail =
        data?.detail ||
        data?.message ||
        data?.error ||
        error.message ||
        `HTTP ${status} Error`;

      console.error(`[API] Error ${status}:`, detail);

      throw new APIError(status, detail, error);
    } else if (error.request) {
      // Request made but no response (network error)
      const detail =
        error.code === "ECONNABORTED"
          ? `Request timeout (${API_TIMEOUT}ms). Backend may be unreachable.`
          : `Network error: ${error.message}. Is the backend running at ${API_BASE_URL}?`;

      console.error(`[API] Network error:`, detail);

      throw new APIError(
        error.code === "ECONNABORTED" ? 408 : 0,
        detail,
        error
      );
    } else {
      // Error in request setup
      console.error("[API] Setup error:", error.message);
      throw new APIError(
        0,
        `Failed to make request: ${error.message}`,
        error
      );
    }
  }
);

// Retry logic for transient failures
export async function withRetry<T>(
  fn: () => Promise<T>,
  retries: number = MAX_RETRIES
): Promise<T> {
  try {
    return await fn();
  } catch (error) {
    if (retries > 0 && error instanceof APIError && error.status >= 500) {
      if (API_DEBUG) {
        console.debug(`[API] Retrying (${MAX_RETRIES - retries + 1}/${MAX_RETRIES})...`);
      }
      await new Promise((resolve) => setTimeout(resolve, 1000));
      return withRetry(fn, retries - 1);
    }
    throw error;
  }
}

/**
 * Simulate PK/PD with given parameters
 */
export async function simulate(params: SimulationParams): Promise<SimulationResult> {
  return withRetry(async () => {
    const response = await apiClient.post<SimulationResult>("/api/simulate", params);
    return response.data;
  });
}

/**
 * Fetch available drugs from database
 */
export async function fetchDrugs() {
  return withRetry(async () => {
    const response = await apiClient.get("/api/drugs");
    return response.data;
  });
}

/**
 * Fetch all drug database keys (e.g. "valproic_acid"), used for interaction checks
 */
export async function fetchDrugNames(): Promise<string[]> {
  return withRetry(async () => {
    const response = await apiClient.get<string[]>("/api/drugs/names");
    return response.data;
  });
}

/**
 * Fetch a specific drug by name
 */
export async function fetchDrug(drugName: string) {
  return withRetry(async () => {
    const response = await apiClient.get(`/api/drugs/${drugName}`);
    return response.data;
  });
}

/**
 * Search drugs by category
 */
export async function searchDrugs(category: string) {
  return withRetry(async () => {
    const response = await apiClient.get("/api/drugs/search", {
      params: { category },
    });
    return response.data;
  });
}

/**
 * Execute Monte Carlo population simulation
 */
export async function simulatePopulation(
  baseParams: SimulationParams,
  nSimulations: number = 1000,
  parameterCv: Record<string, number> = {},
  therapeuticMin: number = 0,
  therapeuticMax: number = 100
): Promise<PopulationSimulationResult> {
  return withRetry(async () => {
    const response = await apiClient.post<PopulationSimulationResult>(
      "/api/simulate/population",
      {
        base_request: baseParams,
        n_simulations: nSimulations,
        parameter_cv: parameterCv,
        therapeutic_min: therapeuticMin,
        therapeutic_max: therapeuticMax,
      }
    );
    return response.data;
  });
}

/**
 * Perform sensitivity analysis (tornado plot data)
 */
export async function analyzeSensitivity(
  params: SimulationParams
): Promise<SensitivityAnalysisResult> {
  return withRetry(async () => {
    const response = await apiClient.post<SensitivityAnalysisResult>(
      "/api/analyze/sensitivity",
      params
    );
    return response.data;
  });
}

/**
 * Calculate real-time PK metrics without running full simulation
 */
export async function calculateMetrics(params: {
  vd: number;
  cl: number;
  ke?: number;
  ka?: number;
}): Promise<MetricsCalculation> {
  return withRetry(async () => {
    const response = await apiClient.post<MetricsCalculation>(
      "/api/calculate/metrics",
      params
    );
    return response.data;
  });
}

/**
 * Estimate parameters from observed concentration-time data
 */
export async function estimateParameters(
  observedTimes: number[],
  observedConcentrations: number[],
  initialGuess: Record<string, number>,
  route: string = "IV",
  compartments: number = 1
): Promise<ParameterEstimationResult> {
  return withRetry(async () => {
    const response = await apiClient.post<ParameterEstimationResult>(
      "/api/estimate/parameters",
      {
        observed_times: observedTimes,
        observed_concentrations: observedConcentrations,
        initial_guess: initialGuess,
        route,
        compartments,
      }
    );
    return response.data;
  });
}

/**
 * Preview covariate-adjusted PK parameters (allometric + renal scaling)
 */
export async function adjustForCovariates(
  vd: number,
  cl: number,
  covariates: PatientCovariates
): Promise<CovariateAdjustment> {
  return withRetry(async () => {
    const response = await apiClient.post<CovariateAdjustment>(
      "/api/patient/covariates",
      { vd, cl, covariates }
    );
    return response.data;
  });
}

/**
 * Fetch the full drug-drug interaction database
 */
export async function fetchInteractions(): Promise<DrugInteraction[]> {
  return withRetry(async () => {
    const response = await apiClient.get<DrugInteraction[]>("/api/interactions");
    return response.data;
  });
}

/**
 * Screen a list of co-prescribed drugs for interactions
 */
export async function checkInteractions(drugs: string[]): Promise<InteractionCheckResult> {
  return withRetry(async () => {
    const response = await apiClient.post<InteractionCheckResult>(
      "/api/interactions/check",
      { drugs }
    );
    return response.data;
  });
}

/**
 * Fetch interactions involving a single drug
 */
export async function fetchInteractionsForDrug(drug: string): Promise<DrugInteraction[]> {
  return withRetry(async () => {
    const response = await apiClient.get<DrugInteraction[]>(`/api/interactions/${drug}`);
    return response.data;
  });
}

/**
 * Persist a simulation to history
 */
export async function saveSimulation(
  parameters: SimulationParams,
  results: SimulationResult,
  label: string = "",
  drugName: string = ""
): Promise<SimulationRecordDetail> {
  return withRetry(async () => {
    const response = await apiClient.post<SimulationRecordDetail>("/api/history", {
      label,
      drug_name: drugName,
      parameters,
      results,
    });
    return response.data;
  });
}

/**
 * List saved simulations (newest first)
 */
export async function fetchHistory(
  limit: number = 50,
  offset: number = 0
): Promise<SimulationRecordSummary[]> {
  return withRetry(async () => {
    const response = await apiClient.get<SimulationRecordSummary[]>("/api/history", {
      params: { limit, offset },
    });
    return response.data;
  });
}

/**
 * Fetch a single saved simulation by id
 */
export async function fetchHistoryItem(id: number): Promise<SimulationRecordDetail> {
  return withRetry(async () => {
    const response = await apiClient.get<SimulationRecordDetail>(`/api/history/${id}`);
    return response.data;
  });
}

/**
 * Delete a saved simulation
 */
export async function deleteHistory(id: number): Promise<void> {
  return withRetry(async () => {
    await apiClient.delete(`/api/history/${id}`);
  });
}

/**
 * Health check
 */
export async function healthCheck() {
  return withRetry(async () => {
    const response = await apiClient.get("/api/health");
    return response.data;
  }, 1);
}
