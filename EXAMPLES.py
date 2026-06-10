"""
Advanced Pharmacokinetic/Pharmacodynamic Simulation Examples
For educational reference and verification
"""

# Example 1: Vancomycin Standard Dosing
VANCOMYCIN_CASE = {
    "drug": "Vancomycin",
    "dose": 2000,  # mg IV bolus
    "route": "IV",
    "compartments": 2,  # More realistic
    "vd": 0.7,  # L/kg * 70kg = 49L assumed
    "cl": 0.05,  # L/h
    "expected_cmax": 2000 / 49 ≈ 41,  # µg/mL (rough estimate)
    "target_range": (10, 20),  # µg/mL trough
    "clinical_note": "High Cmax due to low Vd; trough maintained at 15 µg/mL",
    "adverse_effect_threshold": 50,  # µg/mL - nephrotoxicity risk
}

# Example 2: Gentamicin Once-Daily Dosing
GENTAMICIN_CASE = {
    "drug": "Gentamicin",
    "dose": 400,  # mg IV
    "route": "IV",
    "compartments": 2,  # Important for aminoglycosides
    "vd": 0.25,
    "cl": 0.08,
    "dosing_interval": 24,  # hours
    "expected_peak": 400 / (0.25 * 70) ≈ 23,  # µg/mL
    "target_peak": (5, 10),  # µg/mL
    "target_trough": (1, 2),  # µg/mL
    "clinical_note": "Peak-trough monitoring required; ototoxicity cumulative risk",
}

# Example 3: Oral Phenytoin with Saturation Kinetics
PHENYTOIN_CASE = {
    "drug": "Phenytoin",
    "dose": 300,  # mg oral daily
    "route": "Oral",
    "compartments": 1,
    "vd": 0.65,
    "cl": 0.005,  # Saturable! Nonlinear kinetics
    "ka": 0.2,
    "therapeutic_range": (10, 20),  # µg/mL
    "saturation": True,
    "clinical_note": """
    Phenytoin exhibits Michaelis-Menten kinetics at therapeutic doses.
    Small dose increases can cause disproportionate Cmax elevations.
    Therapeutic drug monitoring (TDM) ESSENTIAL for this drug.
    """,
}

# Example 4: Warfarin Steady-State Accumulation
WARFARIN_CASE = {
    "drug": "Warfarin",
    "dose": 5,  # mg daily
    "route": "Oral",
    "compartments": 1,
    "vd": 0.14,
    "cl": 0.002,  # Very low clearance
    "ka": 1.4,
    "half_life": 40,  # hours - very long!
    "time_to_steady_state": 200,  # hours (5 half-lives)
    "clinical_note": """
    Warfarin has a long half-life (40h) and high protein binding (99%).
    Reaches steady-state after ~5-7 days.
    INR monitoring required; many drug interactions (potent CYP450 substrate).
    """,
}

# Example 5: Digoxin Narrow Therapeutic Index
DIGOXIN_CASE = {
    "drug": "Digoxin",
    "dose": 0.5,  # mg oral loading
    "route": "Oral",
    "compartments": 1,
    "vd": 7.3,
    "cl": 0.06,
    "ka": 1.0,
    "therapeutic_min": 0.5,  # µg/L - very narrow!
    "therapeutic_max": 2.0,
    "toxic_threshold": 2.5,
    "clinical_note": """
    Digoxin has a VERY NARROW therapeutic index (0.5-2.0 µg/L).
    High risk of toxicity with small dosing errors.
    Hypokalemia dramatically increases toxicity risk.
    Requires careful monitoring in renal impairment.
    """,
}

# Example 6: Transit Compartment Absorption
TRANSIT_ABSORPTION_EXAMPLE = {
    "drug_class": "General oral absorption",
    "model": "Transit compartment (n=4)",
    "description": """
    More realistic than simple first-order absorption.
    Accounts for GI transit time through multiple compartments.
    Results in more gradual Cmax than single-exponential model.
    """,
    "parameters": {
        "dose": 1000,
        "n_transit": 4,
        "ktr": 1.5,
        "tlag": 0.5,
    },
    "expected_shape": "Smoother rise to Cmax; more realistic GI variability",
}

# Simulation Verification Checklist
VERIFICATION_CHECKLIST = """
✓ IV Bolus: Cmax = Dose / Vd (independent of time)
✓ Oral Absorption: Cmax delay = tlag + absorption time
✓ Clearance: Higher CL → Lower Cmax, faster elimination
✓ Vd: Higher Vd → Lower Cmax, slower peripheral distribution
✓ Compartments: 2-compartment shows biphasic decline
✓ Half-life: ~5 half-lives = 97% eliminated
✓ Saturation (Phenytoin): Dose increase → Disproportionate Cmax rise
✓ PD Emax: Effect saturates at high concentrations
✓ AUC: Proportional to Dose/CL
✓ Steady-state: Reached after ~5 dosing intervals for repeated dosing
"""

# Clinical Decision-Making Template
CLINICAL_DECISION_TEMPLATE = """
1. ASSESS PATIENT
   - Renal function (CL adjustment needed)
   - Hepatic function (metabolism)
   - Age, weight, comorbidities

2. SELECT DRUG
   - Clinical indication
   - PK/PD properties
   - Drug interactions

3. DETERMINE DOSING
   - Loading dose = Dose × Vd / (1 - e^(-k_e × τ))
   - Maintenance = CL × Css(target)
   - Interval based on half-life

4. SIMULATE
   - Use this tool to predict concentration-time profile
   - Verify Cmax is therapeutic, not toxic
   - Check if trough stays above MED

5. MONITOR
   - Measure serum concentration at appropriate time
   - Assess clinical response and adverse effects
   - Adjust dose/interval as needed

6. DOCUMENT
   - Reason for dosing change
   - PK/PD rationale
   - Expected outcomes
"""

if __name__ == "__main__":
    print("Educational Examples for PKPD Simulator")
    print("=" * 50)
    print(VERIFICATION_CHECKLIST)
    print("\n" + CLINICAL_DECISION_TEMPLATE)
