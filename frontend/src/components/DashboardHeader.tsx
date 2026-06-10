"use client";

import React from "react";
import { BarChart3 } from "lucide-react";

export const DashboardHeader: React.FC = () => {
  return (
    <div className="bg-gradient-to-r from-blue-600 to-blue-700 dark:from-blue-800 dark:to-blue-900 text-white">
      <div className="container mx-auto px-4 py-5">
        <div className="flex items-center gap-3">
          <BarChart3 className="w-8 h-8" />
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold">PK/PD Simulator</h1>
            <p className="text-blue-100 text-xs sm:text-sm">
              Educational Tool for Pharmacokinetics &amp; Pharmacodynamics
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
