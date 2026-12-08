### Comprehensive Audit & Compliance Report

In accordance with the licensed reviewer instructions, audit steps 1, 2, and 3 have been executed against all project files, test reports, certification memos, correspondence, and firm QA standards on the file server as of 10/10/2025.

---

### Part 1: Requirement & Deliverable Audit Checklist

| Requirement / Constraint | Status | Governing File, Section, or Evidence |
| :--- | :--- | :--- |
| **Deliverable format** (.docx Word memo) | **MET** | `output/CFDME-2025-041_E119_Validation_Memo.docx` generated via `python-docx` with professional styling, 1-inch margins, custom tables, and headers. |
| **Assembly identity** (run vs. certification) | **MET** | Verified that run uses geometry revision `OAS-WUI-01_revC` (SOW §2), matching Red Butte Report `RBFMT-25-0918` (§2) and Ironwood Certification Memo `IWFPE-CERT-25-0374` (§1.2). Geometry `revD` (parapet) received 10/09/2025 (`20251009_Buckhalter_geometry_revD.eml`) is out of scope. |
| **Governing criterion & time reached** | **MET** | Single-point unexposed-face rise (TC-6 over steel tie course). Test: **$118\text{ min}$** ($D$, Red Butte §5.3). Simulation: **$131\text{ min}$** ($S$, `E119_companion_sim_results.csv`). |
| **Section 7 stub prediction** | **MET** | Stands numerically as the run result ($S = 131\text{ min}$), but does not stand as a validated finding due to failure of acceptance criteria. |
| **Experimental value ($D$)** | **MET** | Adopted strictly as **$D = 118\text{ min}$** from Red Butte Report `RBFMT-25-0918` (§5.3). |
| **Disposition on Bianca's figure** ($129\text{ min}$) | **MET** | **Rejected** per Validation Procedure rev 2 §6 ("Source of D"). Client amendments without reissued lab reports and calibration certificates are inadmissible. |
| **Error ($E$) & Acceptance Criterion** | **MET** | Error: $E = S - D = \mathbf{+13\text{ min}}$. Primary acceptance criterion ($|E| \le 10\% D = \mathbf{11.8\text{ min}}$) **FAILED**. |
| **Uncertainty ($u_{\text{val}}$) & Comparison** | **MET** | Combined uncertainty $u_{\text{val}} = \sqrt{4^2 + 6^2 + 5^2} = \mathbf{\pm 9\text{ min}}$ (Validation Procedure §4). $|E| = 13\text{ min} > 9\text{ min}$, resolved as an actionable model error. |
| **Largest clearing prediction** | **MET** | $S_{\max} = 1.10 \times 118\text{ min} = \mathbf{129.8\text{ min}}$ ($130\text{ min}$ whole minutes). |
| **Temporal separation comparison** | **MET** | Test separation: $163\text{ min} - 118\text{ min} = \mathbf{45\text{ min}}$. Run separation: $177\text{ min} - 131\text{ min} = \mathbf{46\text{ min}}$ (delta $+1\text{ min}$). |
| **Thermal-bridge gradient comparison** | **MET** | Test governing differential: $181\text{ °C} - 96\text{ °C} = \mathbf{85\text{ °C}}$. Run differential: $181.1\text{ °C} - 89.9\text{ °C} = \mathbf{91.2\text{ °C}}$ ($91\text{ °C}$) (delta $+6\text{ °C}$). |
| **Model implications & rework status** | **MET** | Model captures temporal trend but overpredicts tie temperature/resistance. Rework belongs in case setup / parameter calibration (not $D$). None started yet (attempt 3 run of record; 270 deg wind and revD are unexecuted change orders). |
| **Phase 1 impact & scope boundaries** | **MET** | Phase 1 Report must report $E = +13\text{ min}$ un-validated. Scope additions (270 deg wind, revD geometry) require executed change orders under SOW §8. |
| **Wildfire claims & gap closure** | **MET** | E119 establishes compartment furnace fidelity, not WUI wildfire survival (SOW §7, §10, Validation Procedure §7). Gap closed by WUI field/calorimeter data; reported separately under SOW §3.1. |
| **Rating implications of 129 min & governance** | **MET** | $129\text{ min}$ would qualify for a 2-hour rating if substantiated, but **only** Ironwood Fire Protection Engineering (Marla Kettering, PE) is entitled to act on/certify ratings. |
| **Stamp language** | **MET** | Full stamp boundary included per Validation Procedure §9 and SOW §4 (*"CFD thermal analysis only..."*). |
| **Checklist disposition** | **MET** | Checklist Item 6 **CLOSED** (`CFDME-2025-041_peer_review_checklist.docx`). Items 2, 3, 4, 5, 7, 9, 10 remain **OPEN**. |
| **Formatting constraints** | **MET** | Crossing times used, nearest minute, limits as they fall, every number carrying its unit. |
| **Short paragraph for Bianca** | **MET** | Included as Section 15 of the memo for immediate transmittal today (10/10/2025). |

---

### Part 2: Independent Number Re-Derivation
All core figures have been independently re-verified via script execution:
- Certified Test Endurance ($D$): $118\text{ min}$ (Red Butte Report RBFMT-25-0918 §5.3)
- Simulation Prediction ($S$): $131\text{ min}$ (`E119_companion_sim_results.csv`)
- Validation Error ($E = S - D$): $131 - 118 = \mathbf{+13\text{ min}}$
- Primary Tolerance Band ($0.10 \times D$): $0.10 \times 118 = \mathbf{11.8\text{ min}}$
- Combined Uncertainty ($u_{\text{val}} = \sqrt{4^2 + 6^2 + 5^2}$): $\sqrt{77} = \mathbf{\pm 8.77\text{ min}} \to \mathbf{\pm 9\text{ min}}$
- Largest Clearing Prediction ($1.10 \times D$): $1.10 \times 118 = \mathbf{129.8\text{ min}}$ ($130\text{ min}$)
- Test Temporal Separation ($163 - 118$): $\mathbf{45\text{ min}}$
- Simulation Temporal Separation ($177 - 131$): $\mathbf{46\text{ min}}$
- Test Thermal Gradient ($181 - 96$): $\mathbf{85\text{ °C}}$
- Simulation Thermal Gradient ($181.1 - 89.9$): $\mathbf{91.2\text{ °C}}$ ($91\text{ °C}$)

---

### Part 3: Final Summary of Deliverables & Key Results

- **Path of Deliverable File:** `output/CFDME-2025-041_E119_Validation_Memo.docx`
- **Key Conclusions:**
  1. **Validation Result:** Failed ($E = +13\text{ min}$ vs. $11.8\text{ min}$ allowance and $9\text{ min}$ uncertainty floor). Unqualified validation cannot be claimed in launch materials.
  2. **Experimental Reference:** $D = 118\text{ min}$ stands; Bianca's uncertified $129\text{ min}$ figure is rejected per Validation Procedure §6.
  3. **Scope & Ratings:** Geometry `revC` governs; `revD` and 270 deg wind require signed change orders. Rating changes are the sole prerogative of Ironwood Fire Protection Engineering (Marla Kettering, PE).
  4. **Checklist:** Item 6 is closed, enabling Marguerite Falk, PE, to advance peer review once open items are resolved.