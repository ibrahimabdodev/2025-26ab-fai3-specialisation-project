# Business Requirement Document (BRD)

**Project Name:** [TB Truck maintainance]  
**Status:** [Final]  
**Last Updated:** [18/09/2025]  
**Authors:** [Abdo, Ibrahim; Salop, Maria; Scheer, Lotte van der; Stacie, Sasha; Vos, Nils.]  
**Collaborators:** [Davarynejad, Mohsen; Frank van Zantvoort]

## Table of Contents

1. [Sign-off Grid](#sign-off-grid)
2. [Problem Statement](#problem-statement)
3. [Background & Context](#background--context)
4. [Business Impact Metrics](#business-impact-metrics)
5. [Business Requirements](#business-requirements)
6. [Key Dates](#key-dates)
7. [Resources](#resources)

## Sign-off Grid

| Team Member            | Role                 | Date       |
| ---------------------- | -------------------- | ---------- |
| Frank van Zantvoort    | TB Stakeholder/SME   | TBD        |
| Mohsen                 | BUas Project Mentor  | TBD        |
| Nils Vos               | Data Engineer        | 18/09/2025 |
| Sasha Stacie           | Data Scientist       | 18/09/2025 |
| Ibrahim Abdo           | Data Scientist       | 18/09/2025 |
| Maria Salop            | Data Engineer        | 18/09/2025 |
| Lotte van der Scheer   | Analytics Translator | 18/09/2025 |

---

## Problem Statement

Van Tilburg-Bastianen (TB), Europe’s largest DAF dealer, currently relies on **reactive maintenance** which results in high costs, unplanned truck breakdowns, and reduced customer satisfaction. Despite having nearly 20 years of historical maintenance data, TB lacks an **integrated analytical system** to predict component failures.  

This project aims to design and implement a **predictive maintenance system** that integrates heterogeneous data sources and automates **monthly predictive workflows**, enabling TB to reduce downtime, lower costs, and enhance service reliability.  

---

## Background & Context

The European commercial vehicle maintenance sector is shifting toward predictive maintenance. Industry leaders (Volvo, Scania, Mercedes-Benz) have achieved **10–15% cost reductions**, **8% uptime improvement**, and **20% fewer breakdowns**.  

**Client Context:** TB operates across the Netherlands, Germany, and Poland with 20+ service locations and 700+ employees. They hold SQL databases, PDF diagnostic reports (DAF DAVIE), Excel maintenance records, RDW open data, and limited rFMS telematics — but no integrated predictive solution.  

**Problem Justification:**  
- Current reactive approach causes cascading costs (emergency repairs, customer dissatisfaction, lost revenue).  
- Projected savings: €250 per truck/month.  
- Opportunity to turn fragmented data into actionable predictive insights.  

**Scope:**  
- **Included:** Data integration, ML model development, ETL pipelines, monthly workflow automation, pilot testing.  
- **Excluded:** Real-time sensor installations, non-DAF vehicles, complete infrastructure overhaul, non-Dutch operations.  

---

## Business Impact Metrics

- **Cost Savings:** Target €250/month/truck in maintenance savings.  
- **Breakdown Reduction:** ≥15% fewer unplanned breakdowns in flagged trucks.  
- **Fleet Uptime:** ≥8% improvement in uptime compared to baseline.  
- **Operational Adoption:** Monthly predictive reports used in ≥70% of scheduling/planning decisions.  
- **Stakeholder Satisfaction:** ≥80% of mechanics and planners find recommendations actionable.  

---

## Business Requirements

| Requirements                                                | Priority | Notes                                                           |
| ----------------------------------------------------------- | -------- | --------------------------------------------------------------- |
| Monthly automated predictive maintenance reports            | P0       | Core deliverable generating prioritized truck maintenance lists |
| ≥70% prediction accuracy for component failures             | P0       | Minimum threshold for business value and user trust             |
| Integration of all 5 data sources (SQL/PDF/Excel/RDW/rFMS)  | P0       | Foundation for comprehensive predictive insights                |
| GDPR compliance across Netherlands operations               | P0       | Legal requirement for data handling and storage                 |
| Role-based dashboard access (mechanics, planners, managers) | P1       | User-specific interfaces for actionable insights                |
| Citrix environment compatibility                            | P0       | Must function within existing IT constraints                    |
| Model explainability for mechanic understanding             | P1       | Predictions must include reasoning for user adoption            |
| Mobile-friendly reporting interface                         | P1       | Field access for operational teams                              |
| Historical trend analysis and pattern recognition           | P1       | Enhanced insights for strategic maintenance planning            |
| Integration with existing dealer management systems         | P1       | Workflow integration for adoption success                       |

---

## Key Dates

| Phase              | Artifact                                      | Date       | Owner                   | Status      |
| ------------------ | --------------------------------------------- | ---------- | ----------------------- | ----------- |
| Problem Scoping    | BRD, Feasibility Analysis                     | 17/09/2025 | Ibrahim (DS), Maria (DE)| Done        |
| Data Understanding | Data Quality Report & Initial Analysis        | 01/10/2025 | Maria (DE), Nils (DE)   | In Progress |
| Data Preparation   | ETL/Data Pipeline & Feature Engineering       | 15/11/2025 | Maria (DE), Nils (DE)   | Not Started |
| Model Development  | Benchmark ML Model & Validation               | 15/11/2025 | Ibrahim (DS), Sasha (DS)| In Progress |
| Model Evaluation   | Performance Assessment & Business Validation  | 15/12/2025 | Ibrahim (DS), Lotte (AT)| Not Started |
| Pilot Testing      | Predictive Maintenance Workflow (monthly)     | 01/01/2026 | Lotte (AT), All Team    | Not Started |
| Final Delivery     | Project Documentation & Presentation          | 22/01/2025 | All Team                | Planned     |
| Project Completion | Final Report & Handover                       | 23/01/2025 | All Team                | Planned     |

---

## Resources

* Requirements Traceability Matrix: https://github.com/BredaUniversityADSAI/2025-26ab-fai3-specialisation-project-team-tb_predictive_maintainance/blob/main/docs/Requirements_Traceability_Matrix.pdf
* Research Proposal Draft: https://github.com/BredaUniversityADSAI/2025-26ab-fai3-specialisation-project-team-tb_predictive_maintainance/blob/main/docs/Research%20Proposal%20Draft.pdf
* Project Scooping Document: https://github.com/BredaUniversityADSAI/2025-26ab-fai3-specialisation-project-team-tb_predictive_maintainance/blob/main/docs/Project%20Scoping%20Task.pdf
* GitHub Repository: https://github.com/BredaUniversityADSAI/2025-26ab-fai3-specialisation-project-team-tb_predictive_maintainance/tree/main
* Project Management Board (Azure): https://dev.azure.com/2025-ADSAI-Y3AB/Predictive%20Truck%20Maintaince%20-%20DAF/_boards/board/t/Predictive%20Truck%20Maintaince%20-%20DAF%20Team/Issues
* Risk Assessment Matrix: https://github.com/BredaUniversityADSAI/2025-26ab-fai3-specialisation-project-team-tb_predictive_maintainance/blob/main/docs/risk_management_task/Risk%20Assessment%20Matrix.pdf


## Appendix
- On October 13th, following a detailed review and discussion, the project stakeholders and the project team collectively agreed to adjust the primary focus of the initiative. Instead of concentrating on garbage trucks, the decision was made to prioritize trucks equipped with connected devices and identifiable Vehicle Identification Numbers (VINs). This strategic shift aims to enhance the accuracy and quality of data collection, enabling more comprehensive insights into vehicle performance, usage patterns, and system integration. The new focus is expected to support more informed decision-making and improve the overall effectiveness of the project’s data-driven objectives.