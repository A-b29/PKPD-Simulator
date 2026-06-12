# PK/PD Simulator v2.0 - Educational Application

A comprehensive, interactive web-based pharmacokinetics and pharmacodynamics simulator designed for pharmacology students and clinical educators.

**Version**: 2.0.0 | **License**: MIT

## 🎯 Features

### 1. **Advanced Compartment Models**
- 1 to N-Compartment Models (up to 10 compartments)
- IV bolus and oral dosing with multiple absorption models
- Dynamic inter-compartmental rate constants
- ODE-based solving via SciPy's `odeint`

### 2. **Absorption Options**
- First-order absorption (most common oral drugs)
- Zero-order absorption (constant rate)
- Transit compartment model (realistic absorption profile)
- Lag time (tlag) consideration for delayed absorption

### 3. **Pharmacodynamic Models**
- **Direct Response**: Simple Emax model
- **Sigmoidal Emax**: Hill equation with adjustable cooperativity (γ)
- **Indirect Response**: Time-dependent effect with drug-effect equilibration delay
- **Dose-Response**: Logistic model for dose-effect curves

### 4. **Real-World Drug Database**
Pre-loaded clinical parameters for **40 drugs** across 33 therapeutic categories:
- **Antibiotics**: Vancomycin, Gentamicin, Amoxicillin, Cephalexin, Ciprofloxacin, Erythromycin, Rifampicin
- **Cardiovascular**: Warfarin, Digoxin, Lisinopril, Metoprolol, Atorvastatin, Amlodipine
- **Anticonvulsants**: Phenytoin, Levetiracetam, Valproic acid
- **Analgesics**: Acetaminophen, Ibuprofen, Naproxen, Morphine
- **Psychiatric**: Fluoxetine, Sertraline, Haloperidol
- **Endocrine**: Levothyroxine, Metformin, Insulin
- **Immunosuppressants**: Cyclosporine, Tacrolimus
- **Oncology**: Methotrexate, 5-Fluorouracil
- **And more**: Antimalarials, Antiretrovirals, Bronchodilators, etc.

### 5. **Interactive Visualization**
- Real-time Plotly charts with hover tooltips
- Toggle linear/logarithmic Y-axis scales
- Therapeutic window overlay with color-coded safety zones
- Toxic threshold line
- Dynamic effect compartment visualization

### 6. **Advanced Statistical Analysis**
- **Population Simulation**: Monte Carlo analysis with percentile bands (5th, 25th, 75th, 95th)
- **Sensitivity Analysis**: Tornado plots showing parameter impact on Cmax/AUC/Tmax
- **Parameter Estimation**: L-BFGS-B fitting to observed concentration-time data
- **Probability of Target Attainment (PTA)**: Calculate therapeutic success probability
- **Real-Time Metrics**: Quick calculations without full simulation

### 7. **Harmonic Parameter Modulation**
- Sinusoidal variations in absorption and elimination rates
- Time-varying parameter visualization
- Formula: `Parameter(t) = base × (1 + amplitude × sin(2π × frequency × t))`

### 8. **Security**
- Rate limiting on computationally expensive endpoints (slowapi)
- Sanitized error responses (no stack trace leakage)
- Input validation via Pydantic v2 field validators
- CORS configuration

### 9. **Multiple Dosing & Steady State**
- Repeated dosing via `n_doses` and `dosing_interval`
- Exact event-based solver (1-compartment IV / first-order oral) and linear
  superposition for multi-compartment / transit / zero-order models
- Steady-state summary: Css max/min/avg, accumulation ratio, peak:trough,
  and a "steady state reached" flag (≈5 half-lives)

### 10. **Nonlinear (Michaelis-Menten) Kinetics**
- Saturable elimination via `elimination_model="michaelis_menten"` with `Vmax`/`Km`
- Reproduces the phenytoin hallmark: exposure rises disproportionately with dose
- Correctly combined with multiple dosing (superposition does not apply, so an
  event-based integrator is used)

### 11. **Patient Covariate Scaling**
- Individualize Vd/CL from weight (allometric), age, sex and renal function
- Cockcroft-Gault creatinine-clearance estimation
- `/api/patient/covariates` preview endpoint and inline `covariates` on simulations

### 12. **Drug-Drug Interaction Database**
- 33 clinically established interaction pairs across the 40-drug database
- Severity, mechanism, clinical effect and management for each
- Single-drug lookup and multi-drug screening endpoints

### 13. **Simulation History (Persistence)**
- Save / list / reload / delete simulations via `/api/history`
- SQLAlchemy-backed, database-agnostic — local SQLite by default, PostgreSQL via `DATABASE_URL`

---

## 🏗️ Tech Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Frontend** | Next.js + React + TypeScript | 14.x / 18.x |
| **Backend** | Python FastAPI | 0.104+ |
| **Math Engine** | NumPy + SciPy | 2.4 / 1.17 |
| **Visualization** | Plotly.js + react-plotly.js | 2.26+ |
| **State Management** | Zustand | 4.4+ |
| **Styling** | Tailwind CSS | 3.3+ |
| **Rate Limiting** | slowapi | 0.1.8+ |
| **Testing** | pytest | 9.0+ |
| **Container** | Docker + Docker Compose | — |

---

## 📋 Installation & Setup

### Prerequisites
- Node.js 18+
- Python 3.9+
- npm

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Run tests (41 tests)
pytest tests/ -v

# Run server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server runs on `http://localhost:8000`
API Documentation: `http://localhost:8000/api/docs`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend runs on `http://localhost:3000`

#### Configure API URL
Edit `frontend/.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 🔬 Mathematical Models

### PK Models

#### 1-Compartment (IV Bolus)
$$C(t) = \frac{\text{Dose}}{V_d} \cdot e^{-k_e \cdot t}$$

where: $k_e = \frac{CL}{V_d}$

#### 1-Compartment (Oral with Lag Time)
$$C(t) = \frac{\text{Dose} \cdot k_a}{V_d(k_a - k_e)} \left(e^{-k_e(t-t_{lag})} - e^{-k_a(t-t_{lag})}\right)$$

#### 2-Compartment (IV Bolus)
$$C(t) = A \cdot e^{-\lambda_1 \cdot t} + B \cdot e^{-\lambda_2 \cdot t}$$

where $\lambda_1, \lambda_2$ are hybrid rate constants

### PD Models

#### Direct Emax Model
$$E(t) = E_0 + \frac{E_{max} \cdot C(t)}{EC_{50} + C(t)}$$

#### Sigmoidal Emax (Hill Equation)
$$E(t) = E_0 + \frac{E_{max} \cdot C(t)^\gamma}{EC_{50}^\gamma + C(t)^\gamma}$$

#### Indirect Response Model
$$\frac{dE}{dt} = k_{in} \cdot \left(1 - \frac{I_{max} \cdot C}{IC_{50} + C}\right) - k_{out} \cdot E(t)$$

---

## 👨‍💻 Project Structure

```
PKPD Simulator/
├── backend/
│   ├── app.py                        # Entry point (imports from app/)
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app factory, middleware, error handlers
│   │   ├── models/
│   │   │   └── pk_models.py          # Math engine: NCompartmentModel, PDModel, HarmonicsModel
│   │   ├── routes/
│   │   │   ├── simulation.py         # /simulate, /population, /sensitivity, /metrics, /estimate
│   │   │   ├── patient.py            # /patient/covariates
│   │   │   ├── interactions.py       # /interactions, /interactions/check, /interactions/{drug}
│   │   │   ├── history.py            # /history CRUD (persistence)
│   │   │   ├── drugs.py              # /drugs, /drugs/{name}, /drugs/search
│   │   │   └── health.py             # /health
│   │   ├── schemas/
│   │   │   └── __init__.py           # All Pydantic v2 request/response models
│   │   ├── services/
│   │   │   ├── simulation.py         # Core business logic (ODE solving, multi-dose, Monte Carlo)
│   │   │   ├── covariates.py         # Allometric + renal covariate scaling
│   │   │   └── history.py            # Simulation-history persistence service
│   │   ├── db/
│   │   │   ├── database.py           # SQLAlchemy engine/session (SQLite default)
│   │   │   └── models.py             # SimulationRecord ORM model
│   │   ├── data/
│   │   │   ├── drugs.json            # 40-drug clinical database (external JSON)
│   │   │   ├── drugs_loader.py       # JSON loader with search/validation
│   │   │   ├── interactions.json     # Drug-drug interaction database
│   │   │   └── interactions_loader.py# Interaction lookup/screening helpers
│   │   └── utils/
│   │       └── security.py           # Rate limiting, input sanitization
│   ├── tests/
│   │   ├── test_pk_models.py         # 17 tests — math engine vs analytical solutions
│   │   ├── test_endpoints.py         # 14 tests — simulation service integration
│   │   └── test_e2e.py               # 10 tests — end-to-end workflows
│   ├── conftest.py                   # Pytest fixtures
│   ├── pytest.ini                    # Pytest configuration
│   └── requirements.txt              # Python dependencies (15 packages)
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── index.tsx             # Main dashboard
│   │   │   └── _app.tsx              # App wrapper
│   │   ├── components/               # 16 React components
│   │   │   ├── ConcentrationChart.tsx
│   │   │   ├── ClinicalAlerts.tsx
│   │   │   ├── ParameterControls.tsx
│   │   │   ├── SimulationControls.tsx
│   │   │   ├── DrugSelector.tsx
│   │   │   ├── DashboardHeader.tsx
│   │   │   ├── ComparisonPanel.tsx
│   │   │   ├── PopulationSimulationPanel.tsx
│   │   │   ├── SensitivityAnalysisPanel.tsx
│   │   │   ├── RealTimeInfoDashboard.tsx
│   │   │   ├── ExportTools.tsx
│   │   │   └── ... (6 more)
│   │   ├── lib/
│   │   │   └── api.ts                # Typed API client (8 endpoint wrappers)
│   │   ├── store/
│   │   │   └── simulationStore.ts    # Zustand state management
│   │   └── types/
│   │       └── index.ts              # TypeScript definitions
│   ├── package.json
│   └── tsconfig.json
│
├── database/
│   └── schema.py                     # SQL schema (for future persistence)
│
├── docker-compose.yml                # Container orchestration
├── README.md
└── PROJECT_SUMMARY.md
```

---

## 🔌 API Reference

### Endpoints

| Method | Endpoint | Description | Rate Limit |
|--------|----------|-------------|------------|
| `POST` | `/api/simulate` | Run single PK/PD simulation (supports multi-dose, MM kinetics, covariates) | 30/min |
| `POST` | `/api/simulate/population` | Monte Carlo population simulation | 5/min |
| `POST` | `/api/analyze/sensitivity` | One-way sensitivity analysis | 10/min |
| `POST` | `/api/calculate/metrics` | Quick PK metric calculation | — |
| `POST` | `/api/estimate/parameters` | Fit parameters to observed data | — |
| `POST` | `/api/patient/covariates` | Preview covariate-adjusted Vd/CL (allometric + renal) | — |
| `GET`  | `/api/interactions` | List the drug-drug interaction database | — |
| `POST` | `/api/interactions/check` | Screen a list of co-prescribed drugs | — |
| `GET`  | `/api/interactions/{drug}` | Interactions involving a single drug | — |
| `POST` | `/api/history` | Save a simulation to history | — |
| `GET`  | `/api/history` | List saved simulations (paginated) | — |
| `GET`  | `/api/history/{id}` | Get a saved simulation | — |
| `DELETE` | `/api/history/{id}` | Delete a saved simulation | — |
| `GET`  | `/api/drugs` | List all 40 drugs | — |
| `GET`  | `/api/drugs/{name}` | Get specific drug by name | — |
| `GET`  | `/api/drugs/search?category=` | Search drugs by category | — |
| `GET`  | `/api/health` | Health check | — |

### Example: POST `/api/simulate`

**Request:**
```json
{
  "dose": 1000,
  "route": "IV",
  "compartments": 1,
  "vd": 50,
  "cl": 5,
  "ka": 1.5,
  "duration": 48,
  "time_points": 100,
  "pd_model": "emax",
  "emax": 100,
  "ec50": 10
}
```

**Response:**
```json
{
  "time": [0, 0.48, 0.97, ...],
  "concentration": [20.0, 19.06, 18.16, ...],
  "effect": [66.67, 65.58, 64.48, ...],
  "cmax": 20.0,
  "tmax": 0,
  "auc": 198.39,
  "half_life": 6.93,
  "concentration_at_duration": 0.016,
  "post_duration_concentration": 0.18
}
```

---

## ✅ Testing

### Automated Tests (96 total)
```bash
cd backend
pytest tests/ -v
```

| Test Suite | Tests | What It Validates |
|-----------|-------|-------------------|
| `test_pk_models.py` | 22 | Math engine vs. analytical solutions, numerical stability |
| `test_endpoints.py` | 14 | All simulation types, PD models, population sim, estimation |
| `test_e2e.py` | 8 | Drug DB integrity, multi-compartment workflows, absorption types |
| `test_nonlinear_kinetics.py` | 6 | Michaelis-Menten saturable elimination (zero/first-order limits, dose nonlinearity) |
| `test_multidose.py` | 10 | Repeated dosing vs. analytical superposition, steady-state metrics |
| `test_covariates.py` | 11 | Cockcroft-Gault, allometric & renal scaling, covariate-adjusted exposure |
| `test_patient_endpoint.py` | 3 | Covariate preview endpoint |
| `test_interactions.py` | 14 | Interaction DB integrity, pairwise screening, endpoints |
| `test_history.py` | 8 | Simulation-history persistence (service + CRUD endpoints, SQLite) |

### Manual API Test
```bash
# Health check
curl http://localhost:8000/api/health

# Get all drugs
curl http://localhost:8000/api/drugs

# Run simulation
curl -X POST http://localhost:8000/api/simulate \
  -H "Content-Type: application/json" \
  -d '{"dose": 1000, "route": "IV", "compartments": 1, "vd": 50, "cl": 5, "duration": 48, "time_points": 100}'
```

---

## 📈 Future Enhancements

- [x] Multi-dose steady-state calculations
- [x] Nonlinear (Michaelis-Menten) kinetics for Phenytoin
- [x] Patient scenario mode (covariates: age, weight, CrCl)
- [x] PDF/CSV report generation *(CSV, JSON, and printable HTML report)*
- [x] PostgreSQL persistence for simulation history *(SQLAlchemy; SQLite by default, Postgres-ready via `DATABASE_URL`)*
- [ ] User authentication & saved sessions *(history persistence is in place; per-user auth intentionally deferred — see Roadmap note below)*
- [x] Dark mode toggle
- [x] Drug-drug interaction database

> **Roadmap note:** User authentication was deliberately left for a follow-up.
> It is a security-sensitive, outward-facing feature (password hashing, token
> issuance, session management) that warrants explicit design review rather than
> an unsupervised implementation. The simulation-history store is already
> structured so a `user_id` column and auth dependency can be layered on later.

---

## 📚 References

1. Rowland, M., & Tozer, T. N. (2011). *Clinical Pharmacokinetics and Pharmacodynamics* (4th ed.)
2. Gabrielsson, J., & Weiner, D. (2016). *Pharmacokinetic and Pharmacodynamic Data Analysis* (5th ed.)
3. Gibaldi, M., & Perrier, D. (1982). *Pharmacokinetics* (2nd ed.)
4. Mager, D. E., & Jusko, W. J. (2001). General pharmacokinetic model for drugs exhibiting target-mediated drug disposition. *J Pharmacokinet Pharmacodyn*, 28(6), 507-532.

---

### Adding New Drugs

Edit `backend/app/data/drugs.json`:
```json
{
  "new_drug": {
    "name": "Drug Name",
    "category": "Therapeutic Category",
    "vd": 0.5,
    "cl": 0.1,
    "ka": 1.0,
    "route": "Oral",
    "therapeutic_min": 5,
    "therapeutic_max": 20,
    "toxic_threshold": 50,
    "dosing_interval": 12,
    "compartments": 1,
    "adverse_effects": "List of effects"
  }
}
```

---

## 📝 License

Educational use - cite as: "PK/PD Simulator v2.0 - Educational Tool"
