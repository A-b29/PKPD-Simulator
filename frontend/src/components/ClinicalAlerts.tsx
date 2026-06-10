"use client";

import React from "react";
import { ClinicalAlert } from "@/types";
import { AlertTriangle, AlertCircle, CheckCircle } from "lucide-react";

interface ClinicalAlertsProps {
  alerts: ClinicalAlert[];
}

export const ClinicalAlerts: React.FC<ClinicalAlertsProps> = ({ alerts }) => {
  const getAlertColor = (type: string) => {
    switch (type) {
      case "danger":
        return "bg-red-50 border-red-200";
      case "warning":
        return "bg-yellow-50 border-yellow-200";
      case "safe":
        return "bg-green-50 border-green-200";
      default:
        return "bg-blue-50 border-blue-200";
    }
  };

  const getAlertIcon = (type: string) => {
    switch (type) {
      case "danger":
        return <AlertTriangle className="w-5 h-5 text-red-600" />;
      case "warning":
        return <AlertCircle className="w-5 h-5 text-yellow-600" />;
      case "safe":
        return <CheckCircle className="w-5 h-5 text-green-600" />;
      default:
        return <AlertCircle className="w-5 h-5 text-blue-600" />;
    }
  };

  if (alerts.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 text-gray-600 text-center">
        No alerts. Awaiting simulation results...
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {alerts.map((alert, idx) => (
        <div
          key={idx}
          className={`border rounded-lg p-4 flex items-start gap-3 ${getAlertColor(alert.type)}`}
        >
          <div className="flex-shrink-0 mt-0.5">{getAlertIcon(alert.type)}</div>
          <div className="flex-grow">
            <h4 className="font-semibold text-sm">{alert.title}</h4>
            <p className="text-gray-700 text-sm mt-1">{alert.message}</p>
            {alert.recommendation && (
              <div className="mt-2 p-2 bg-white rounded text-xs text-gray-800">
                <strong>Recommendation:</strong> {alert.recommendation}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};
