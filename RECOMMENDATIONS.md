# PK/PD Simulator - UI/UX & Feature Recommendations

## 🎨 UI/UX Improvements

### 1. Enhanced Visualizations & Interactive Charts
- **Therapeutic Windows & Toxicity Limits:** Subtly shade the background of the concentration-time plot (Plotly chart) to indicate the "therapeutic range" (green) and "toxicity threshold" (red). This provides immediate visual context to the data.
- **Log/Linear Toggle:** Add a quick toggle integrated directly into the chart to switch the Y-axis (Concentration) between linear and logarithmic scales, which is an industry standard for Pharmacokinetic analysis.
- **Dynamic Tooltips:** Ensure hovering over the curve provides a clean, consolidated pop-up with exact Time, Concentration, and Effect values.

### 2. Layout & Information Architecture
- **Tabbed Interface:** The dashboard integrates multiple complex panels (Population Simulation, Sensitivity, Post-Duration Analysis, Harmonics). Grouping these into actionable tabs (e.g., "Basic PK", "Population Analysis", "Advanced/Sensitivity") will significantly reduce cognitive overload and vertical scrolling.
- **Collapsible Sidebars:** Allow users to collapse the "advanced parameters" or "presets" sections so they can focus on the charts visually.

### 3. User Guidance & Error Prevention
- **Parameter Bounds Validation:** If a user manually inputs a biologically impossible parameter (e.g., negative clearance, excessively high Vd) in the Advanced Parameters panel, display non-intrusive warnings or cap the inputs.
- **Clinical Interpretations:** Wherever possible, translate pure numbers into clinical insights (e.g., an alert flag if $C_{max}$ breaches the toxic threshold).

### 4. Responsiveness & Accessibility
- **Mobile-Friendly Adjustments:** Ensure the grid layouts collapse gracefully to a single column on smaller tablet/mobile devices so the chart is still perfectly readable.
- **Dark/Light Theme Preference:** Introduce a responsive dark mode for reduced eye strain during extended analytical sessions.

---

## 🚀 Major Project Updates & Features

### 1. Multi-Dosing Regimens (Crucial for Clinical Utility)
- **Concept:** Expand from single-dose simulations to steady-state monitoring.
- **Implementation:** Allow users to define a schedule (e.g., "500 mg IV every 8 hours for 3 days, followed by 250 mg PO every 12 hours"). Simulate the overlapping accumulation curves over time.

### 2. Patient Profiles & Customized Demographics
- **Concept:** Move away from hardcoded theoretical defaults to patient-matched data.
- **Implementation:** Introduce inputs for **Weight, Age, Sex, and Serum Creatinine**. Use established equations (like Cockcroft-Gault for renal clearance) to dynamically adjust a drug's Clearance ($Cl$) and Volume of Distribution ($V_d$) before running the simulation.

### 3. Target Attainment & Monte Carlo Shading
- **Concept:** Visualizing population variability.
- **Implementation:** For the Population Simulation Panel, rather than plotting one median line, use Monte Carlo simulations to plot the 5th, 50th, and 95th percentiles as a shaded probability band representing inter-individual variability.

### 4. Advanced Pharmacodynamic (PD) Models
- **Concept:** Expand the "Effect" calculation.
- **Implementation:** Move beyond the basic "Direct Emax" response. Add *Indirect Response Models* (modeling how a drug stimulates/inhibits the production of a natural biomarker) or *Effect Compartment Models* to simulate time delays between plasma concentration peaks and actual clinical effect peaks.

### 5. Drug-Drug Interactions (DDI)
- **Concept:** Simulating combined administration.
- **Implementation:** Allow users to select a "Primary" and "Secondary" drug. Apply mathematical multipliers to the primary drug's clearance if the secondary drug is a known metabolic inhibitor or inducer.

### 6. Full Database & Authentication Activation
- **Concept:** Utilize your backend to its full potential.
- **Implementation:** Wire up the currently inactive PostgreSQL docker container. Shift `drugs.json` to real database tables. Add user authentication so clinicians or students can save their custom parameter presets and share "Simulation Dashboards" via unique URLs.

---

## 🛠️ Code Architecture & Pipeline Gaps (Using Current Tech Stack)

Based on a deep analysis of your current Next.js + FastAPI + Zustand pipeline, there are several foundational gaps that need to be addressed to make the application production-ready:

### 1. Incomplete Resource Utilization (`@tanstack/react-query`)
- **Gap:** You have `react-query` installed and configured in `_app.tsx`, but your `lib/api.ts` and `SimulationControls.tsx` use raw Axios calls paired with manual `useState` and Zustand for loading/error indicators.
- **Fix:** Refactor data fetching to use `useQuery` (for drug datasets) and `useMutation` (for running simulations). This provides out-of-the-box caching, retry logic, background refetching, and eliminates the need for manual `loading` / `error` states in Zustand.

### 2. Synchronous Processing of Heavy Computations
- **Gap:** When endpoints in `services/simulation.py` scale up (e.g., Population Sensitivity calculations requiring hundreds of ODE integrations via `scipy.integrate.odeint`), they will block the main ASGI worker thread because they scale synchronously. 
- **Fix:** Given your current pipeline uses FastAPI, integrate **Celery** or FastAPI's `BackgroundTasks`. Let the simulation return a `task_id` for complex runs, and let the frontend poll for the result. 

### 3. Missing Frontend Schema Validation Boundaries
- **Gap:** The frontend relies on React state limits (like Slider `min`/`max`) to prevent bad inputs. If a user bypasses the UI or a buggy component sets a negative Volume of Distribution ($V_d$), it directly hits the backend API causing a potential 500 error.
- **Fix:** Introduce **Zod** schema validation on the client. Validate the `SimulationParams` object immediately before triggering the API request.

### 4. Absence of React Error Boundaries
- **Gap:** Complex visualization libraries like `react-plotly.js` can throw runtime exceptions if they receive unexpected `NaN` or unplottable data. Currently, this would crash the entire React component tree (white screen of death).
- **Fix:** Implement robust `<ErrorBoundary>` wrappers around your critical visualization components (`ConcentrationChart`, `SensitivityAnalysisPanel`) to render a graceful fallback UI.

### 5. Tightly Coupled Backend Data Layer
- **Gap:** The `drugs_loader.py` acts as a static global loader serving `.json` directly to the `drugs.py` router. 
- **Fix:** Refactor FastAPI to adopt the Dependency Injection (`Depends()`) pattern for the data layer. This will make it exponentially easier to seamlessly pivot from flat JSON files to the PostgreSQL database (which is already configured in your `docker-compose.yml`) without rewriting your router logic.

### 6. Disparate Testing Coverage
- **Gap:** While you have the scaffolding for backend tests (`pytest.ini`, `backend/tests/`), there is no unit testing infrastructure for the frontend (no Jest/Vitest setup in `package.json`). Given the heavy mathematical metrics logic in `src/lib/calculations.ts`, client-side regressions are a major risk.
- **Fix:** Introduce **Vitest** for testing individual utility functions in `calculations.ts` and **Playwright/Cypress** component tests for the simulation toggles.