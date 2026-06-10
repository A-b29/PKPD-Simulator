"use client";

import React, { useState } from "react";

export interface HelpTooltipProps {
  title: string;
  description: string;
  children: React.ReactNode;
}

export const HelpTooltip: React.FC<HelpTooltipProps> = ({ title, description, children }) => {
  const [isVisible, setIsVisible] = useState(false);

  return (
    <div className="relative inline-block group">
      {children}
      <button
        type="button"
        onMouseEnter={() => setIsVisible(true)}
        onMouseLeave={() => setIsVisible(false)}
        onClick={() => setIsVisible(!isVisible)}
        className="ml-1 inline-flex items-center justify-center w-5 h-5 text-xs font-bold text-white bg-blue-500 rounded-full hover:bg-blue-600 transition-all cursor-help"
      >
        ?
      </button>

      {isVisible && (
        <div className="absolute left-0 mt-2 w-64 p-3 bg-gray-900 text-white text-sm rounded-lg shadow-lg z-50 pointer-events-auto">
          <div className="font-bold text-blue-300 mb-1">{title}</div>
          <div className="text-gray-100 text-xs leading-relaxed">{description}</div>
          <div className="mt-2 pt-2 border-t border-gray-700">
            <button
              onClick={() => setIsVisible(false)}
              className="text-xs text-gray-400 hover:text-gray-200"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export interface InfoBlockProps {
  icon: string;
  title: string;
  description: string;
}

export const HelpInfoBlock: React.FC<InfoBlockProps> = ({ icon, title, description }) => {
  return (
    <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded-r-lg mb-3">
      <div className="flex gap-3">
        <div className="text-2xl">{icon}</div>
        <div>
          <div className="font-bold text-blue-900">{title}</div>
          <div className="text-sm text-blue-800">{description}</div>
        </div>
      </div>
    </div>
  );
};
