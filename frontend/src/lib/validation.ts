import { SimulationParams } from "@/types";

export interface FieldIssue {
  field: keyof SimulationParams | string;
  message: string;
  severity: "error" | "warning";
}

export interface ValidationResult {
  ok: boolean;
  issues: FieldIssue[];
  sanitized: SimulationParams;
}

interface NumericRule {
  min?: number;
  max?: number;
  exclusiveMin?: number;
  required?: boolean;
  label: string;
}

const NUMERIC_RULES: Partial<Record<keyof SimulationParams, NumericRule>> = {
  dose: { exclusiveMin: 0, max: 100000, label: "Dose", required: true },
  vd: { exclusiveMin: 0, max: 10000, label: "Volume of Distribution (Vd)", required: true },
  cl: { exclusiveMin: 0, max: 1000, label: "Clearance (CL)", required: true },
  ke: { exclusiveMin: 0, max: 10, label: "Elimination rate (ke)" },
  ke_tlag: { min: 0, max: 24, label: "Elimination delay (ke_tlag)" },
  ka: { exclusiveMin: 0, max: 20, label: "Absorption rate (ka)" },
  tlag: { min: 0, max: 24, label: "Absorption lag (tlag)" },
  duration: { exclusiveMin: 0, max: 720, label: "Duration", required: true },
  time_points: { min: 10, max: 5000, label: "Time points", required: true },
  post_duration_hours: { min: 0, max: 720, label: "Post-duration hours" },
  emax: { min: 0, max: 10000, label: "Emax" },
  ec50: { exclusiveMin: 0, max: 10000, label: "EC50" },
  gamma: { exclusiveMin: 0, max: 10, label: "Hill coefficient (γ)" },
  e0: { min: 0, max: 10000, label: "Baseline effect (E0)" },
  kin: { exclusiveMin: 0, max: 10, label: "kin" },
  kout: { exclusiveMin: 0, max: 10, label: "kout" },
  n_transit: { min: 1, max: 20, label: "Transit compartments" },
  compartments: { min: 1, max: 10, label: "Compartments", required: true },
};

const ALLOWED_ROUTES = new Set(["IV", "Oral"]);
const ALLOWED_PD = new Set(["none", "emax", "sigmoidal", "indirect", "dose_response"]);
const ALLOWED_ABSORPTION = new Set(["first_order", "zero_order", "transit"]);

function checkNumeric(
  value: unknown,
  rule: NumericRule,
  field: string,
  issues: FieldIssue[]
): number | undefined {
  if (value === undefined || value === null || Number.isNaN(value as number)) {
    if (rule.required) {
      issues.push({ field, severity: "error", message: `${rule.label} is required` });
    }
    return undefined;
  }
  const n = Number(value);
  if (!Number.isFinite(n)) {
    issues.push({ field, severity: "error", message: `${rule.label} must be a finite number` });
    return undefined;
  }
  if (rule.exclusiveMin !== undefined && n <= rule.exclusiveMin) {
    issues.push({
      field,
      severity: "error",
      message: `${rule.label} must be greater than ${rule.exclusiveMin}`,
    });
    return rule.exclusiveMin + Number.EPSILON;
  }
  if (rule.min !== undefined && n < rule.min) {
    issues.push({
      field,
      severity: "warning",
      message: `${rule.label} (${n}) clamped to minimum ${rule.min}`,
    });
    return rule.min;
  }
  if (rule.max !== undefined && n > rule.max) {
    issues.push({
      field,
      severity: "warning",
      message: `${rule.label} (${n}) clamped to maximum ${rule.max}`,
    });
    return rule.max;
  }
  return n;
}

export function validateSimulationParams(input: SimulationParams): ValidationResult {
  const issues: FieldIssue[] = [];
  const sanitized: SimulationParams = { ...input };

  for (const [field, rule] of Object.entries(NUMERIC_RULES) as [
    keyof SimulationParams,
    NumericRule,
  ][]) {
    const next = checkNumeric(input[field] as number, rule, field, issues);
    if (next !== undefined) {
      (sanitized as any)[field] = next;
    }
  }

  if (!ALLOWED_ROUTES.has(input.route)) {
    issues.push({ field: "route", severity: "error", message: `Route must be IV or Oral` });
  }
  if (!ALLOWED_PD.has(input.pd_model)) {
    issues.push({ field: "pd_model", severity: "error", message: `Unknown PD model` });
  }
  if (!ALLOWED_ABSORPTION.has(input.absorption_type)) {
    issues.push({
      field: "absorption_type",
      severity: "error",
      message: `Unknown absorption type`,
    });
  }

  // Cross-field sanity: ke ≈ CL/Vd. Warn if user-supplied ke is wildly inconsistent.
  if (
    Number.isFinite(sanitized.cl) &&
    Number.isFinite(sanitized.vd) &&
    sanitized.vd > 0 &&
    Number.isFinite(sanitized.ke) &&
    sanitized.ke > 0
  ) {
    const derived = sanitized.cl / sanitized.vd;
    const ratio = sanitized.ke / derived;
    if (ratio > 5 || ratio < 0.2) {
      issues.push({
        field: "ke",
        severity: "warning",
        message: `ke (${sanitized.ke.toFixed(3)}) is inconsistent with CL/Vd (${derived.toFixed(3)})`,
      });
    }
  }

  if (sanitized.route === "Oral" && sanitized.ka <= 0) {
    issues.push({
      field: "ka",
      severity: "error",
      message: "Oral dosing requires a positive absorption rate (ka)",
    });
  }

  const hasErrors = issues.some((i) => i.severity === "error");
  return { ok: !hasErrors, issues, sanitized };
}
