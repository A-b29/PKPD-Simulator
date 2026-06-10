"use client";

import dynamic from "next/dynamic";

export const Plot = dynamic(() => import("react-plotly.js"), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full flex items-center justify-center text-xs text-gray-500 dark:text-gray-400">
      Loading chart…
    </div>
  ),
});
