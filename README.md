
# Engineering Change Analytics Dashboard

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-F2C811?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-11%20Passed-brightgreen?style=flat-square)
![Version](https://img.shields.io/badge/Version-1.0-blue?style=flat-square)

## Project Overview

An end-to-end engineering change management analytics solution designed to monitor engineering change lifecycles, evaluate approval efficiency, identify departmental bottlenecks, and track overdue implementation actions.

The platform simulates a multi-facility engineering organization using reproducible synthetic data, relational database modeling, SQL analytics, DAX calculations, and interactive business intelligence visualizations.

The solution incorporates principles of Product Lifecycle Management (PLM), Engineering Change Management (ECM), configuration management, and data-driven operational improvement.

Two complementary dashboard implementations are included:

- A Python-based Streamlit dashboard for detailed operational analysis, departmental performance monitoring, historical reporting, and data exploration.
- A native Microsoft Power BI report for executive-level engineering change reporting and interactive business intelligence.

## Dashboard Preview

### Power BI Executive Overview

![Power BI Executive Overview](screenshots/powerbi-executive-overview.png)

Provides centralized executive reporting of engineering change volume, approval cycle times, closure rates, implementation workloads, and lifecycle status distribution.

Interactive slicers enable analysis across manufacturing plants, priorities, and change categories.

### Streamlit Executive Overview

![Streamlit Executive Overview](screenshots/executive-overview.png)

Provides interactive engineering change analytics with reporting-date selection, operational KPIs, monthly submission cohorts, and lifecycle status visualization.

### Departmental Bottleneck Analysis

![Departmental Bottlenecks](screenshots/departmental-bottlenecks.png)

Identifies departmental approval delays, pending reviews, implementation workloads, and potential workflow inefficiencies.

### Implementation Action and Workload Tracking

![Overdue Action Tracking](screenshots/overdue-action-tracking.png)

Monitors outstanding implementation actions, overdue departmental responsibilities, and engineering change records to support operational prioritization.

## Business Problem

Engineering organizations frequently manage complex change requests involving multiple departments, manufacturing facilities, approval stages, and implementation requirements.

Without centralized reporting, organizations may experience:

- Extended engineering approval cycles.
- Delayed implementation of approved changes.
- Limited visibility into departmental workloads.
- Accumulation of overdue implementation actions.
- Inconsistent monitoring of engineering change closure rates.
- Difficulty identifying workflow inefficiencies.
- Limited visibility into operational risks.

This project addresses these challenges by transforming engineering change records into actionable operational intelligence through relational analytics and interactive reporting.

## Project Objectives

- Monitor engineering change requests throughout their lifecycle.
- Measure engineering approval cycle times and closure rates.
- Identify departmental approval bottlenecks.
- Track outstanding and overdue implementation actions.
- Compare engineering performance across manufacturing facilities.
- Enable historical analysis through reporting-date filters.
- Validate analytical consistency across reporting platforms.
- Support data-driven process improvement and operational decision-making.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Synthetic data generation and analytics processing |
| SQL | Relational queries, aggregations, and KPI calculations |
| SQLite | Relational engineering change database |
| Pandas | Data transformation and analytical processing |
| Streamlit | Interactive operational dashboard |
| Plotly | Interactive data visualization |
| Power BI | Executive business intelligence reporting |
| DAX | Analytical measures and KPI calculations |
| Power Query M | Data importing and transformation |
| Pytest | Automated testing and data validation |
| Git / GitHub | Version control and project documentation |
| GitHub Actions | Automated test workflow configuration |

## System Architecture

```mermaid
flowchart TD
    A[Python Synthetic Data Generator] --> B[Engineering Change Dataset]

    B --> C[SQLite Database]
    B --> D[CSV Exports]

    C --> E[SQL Analytics]
    E --> F[Python KPI Processing]
    F --> G[Streamlit Dashboard]
    G --> H[Plotly Visualizations]

    D --> I[Power Query Transformations]
    I --> J[Power BI Relational Model]
    J --> K[DAX Measures]
    K --> L[Power BI Executive Report]
```

The architecture separates data generation, relational storage, analytical processing, and visualization to support modular development, reproducibility, and maintainability.

Both dashboard implementations use the same underlying synthetic engineering dataset.

## Synthetic Engineering Dataset

The dataset simulates an engineering organization operating across three fictional manufacturing facilities and six functional departments.

### Dataset Composition

| Dataset | Number of Records |
|---|---:|
| Engineering changes | 650 |
| Departmental approval records | 1,868 |
| Implementation actions | 1,646 |
| Manufacturing facilities | 3 |
| Engineering departments | 6 |
| Change categories | 5 |
| Priority levels | 4 |

### Manufacturing Facilities

| Facility | Description |
|---|---|
| Orion | Fictional manufacturing facility |
| Atlas | Fictional manufacturing facility |
| Summit | Fictional manufacturing facility |

The facility names are intentionally selected fictional identifiers. Engineering change records are assigned to facilities programmatically using a seeded random number generator.

The facilities do not represent actual company locations.

### Functional Departments

The simulated engineering change workflow includes:

- Design Engineering
- Manufacturing
- Quality
- Supply Chain
- Program Management
- Configuration Management

### Engineering Change Categories

- Design Revision
- Process Improvement
- Supplier Substitution
- Compliance Update
- Documentation

### Priority Levels

- Low
- Medium
- High
- Critical

### Data Generation Methodology

The synthetic dataset is generated programmatically using Python.

A fixed random seed ensures reproducibility when using the same generation parameters.

```python
seed = 20261129
rng = random.Random(seed)
```

Facility assignments, departmental approval stages, change categories, priorities, review durations, and implementation actions are generated using controlled randomized logic.

Department-specific review-duration distributions simulate differences in workflow complexity and approval efficiency.

Critical-priority engineering changes require additional departmental reviews and are assigned shorter simulated review durations.

The simulation includes closed, approved, pending-review, and rejected engineering changes.

All generated records are fictional and do not contain proprietary organizational, employee, customer, or product information.

## Engineering Change Lifecycle

The simulation models a sequential departmental review process followed by implementation and closure.

```mermaid
flowchart TD
    A[Engineering Change Submitted] --> B[Departmental Review]

    B --> C{Review Decision}

    C -->|Rejected| D[Change Rejected]
    C -->|Pending| E[Awaiting Decision]
    E --> B

    C -->|Approved| F{All Required Reviews Approved?}

    F -->|No| B
    F -->|Yes| G[Implementation Actions]

    G --> H{All Actions Completed?}

    H -->|No| I[Approved - Open]
    I --> G
    H -->|Yes| J[Engineering Change Closed]
```

Implementation activities are tracked independently from departmental approvals, enabling separate analysis of approval efficiency and implementation performance.

The workflow represents a simplified PLM-inspired simulation rather than a production PLM system.

## Relational Database Design

The SQLite database contains three relational tables.

### Changes

Stores primary engineering change records, including:

- Engineering change identifier.
- Change title.
- Manufacturing facility.
- Priority level.
- Change category.
- Lead department.
- Required approval count.
- Creation timestamp.
- Submission timestamp.
- Approval timestamp.
- Closure timestamp.
- Lifecycle status.
- Data classification.

### Approvals

Stores departmental approval and review records, including:

- Approval identifier.
- Associated engineering change identifier.
- Approval stage number.
- Reviewing department.
- Reviewer identifier.
- Assignment timestamp.
- Review deadline.
- Decision timestamp.
- Approval decision.
- Review notes.

### Actions

Stores implementation and follow-up activities, including:

- Implementation action identifier.
- Associated engineering change identifier.
- Responsible department.
- Action owner identifier.
- Action description.
- Opening timestamp.
- Due timestamp.
- Completion timestamp.
- Action status.

### Entity Relationship Diagram

```mermaid
erDiagram
    CHANGES ||--o{ APPROVALS : requires
    CHANGES ||--o{ ACTIONS : contains

    CHANGES {
        string change_id PK
        string title
        string plant
        string priority
        string category
        string lead_department
        int required_approvals
        datetime created_at
        datetime submitted_at
        datetime approved_at
        datetime closed_at
        string status
        string data_classification
    }

    APPROVALS {
        string approval_id PK
        string change_id FK
        int stage_number
        string department
        string reviewer_id
        datetime assigned_at
        datetime due_at
        datetime decided_at
        string decision
        string notes
    }

    ACTIONS {
        string action_id PK
        string change_id FK
        string department
        string owner_id
        string description
        datetime opened_at
        datetime due_at
        datetime completed_at
        string status
    }
```

One-to-many relationships connect engineering changes to their associated departmental approval records and implementation actions.

Foreign-key constraints maintain referential integrity.

Approval and action tables are analyzed independently to prevent duplicate record counts caused by joining multiple child records directly.

## Key Performance Indicators

| KPI | Definition |
|---|---|
| Submitted Changes | Engineering changes submitted by the selected reporting date |
| Closed Changes | Engineering changes closed by the selected reporting date |
| Closure Rate | Closed engineering changes divided by submitted engineering changes |
| Approved Changes | Engineering changes that have received final approval |
| Average Approval Cycle | Average elapsed days between submission and final approval |
| Average End-to-End Cycle | Average elapsed days between submission and closure |
| Open Actions | Implementation actions opened but not completed by the reporting date |
| Overdue Actions | Open implementation actions with deadlines strictly preceding the reporting date |
| Overdue Action Rate | Overdue implementation actions divided by open actions |
| Pending Approvals | Assigned departmental reviews awaiting a decision |
| Average Department Review | Average elapsed days between review assignment and approval |
| Late Approved Reviews | Approved reviews completed after their deadlines |
| Completed Actions | Implementation actions completed by the reporting date |

The analytical layer uses explicit reporting-date logic to support reproducible snapshot-based evaluation.

## Baseline Analytics Results

**Reporting Snapshot: November 29, 2026**

| Performance Indicator | Result |
|---|---:|
| Submitted Engineering Changes | 650 |
| Closed Engineering Changes | 450 |
| Closure Rate | 69.2% |
| Average Approval Cycle | 19.7 days |
| Open Implementation Actions | 159 |
| Overdue Implementation Actions | 137 |
| Overdue Action Rate | 86.2% |

### Departmental Approval Performance

| Department | Average Approved Review Duration |
|---|---:|
| Supply Chain | 10.7 days |
| Quality | 8.0 days |
| Configuration Management | 5.9 days |
| Manufacturing | 5.0 days |
| Design Engineering | 3.9 days |
| Program Management | 2.9 days |

### Key Analytical Findings

- Approximately 69.2% of submitted engineering changes have reached closure.
- The average engineering approval cycle is 19.7 days.
- Supply Chain exhibits the longest average departmental approval duration in the simulated dataset.
- Quality represents another potential approval bottleneck.
- Approximately 86.2% of outstanding implementation actions are overdue.
- The implementation backlog highlights potential opportunities for workload prioritization and process improvement.

These findings demonstrate how engineering analytics can support operational reviews and identify areas requiring further investigation.

The results reflect intentionally simulated operational conditions and are not measurements of an actual organization.

## Streamlit Dashboard

The Streamlit dashboard provides detailed operational analytics and interactive data exploration.

### Dashboard Features

- Executive KPI cards.
- Monthly engineering change submission and closure cohorts.
- Lifecycle status distribution.
- Departmental approval bottleneck analysis.
- Open and overdue implementation actions by department.
- Pending departmental approval counts.
- Departmental workload detail.
- Engineering change register.
- Filtered CSV data exports.
- Historical reporting-date selection.

### Available Filters

| Filter | Function |
|---|---|
| As-of Date | Evaluate historical engineering change performance |
| Manufacturing Plant | Compare engineering change activity across facilities |
| Priority | Analyze changes according to urgency |
| Change Category | Evaluate different types of engineering changes |

Filters dynamically update dashboard metrics, visualizations, and the engineering change register.

### Reporting Methodology

Monthly submission and closure visualizations use submission-month cohorts.

The closure series represents the number of changes from each submission cohort that have closed by the selected reporting date, rather than the number of actual closure events occurring during each calendar month.

Recent submission cohorts may naturally exhibit lower closure rates because they have had less time to complete the engineering change lifecycle.

The engineering change register displays stored lifecycle statuses, while historical KPI calculations use reporting-date logic.

Historical lifecycle classification has limitations, including the use of stored rejection status.

## Power BI Implementation

The project includes a native Microsoft Power BI report developed using Power Query transformations, relational data modeling, and 14 DAX analytical measures.

The Power BI implementation focuses on executive-level engineering change reporting and interactive business intelligence.

### Download the Power BI Report

[Engineering Change Analytics Dashboard (.pbix)](powerbi/Engineering_Change_Analytics.pbix)

Microsoft Power BI Desktop is required to open the report.

### Executive Change Management Report

![Power BI Executive Overview](screenshots/powerbi-executive-overview.png)

The executive report provides:

- Five executive KPI cards.
- Monthly submission and closure cohort analysis.
- Engineering change lifecycle distribution.
- Manufacturing plant slicer.
- Priority slicer.
- Change category slicer.
- Interactive visual filtering.
- Reproducible reporting-date calculations.

### Power BI Relational Data Model

![Power BI Relational Data Model](screenshots/powerbi-data-model.png)

The Power BI semantic model establishes one-to-many relationships between engineering changes, departmental approvals, and implementation actions.

| Primary Table | Related Table | Cardinality | Filter Direction |
|---|---|---|---|
| Changes | Approvals | One-to-Many (1:*) | Single |
| Changes | Actions | One-to-Many (1:*) | Single |

Both relationships are active and use single-direction cross-filtering from the Changes table.

This enables consistent analysis across manufacturing plants, priorities, and change categories while avoiding ambiguous relationship paths.

### DAX Analytical Measures

The Power BI report includes the following 14 measures:

| Measure | Purpose |
|---|---|
| As Of Date | Establishes the reporting snapshot |
| Submitted Changes | Counts submitted engineering changes |
| Closed Changes | Counts completed engineering changes |
| Closure Rate | Measures change closure efficiency |
| Approved Changes | Counts changes receiving final approval |
| Average Approval Cycle (Days) | Measures approval processing duration |
| Average End-to-End Cycle (Days) | Measures submission-to-closure duration |
| Open Actions | Counts outstanding implementation actions |
| Overdue Actions | Counts overdue outstanding actions |
| Overdue Action Rate | Measures the percentage of open actions overdue |
| Pending Approvals | Counts outstanding departmental decisions |
| Average Department Review (Days) | Measures departmental approval duration |
| Late Approved Reviews | Counts reviews approved after deadlines |
| Completed Actions | Counts completed implementation actions |

The DAX implementation uses a fixed reporting snapshot of November 29, 2026.

### Cross-Platform Analytical Validation

The five executive KPI values displayed in Power BI were compared against the Python and SQL-powered Streamlit dashboard.

| KPI | Streamlit | Power BI | Result |
|---|---:|---:|---|
| Submitted Changes | 650 | 650 | Match |
| Closure Rate | 69.2% | 69.2% | Match |
| Average Approval Cycle | 19.7 days | 19.7 days | Match |
| Open Actions | 159 | 159 | Match |
| Overdue Actions | 137 | 137 | Match |

All five displayed executive KPIs matched at the baseline reporting snapshot and displayed precision.

Manufacturing plant filtering was also demonstrated in Power BI.

Comprehensive validation of every DAX measure and filter combination remains a future enhancement.

### Power BI Implementation Status

| Component | Status |
|---|---|
| CSV dataset preparation | Complete |
| Power Query transformations | Complete |
| Dataset imports | Complete |
| Relational data model | Complete |
| Active one-to-many relationships | Complete |
| DAX measure implementation | 14 measures created |
| Executive Overview report | Complete |
| Five baseline KPI comparisons | Verified |
| Native Power BI report | Included in Version 1.0 |
| Dedicated departmental report | Future enhancement |
| Dedicated implementation risk report | Future enhancement |
| Dedicated engineering change register | Future enhancement |

Detailed departmental bottleneck analysis, implementation action tracking, and the engineering change register are currently available through the Streamlit dashboard.

For Power BI configuration and reproduction instructions, refer to:

[Power BI Model Setup](powerbi/MODEL_SETUP.md)

## Automated Testing and Validation

The project includes 11 automated tests implemented using Pytest.

| Test | Status |
|---|---|
| Deterministic data generation | Passed |
| Random seed variation | Passed |
| Record counts and foreign-key integrity | Passed |
| Engineering workflow status validation | Passed |
| Closed change approval and action validation | Passed |
| KPI calculation bounds | Passed |
| Filtered dataset validation | Passed |
| Historical snapshot validation | Passed |
| SQL views and departmental validation | Passed |
| Synthetic data privacy validation | Passed |
| Missing timestamp and SQL NULL handling | Passed |

### Test Execution Results

```text
========================== 11 passed in 0.58s ===========================
```

All 11 tests passed in a local Windows environment using Python 3.14.

The automated tests validate data integrity, reproducibility, relational consistency, workflow rules, and analytical calculations.

SQLite database connections are explicitly closed in the data generation and test routines to ensure compatibility with Windows temporary-file cleanup.

The repository also includes a GitHub Actions workflow configuration for automated test execution.

### Run Automated Tests

```powershell
python -m pytest -v
```

The automated Python tests do not directly execute Power BI DAX measures. Power BI analytical validation is performed separately through cross-platform comparisons.

## Project Structure

```text
engineering-change-analytics-dashboard/
|
|-- .github/
|   `-- workflows/
|       `-- tests.yml
|
|-- data/
|   |-- changes.csv
|   |-- approvals.csv
|   |-- actions.csv
|   `-- engineering_changes.sqlite
|
|-- docs/
|   `-- PROJECT_OVERVIEW.md
|
|-- powerbi/
|   |-- Engineering_Change_Analytics.pbix
|   |-- PowerQuery_Changes.m
|   |-- PowerQuery_Approvals.m
|   |-- PowerQuery_Actions.m
|   |-- measures.dax
|   `-- MODEL_SETUP.md
|
|-- screenshots/
|   |-- executive-overview.png
|   |-- departmental-bottlenecks.png
|   |-- overdue-action-tracking.png
|   |-- powerbi-executive-overview.png
|   `-- powerbi-data-model.png
|
|-- sql/
|   `-- analytics.sql
|
|-- src/
|   |-- generate_data.py
|   |-- metrics.py
|   `-- dashboard.py
|
|-- tests/
|   `-- test_project.py
|
|-- .gitignore
|-- requirements.txt
`-- README.md
```

## Installation and Setup

### Prerequisites

- Python 3
- Git
- A web browser
- Microsoft Power BI Desktop for opening the native Power BI report

Power BI Desktop is not required to run the Streamlit dashboard.

### 1. Clone the Repository

```bash
git clone https://github.com/Pooja-kann/engineering-change-analytics-dashboard.git
```

Navigate to the project directory:

```bash
cd engineering-change-analytics-dashboard
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Generate Engineering Data

The repository includes the generated baseline dataset.

To regenerate the dataset:

```bash
python src/generate_data.py
```

To generate a reproducible dataset with custom parameters:

```bash
python src/generate_data.py --count 650 --seed 20261129 --as-of 2026-11-29
```

Regeneration rebuilds the local SQLite database and CSV exports.

### 5. Run Automated Tests

```bash
python -m pytest -v
```

Expected result:

```text
11 passed
```

### 6. Launch the Streamlit Dashboard

```bash
streamlit run src/dashboard.py
```

Open the following address in a web browser:

```text
http://localhost:8501
```

### 7. Open the Power BI Report

Navigate to:

```text
powerbi/Engineering_Change_Analytics.pbix
```

Open the file using Microsoft Power BI Desktop.

The report contains imported synthetic data, the relational model, DAX measures, and executive report visualizations.

To refresh the datasets from a different computer, update the Power Query source paths to reference the local CSV files.

See [Power BI Model Setup](powerbi/MODEL_SETUP.md) for detailed instructions.

## Engineering and Business Applications

The architecture and analytical methodology demonstrated in this project can be applied to:

- Engineering Change Management (ECM).
- Product Lifecycle Management (PLM).
- Configuration management.
- Manufacturing process improvement.
- Engineering workflow optimization.
- Departmental performance reporting.
- Approval and implementation tracking.
- Operational risk identification.
- Engineering management decision support.

The project demonstrates how relational data modeling, software engineering, and business intelligence can complement engineering change-control processes.

## Future Enhancements

- Dedicated Power BI departmental bottleneck report.
- Power BI implementation risk and action tracking report.
- Interactive Power BI engineering change register.
- Dynamic historical reporting-date selection in Power BI.
- Comprehensive validation of all DAX measures and filter combinations.
- Integration with properly authorized PLM and ERP data exports.
- Siemens Teamcenter and SAP data compatibility.
- Department-specific service-level agreement monitoring.
- Engineering change revision and version tracking.
- Automated overdue action notifications.
- Predictive approval delay analysis.
- Role-based dashboard access.
- Enterprise data refresh scheduling.
- Cloud-based database and dashboard deployment.

## Data Privacy and Disclaimer

All datasets, manufacturing facility names, employee identifiers, engineering changes, approval records, and implementation actions used in this project are synthetic.

The project was independently developed for educational, technical, and portfolio demonstration purposes.

It is not affiliated with, sponsored by, or developed on behalf of Mitsubishi Heavy Industries, Siemens, SAP, or any other organization.

No proprietary corporate information, internal engineering documentation, or confidential operational data was used.

References to PLM, ERP, and engineering change management systems describe potential application areas and industry concepts rather than existing integrations.

## Author

**Pooja Kannan**

B.S. Computer Science  
University of Central Florida

- [GitHub](https://github.com/Pooja-kann)
- [LinkedIn](https://www.linkedin.com/in/pooja-kann)

---

Engineering Change Management | Product Lifecycle Management | Business Intelligence | Data Analytics | Process Improvement
