"use client";

import React, { useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { ParameterControls } from "@/components/ParameterControls";
import { SimulationButton, PKMetricsDisplay } from "@/components/SimulationControls";
import { DrugSelector } from "@/components/DrugSelector";
import { ConcentrationChart } from "@/components/ConcentrationChart";
import { AdvancedParametersPanel } from "@/components/AdvancedParametersPanel";
import { DosingKineticsPanel } from "@/components/DosingKineticsPanel";
import { HarmonicsPanel } from "@/components/HarmonicsPanel";
import { PostDurationMetrics } from "@/components/PostDurationMetrics";
import { SteadyStateMetrics } from "@/components/SteadyStateMetrics";
import { DashboardHeader } from "@/components/DashboardHeader";
import { PresetSelector } from "@/components/PresetSelector";
import { RealTimeInfoDashboard } from "@/components/RealTimeInfoDashboard";
import { PopulationSimulationPanel } from "@/components/PopulationSimulationPanel";
import { ComparisonPanel } from "@/components/ComparisonPanel";
import { SensitivityAnalysisPanel } from "@/components/SensitivityAnalysisPanel";
import { ExportTools } from "@/components/ExportTools";
import { ErrorBoundary } from "@/components/ErrorBoundary";
import { ThemeToggle } from "@/components/ThemeToggle";
import { DrugInteractionChecker } from "@/components/DrugInteractionChecker";
import { SimulationHistoryPanel } from "@/components/SimulationHistoryPanel";
import { useSimulationStore } from "@/store/simulationStore";

type TabId = "basic" | "population" | "advanced" | "comparison" | "interactions" | "history";

interface TabDef {
  id: TabId;
  label: string;
  icon: string;
}

const TABS: TabDef[] = [
  { id: "basic", label: "Basic PK/PD", icon: "📈" },
  { id: "population", label: "Population Analysis", icon: "👥" },
  { id: "advanced", label: "Sensitivity & Advanced", icon: "🎯" },
  { id: "comparison", label: "Comparison", icon: "🔄" },
  { id: "interactions", label: "Interactions", icon: "⚠️" },
  { id: "history", label: "History", icon: "🕑" },
];

export default function Home() {
  const result = useSimulationStore((state) => state.result);
  const loading = useSimulationStore((state) => state.loading);
  const selectedDrug = useSimulationStore((state) => state.selectedDrug);
  const showAdvancedOptions = useSimulationStore((state) => state.showAdvancedOptions);
  const showHarmonics = useSimulationStore((state) => state.showHarmonics);
  const toggleAdvancedOptions = useSimulationStore((state) => state.toggleAdvancedOptions);
  const toggleHarmonics = useSimulationStore((state) => state.toggleHarmonics);

  const [activeTab, setActiveTab] = useState<TabId>("basic");
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [showDosing, setShowDosing] = useState(false);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-950 text-gray-900 dark:text-gray-100 transition-colors">
      <DashboardHeader />

      {/* Top action bar: tabs + theme toggle */}
      <div className="border-b border-gray-200 dark:border-gray-800 bg-white/80 dark:bg-gray-900/80 backdrop-blur sticky top-0 z-30">
        <div className="container mx-auto px-4 flex items-center justify-between gap-4">
          <nav className="flex overflow-x-auto" role="tablist" aria-label="Dashboard sections">
            {TABS.map((tab) => {
              const active = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  role="tab"
                  aria-selected={active}
                  aria-controls={`panel-${tab.id}`}
                  id={`tab-${tab.id}`}
                  onClick={() => setActiveTab(tab.id)}
                  className={`whitespace-nowrap px-4 py-3 text-sm font-semibold border-b-2 transition-colors ${
                    active
                      ? "border-blue-600 text-blue-700 dark:text-blue-300"
                      : "border-transparent text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200"
                  }`}
                >
                  <span className="mr-1.5" aria-hidden>
                    {tab.icon}
                  </span>
                  {tab.label}
                </button>
              );
            })}
          </nav>
          <div className="flex items-center gap-2 py-2">
            <ThemeToggle />
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <div
          className={`grid gap-6 grid-cols-1 ${
            sidebarCollapsed ? "lg:grid-cols-[40px_1fr]" : "lg:grid-cols-[280px_1fr]"
          } transition-all`}
        >
          {/* Sidebar */}
          <aside className="space-y-4">
            <button
              type="button"
              onClick={() => setSidebarCollapsed((c) => !c)}
              aria-label={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
              className="hidden lg:inline-flex items-center justify-center w-full h-8 rounded-md border border-gray-200 dark:border-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800"
            >
              {sidebarCollapsed ? (
                <ChevronRight className="w-4 h-4" />
              ) : (
                <ChevronLeft className="w-4 h-4" />
              )}
            </button>
            {!sidebarCollapsed && (
              <>
                <Card title="Drug Selection">
                  <ErrorBoundary label="Drug selector">
                    <DrugSelector />
                  </ErrorBoundary>
                </Card>
                <SimulationButton />
                <Card title="PK Metrics">
                  <PKMetricsDisplay />
                </Card>
                <ErrorBoundary label="Preset selector">
                  <PresetSelector />
                </ErrorBoundary>
              </>
            )}
          </aside>

          {/* Main content */}
          <main>
            <div
              role="tabpanel"
              id={`panel-${activeTab}`}
              aria-labelledby={`tab-${activeTab}`}
              className="space-y-6"
            >
              {activeTab === "basic" && (
                <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                  <div className="space-y-6">
                    <ErrorBoundary label="Real-time info">
                      <RealTimeInfoDashboard />
                    </ErrorBoundary>

                    <Card title="Simulation Parameters">
                      <ErrorBoundary label="Parameter controls">
                        <ParameterControls />
                      </ErrorBoundary>
                    </Card>

                    <EducationalCallout />

                    <CollapsibleSection
                      title="Advanced Parameters"
                      open={showAdvancedOptions}
                      onToggle={toggleAdvancedOptions}
                      accent="from-purple-500 to-indigo-600"
                    >
                      <ErrorBoundary label="Advanced parameters">
                        <AdvancedParametersPanel />
                      </ErrorBoundary>
                    </CollapsibleSection>

                    <CollapsibleSection
                      title="Dosing & Elimination Kinetics"
                      open={showDosing}
                      onToggle={() => setShowDosing((v) => !v)}
                      accent="from-indigo-500 to-blue-600"
                    >
                      <ErrorBoundary label="Dosing & kinetics">
                        <DosingKineticsPanel />
                      </ErrorBoundary>
                    </CollapsibleSection>

                    <CollapsibleSection
                      title="Harmonic Modulation"
                      open={showHarmonics}
                      onToggle={toggleHarmonics}
                      accent="from-pink-500 to-purple-600"
                    >
                      <ErrorBoundary label="Harmonics">
                        <HarmonicsPanel />
                      </ErrorBoundary>
                    </CollapsibleSection>
                  </div>

                  <div className="space-y-6">
                    <Card title="Concentration-Time Profile">
                      <ErrorBoundary label="Concentration chart">
                        <ConcentrationChart
                          result={result}
                          drug={selectedDrug}
                          loading={loading}
                        />
                      </ErrorBoundary>
                    </Card>

                    <ErrorBoundary label="Post-duration metrics">
                      <PostDurationMetrics result={result} loading={loading} />
                    </ErrorBoundary>

                    <ErrorBoundary label="Steady-state metrics">
                      <SteadyStateMetrics result={result} />
                    </ErrorBoundary>

                    <ErrorBoundary label="Export tools">
                      <ExportTools />
                    </ErrorBoundary>
                  </div>
                </div>
              )}

              {activeTab === "population" && (
                <ErrorBoundary label="Population panel">
                  <PopulationSimulationPanel />
                </ErrorBoundary>
              )}

              {activeTab === "advanced" && (
                <ErrorBoundary label="Sensitivity panel">
                  <SensitivityAnalysisPanel />
                </ErrorBoundary>
              )}

              {activeTab === "comparison" && (
                <ErrorBoundary label="Comparison panel">
                  <ComparisonPanel />
                </ErrorBoundary>
              )}

              {activeTab === "interactions" && (
                <ErrorBoundary label="Interaction checker">
                  <DrugInteractionChecker />
                </ErrorBoundary>
              )}

              {activeTab === "history" && (
                <ErrorBoundary label="History panel">
                  <SimulationHistoryPanel />
                </ErrorBoundary>
              )}
            </div>
          </main>
        </div>
      </div>

      <footer className="mt-12 pb-8 pt-8 bg-gray-800 dark:bg-black text-white text-center">
        <p className="text-sm">
          PKPD Simulator v2.0 • Multi-Compartment PK/PD Modeling with Population Analysis &amp;
          Sensitivity Tools
        </p>
        <p className="text-xs text-gray-400 mt-2">
          For educational purposes • Monte Carlo simulations, sensitivity analysis, and more.
        </p>
      </footer>
    </div>
  );
}

const Card: React.FC<{ title?: string; children: React.ReactNode }> = ({ title, children }) => (
  <section className="bg-white dark:bg-gray-900 p-5 rounded-lg shadow-md border border-gray-200 dark:border-gray-700">
    {title && (
      <h2 className="text-lg font-bold text-gray-900 dark:text-gray-100 mb-4">{title}</h2>
    )}
    {children}
  </section>
);

const CollapsibleSection: React.FC<{
  title: string;
  open: boolean;
  onToggle: () => void;
  accent: string;
  children: React.ReactNode;
}> = ({ title, open, onToggle, accent, children }) => (
  <div className="space-y-3">
    <button
      type="button"
      onClick={onToggle}
      aria-expanded={open}
      className={`w-full px-4 py-3 bg-gradient-to-r ${accent} text-white font-semibold rounded-lg hover:opacity-95 transition-all shadow-md`}
    >
      {open ? "▼ " : "▶ "}
      {title}
    </button>
    {open && children}
  </div>
);

const EducationalCallout: React.FC = () => (
  <div className="bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-950/30 dark:to-indigo-950/30 border-l-4 border-blue-500 p-5 rounded-r-lg shadow-md">
    <h3 className="font-bold text-blue-900 dark:text-blue-200 mb-1">📚 Educational Insights</h3>
    <p className="text-blue-800 dark:text-blue-300 text-sm leading-relaxed">
      This simulator models multi-compartment pharmacokinetics with optional effect (PD) models.
      Adjust parameters to explore how drug properties shape plasma concentrations and clinical
      outcomes.
    </p>
  </div>
);
