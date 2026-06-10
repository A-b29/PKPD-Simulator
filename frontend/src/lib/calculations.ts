import { SimulationResult, Drug, ClinicalAlert } from "@/types";

export function generateClinicalAlerts(
  result: SimulationResult,
  drug: Drug | null
): ClinicalAlert[] {
  const alerts: ClinicalAlert[] = [];

  if (!drug) return alerts;

  if (result.cmax > drug.toxic_threshold) {
    alerts.push({
      type: "danger",
      title: "Toxic Level Alert",
      message: `Cmax exceeds toxic threshold`,
      recommendation: `Reduce dose or increase dosing interval`,
    });
  } else if (result.cmax < drug.therapeutic_min) {
    alerts.push({
      type: "warning",
      title: "Subtherapeutic Concentration",
      message: `Cmax is below therapeutic minimum`,
      recommendation: "Consider increasing the dose",
    });
  } else {
    alerts.push({
      type: "safe",
      title: "Therapeutic Range",
      message: `Cmax is within therapeutic window`,
    });
  }

  return alerts;
}

export function calculatePKMetrics(result: SimulationResult) {
  return {
    cmax: result.cmax.toFixed(2),
    tmax: result.tmax.toFixed(2),
    auc: result.auc.toFixed(1),
    half_life: result.half_life.toFixed(2),
  };
}

export function formatConcentration(value: number): string {
  if (value === 0) return "0";
  if (value < 0.01) return value.toExponential(2);
  if (value < 100) return value.toFixed(2);
  return value.toFixed(1);
}
