
# Power BI Model Setup

## Engineering Change Analytics Dashboard — Version 1.0

This document describes the implementation, configuration, reproduction, and validation of the Microsoft Power BI component of the Engineering Change Analytics Dashboard.

The project includes a native Power BI report containing imported synthetic engineering datasets, a relational semantic model, 14 DAX analytical measures, and an interactive Executive Overview report.

The Power BI implementation complements the Python, SQLite, SQL, and Streamlit analytics platform.

## 1. Included Power BI Files

| File | Description |
|---|---|
| Engineering_Change_Analytics.pbix | Native Power BI executive report |
| PowerQuery_Changes.m | Engineering change dataset import and transformation |
| PowerQuery_Approvals.m | Departmental approval dataset import and transformation |
| PowerQuery_Actions.m | Implementation action dataset import and transformation |
| measures.dax | Reference DAX analytical measures |
| MODEL_SETUP.md | Technical implementation documentation |

The CSV source datasets are located in the project's `data/` directory.

The PBIX report is intended to be the primary Power BI deliverable.

## 2. Software Requirements

- Microsoft Power BI Desktop.
- Local access to the project repository.
- CSV source datasets included in the repository.
- Windows operating system for Power BI Desktop.

Power BI Desktop is sufficient for opening and modifying the local report.

Publishing to the Power BI Service is not required.

## 3. Open the Completed Report

Navigate to:

```text
powerbi/Engineering_Change_Analytics.pbix
```

Open the report using Microsoft Power BI Desktop.

The report includes imported engineering change data, departmental approval records, implementation actions, model relationships, DAX measures, and executive report visualizations.

The imported report can be viewed without reconnecting to the original CSV source directory.

Refreshing the datasets requires valid local source file paths.

### Executive Overview

![Power BI Executive Overview](../screenshots/powerbi-executive-overview.png)

## 4. Configure Local Data Sources

The Power BI report uses three CSV source datasets.

| Dataset | Expected Records |
|---|---:|
| changes.csv | 650 |
| approvals.csv | 1,868 |
| actions.csv | 1,646 |

The datasets are located in:

```text
data/changes.csv
data/approvals.csv
data/actions.csv
```

Because Power BI Desktop may store absolute source file paths, users opening the report on another computer may need to update the source locations before refreshing.

### Option A: Modify Existing Data Source Paths

1. Open the PBIX report.
2. Select Home.
3. Select Transform data.
4. Open Data source settings.
5. Select the existing CSV source.
6. Select Change Source.
7. Navigate to the corresponding CSV file in the local project directory.
8. Repeat for all three datasets.
9. Select Close & Apply.
10. Refresh the report.

If the source location cannot be modified through Data source settings, edit the Source step or use the Advanced Editor in Power Query.

### Option B: Configure a Reusable Project Folder Parameter

A reusable Power Query parameter can simplify configuration across computers.

In Power Query Editor:

1. Select Home.
2. Select Manage Parameters.
3. Create a new parameter.
4. Name it `ProjectFolder`.
5. Set its data type to Text.
6. Enter the absolute path to the local project root.

Example:

```text
C:\Projects\engineering-change-analytics-dashboard
```

Do not include a trailing directory separator.

Update the Source expression for each query to reference the parameter.

Changes dataset:

```powerquery
Source = Csv.Document(
    File.Contents(ProjectFolder & "\data\changes.csv"),
    [
        Delimiter = ",",
        Encoding = 65001,
        QuoteStyle = QuoteStyle.Csv
    ]
)
```

Approvals dataset:

```powerquery
Source = Csv.Document(
    File.Contents(ProjectFolder & "\data\approvals.csv"),
    [
        Delimiter = ",",
        Encoding = 65001,
        QuoteStyle = QuoteStyle.Csv
    ]
)
```

Actions dataset:

```powerquery
Source = Csv.Document(
    File.Contents(ProjectFolder & "\data\actions.csv"),
    [
        Delimiter = ",",
        Encoding = 65001,
        QuoteStyle = QuoteStyle.Csv
    ]
)
```

The parameter-based configuration is an optional portability improvement.

Users can alternatively modify the existing absolute paths.

## 5. Rebuild the Power BI Model from Source

The following instructions describe how to reproduce the report's data model without relying on the included PBIX file.

### Step 1: Create a Blank Report

Open Microsoft Power BI Desktop and create a blank report.

Select:

```text
Home > Transform data
```

### Step 2: Import the Changes Dataset

Create a new blank query.

Open the Advanced Editor and paste the contents of:

```text
PowerQuery_Changes.m
```

Replace:

```text
C:\REPLACE_WITH_PROJECT_PATH
```

with the absolute path to the local project directory.

Rename the query:

```text
Changes
```

Expected number of records: 650.

### Step 3: Import the Approvals Dataset

Create another blank query and paste the contents of:

```text
PowerQuery_Approvals.m
```

Update the source path.

Rename the query:

```text
Approvals
```

Expected number of records: 1,868.

### Step 4: Import the Actions Dataset

Create another blank query and paste the contents of:

```text
PowerQuery_Actions.m
```

Update the source path.

Rename the query:

```text
Actions
```

Expected number of records: 1,646.

### Step 5: Apply the Transformations

Select:

```text
Home > Close & Apply
```

Confirm that all three tables appear in the Power BI Data panel.

Alternatively, use Home > Get Data > Text/CSV to import each dataset manually.

## 6. Data Types and Transformations

Correct data types are required for consistent relational modeling and analytical calculations.

### Changes Table

| Column | Data Type |
|---|---|
| change_id | Text |
| title | Text |
| category | Text |
| priority | Text |
| plant | Text |
| lead_department | Text |
| created_at | Date/Time |
| submitted_at | Date/Time |
| approved_at | Date/Time |
| closed_at | Date/Time |
| status | Text |
| required_approvals | Whole Number |
| data_classification | Text |

### Approvals Table

| Column | Data Type |
|---|---|
| approval_id | Text |
| change_id | Text |
| stage_number | Whole Number |
| department | Text |
| reviewer_id | Text |
| assigned_at | Date/Time |
| due_at | Date/Time |
| decided_at | Date/Time |
| decision | Text |
| notes | Text |

### Actions Table

| Column | Data Type |
|---|---|
| action_id | Text |
| change_id | Text |
| department | Text |
| owner_id | Text |
| description | Text |
| opened_at | Date/Time |
| due_at | Date/Time |
| completed_at | Date/Time |
| status | Text |

Empty timestamp values must remain null during Power Query transformations.

Missing approval and completion timestamps represent incomplete workflow events and must not be replaced with arbitrary dates.

If date conversion issues occur, use the English (United States) locale where appropriate.

## 7. Relational Data Model

The semantic model contains three related tables.

### Model Diagram

![Power BI Relational Data Model](../screenshots/powerbi-data-model.png)

### Relationships

| From | To | Cardinality | Cross-Filter Direction |
|---|---|---|---|
| Changes[change_id] | Approvals[change_id] | One-to-Many (1:*) | Single |
| Changes[change_id] | Actions[change_id] | One-to-Many (1:*) | Single |

Both relationships must be active.

The Changes table is the parent table. Approvals and Actions contain multiple child records associated with individual engineering changes.

### Relationship Configuration

1. Open Model view.
2. Select Manage relationships.
3. Create a relationship using Changes[change_id] and Approvals[change_id].
4. Set cardinality to One-to-Many.
5. Set cross-filter direction to Single.
6. Enable the active relationship option.
7. Repeat for Changes[change_id] and Actions[change_id].

### Filtering Methodology

Use fields from the Changes table to filter the engineering change cohort:

- Changes[plant]
- Changes[priority]
- Changes[category]
- Changes[status]

These filters propagate to associated departmental approval records and implementation actions.

Department-specific approval analysis should use:

```text
Approvals[department]
```

Department-specific implementation action analysis should use:

```text
Actions[department]
```

Changes[lead_department] identifies the department responsible for the primary change record and is not equivalent to the reviewing department or action-owning department.

Do not create a direct relationship between Approvals and Actions.

A direct fact-to-fact relationship can introduce ambiguous filtering and incorrect aggregations.

## 8. Reporting Snapshot

The Power BI implementation uses the following fixed reporting date:

```dax
As Of Date = DATE(2026, 11, 29)
```

The snapshot date ensures that analytical results remain reproducible when the report is opened at a later time.

Measures generally use an exclusive cutoff at the beginning of the following day:

```dax
VAR Cutoff = [As Of Date] + 1
```

A timestamp occurring before this cutoff is included in the reporting snapshot.

Overdue implementation actions use a stricter deadline comparison. An action is overdue when:

- The action has opened by the end of the reporting date.
- The action has not been completed by the end of the reporting date.
- Its due timestamp is earlier than the beginning of the reporting date.

The Power BI report uses a fixed reporting date, while the Streamlit dashboard supports historical reporting-date selection.

Stored lifecycle statuses are appropriate for the included baseline snapshot. They should not automatically be treated as historical statuses for earlier dates.

## 9. DAX Analytical Measures

The Power BI model contains 14 analytical measures.

To create a measure manually:

1. Open Report view or Model view.
2. Right-click the Changes table.
3. Select New measure.
4. Paste one DAX expression.
5. Press Enter.
6. Repeat for each measure.

All measures can be stored under the Changes table.

The repository includes a reference measure file:

```text
powerbi/measures.dax
```

The following expressions document the implementation used for the Version 1.0 report, including explicit blank-value handling and elapsed-day calculations.

### 9.1 As Of Date

```dax
As Of Date = DATE(2026, 11, 29)
```

### 9.2 Submitted Changes

```dax
Submitted Changes =
VAR Cutoff = [As Of Date] + 1
RETURN
    CALCULATE(
        DISTINCTCOUNT(Changes[change_id]),
        NOT ISBLANK(Changes[submitted_at]),
        Changes[submitted_at] < Cutoff
    )
```

### 9.3 Closed Changes

```dax
Closed Changes =
VAR Cutoff = [As Of Date] + 1
RETURN
    CALCULATE(
        DISTINCTCOUNT(Changes[change_id]),
        NOT ISBLANK(Changes[closed_at]),
        Changes[closed_at] < Cutoff
    )
```

### 9.4 Closure Rate

```dax
Closure Rate =
DIVIDE(
    [Closed Changes],
    [Submitted Changes],
    0
)
```

### 9.5 Approved Changes

```dax
Approved Changes =
VAR Cutoff = [As Of Date] + 1
RETURN
    CALCULATE(
        DISTINCTCOUNT(Changes[change_id]),
        NOT ISBLANK(Changes[approved_at]),
        Changes[approved_at] < Cutoff
    )
```

### 9.6 Average Approval Cycle

```dax
Average Approval Cycle (Days) =
VAR Cutoff = [As Of Date] + 1
RETURN
    AVERAGEX(
        FILTER(
            Changes,
            NOT ISBLANK(Changes[submitted_at]) &&
            NOT ISBLANK(Changes[approved_at]) &&
            Changes[approved_at] < Cutoff
        ),
        Changes[approved_at] - Changes[submitted_at]
    )
```

### 9.7 Average End-to-End Cycle

```dax
Average End-to-End Cycle (Days) =
VAR Cutoff = [As Of Date] + 1
RETURN
    AVERAGEX(
        FILTER(
            Changes,
            NOT ISBLANK(Changes[submitted_at]) &&
            NOT ISBLANK(Changes[closed_at]) &&
            Changes[closed_at] < Cutoff
        ),
        Changes[closed_at] - Changes[submitted_at]
    )
```

### 9.8 Open Actions

```dax
Open Actions =
VAR Cutoff = [As Of Date] + 1
RETURN
    COUNTROWS(
        FILTER(
            Actions,
            NOT ISBLANK(Actions[opened_at]) &&
            Actions[opened_at] < Cutoff &&
            (
                ISBLANK(Actions[completed_at]) ||
                Actions[completed_at] >= Cutoff
            )
        )
    ) + 0
```

### 9.9 Overdue Actions

```dax
Overdue Actions =
VAR SnapshotDate = [As Of Date]
VAR Cutoff = SnapshotDate + 1
RETURN
    COUNTROWS(
        FILTER(
            Actions,
            NOT ISBLANK(Actions[opened_at]) &&
            Actions[opened_at] < Cutoff &&
            NOT ISBLANK(Actions[due_at]) &&
            Actions[due_at] < SnapshotDate &&
            (
                ISBLANK(Actions[completed_at]) ||
                Actions[completed_at] >= Cutoff
            )
        )
    ) + 0
```

### 9.10 Overdue Action Rate

```dax
Overdue Action Rate =
DIVIDE(
    [Overdue Actions],
    [Open Actions],
    0
)
```

### 9.11 Pending Approvals

```dax
Pending Approvals =
VAR Cutoff = [As Of Date] + 1
RETURN
    COUNTROWS(
        FILTER(
            Approvals,
            NOT ISBLANK(Approvals[assigned_at]) &&
            Approvals[assigned_at] < Cutoff &&
            (
                ISBLANK(Approvals[decided_at]) ||
                Approvals[decided_at] >= Cutoff
            )
        )
    ) + 0
```

### 9.12 Average Department Review

```dax
Average Department Review (Days) =
VAR Cutoff = [As Of Date] + 1
RETURN
    AVERAGEX(
        FILTER(
            Approvals,
            Approvals[decision] = "Approved" &&
            NOT ISBLANK(Approvals[assigned_at]) &&
            NOT ISBLANK(Approvals[decided_at]) &&
            Approvals[decided_at] < Cutoff
        ),
        Approvals[decided_at] - Approvals[assigned_at]
    )
```

### 9.13 Late Approved Reviews

```dax
Late Approved Reviews =
VAR Cutoff = [As Of Date] + 1
RETURN
    COUNTROWS(
        FILTER(
            Approvals,
            Approvals[decision] = "Approved" &&
            NOT ISBLANK(Approvals[decided_at]) &&
            NOT ISBLANK(Approvals[due_at]) &&
            Approvals[decided_at] < Cutoff &&
            Approvals[decided_at] > Approvals[due_at]
        )
    ) + 0
```

### 9.14 Completed Actions

```dax
Completed Actions =
VAR Cutoff = [As Of Date] + 1
RETURN
    COUNTROWS(
        FILTER(
            Actions,
            NOT ISBLANK(Actions[completed_at]) &&
            Actions[completed_at] < Cutoff
        )
    ) + 0
```

### Measure Formatting

| Measure | Format | Decimal Places |
|---|---|---:|
| As Of Date | Date | N/A |
| Submitted Changes | Whole Number | 0 |
| Closed Changes | Whole Number | 0 |
| Closure Rate | Percentage | 1 |
| Approved Changes | Whole Number | 0 |
| Average Approval Cycle (Days) | Decimal Number | 1 |
| Average End-to-End Cycle (Days) | Decimal Number | 1 |
| Open Actions | Whole Number | 0 |
| Overdue Actions | Whole Number | 0 |
| Overdue Action Rate | Percentage | 1 |
| Pending Approvals | Whole Number | 0 |
| Average Department Review (Days) | Decimal Number | 1 |
| Late Approved Reviews | Whole Number | 0 |
| Completed Actions | Whole Number | 0 |

## 10. Monthly Reporting Calculated Columns

Monthly trend analysis requires a submission-month field that preserves both the month and year.

### Submission Month

Create a calculated column under the Changes table:

```dax
Submission Month =
DATE(
    YEAR(Changes[submitted_at]),
    MONTH(Changes[submitted_at]),
    1
)
```

Configure:

- Data type: Date.
- Format: MMM yyyy.
- Summarization: Don't summarize.

Use the column directly rather than its automatic Date Hierarchy.

Selecting only the Month level of a Date Hierarchy can incorrectly combine months from different calendar years.

### Alternative Month-Year Label

If additional control over categorical date labels is required, create:

```dax
Submission Month Label =
FORMAT(Changes[submitted_at], "MMM yyyy")
```

Create a corresponding sort column:

```dax
Submission Month Sort =
YEAR(Changes[submitted_at]) * 100
    + MONTH(Changes[submitted_at])
```

Select Submission Month Label and configure:

```text
Column tools > Sort by column > Submission Month Sort
```

Use Submission Month Label as the chart's X-axis and sort in ascending chronological order.

This preserves distinct month-year combinations.

## 11. Optional Action Status Calculated Column

The following calculated column supports future action-level Power BI reporting.

Create the column under the Actions table:

```dax
Snapshot Action Status =
VAR SnapshotDate = DATE(2026, 11, 29)
VAR Cutoff = SnapshotDate + 1
RETURN
    SWITCH(
        TRUE(),
        ISBLANK(Actions[opened_at]), "Not Yet Open",
        Actions[opened_at] >= Cutoff, "Not Yet Open",
        NOT ISBLANK(Actions[completed_at]) &&
            Actions[completed_at] < Cutoff, "Completed",
        NOT ISBLANK(Actions[due_at]) &&
            Actions[due_at] < SnapshotDate, "Overdue",
        "Open - On Track"
    )
```

Configure the data type as Text.

This column uses a fixed snapshot date and is not dynamically recalculated by report slicers.

It is not required for the completed Executive Overview report.

## 12. Executive Overview Report

Version 1.0 includes one completed Power BI report page.

```text
Executive Overview
```

The page provides executive-level visibility into engineering change activity, approval efficiency, closure performance, and implementation risk.

### 12.1 Report Header

Title:

```text
ENGINEERING CHANGE ANALYTICS
```

Subtitle:

```text
Executive Overview | Reporting Snapshot: November 29, 2026
```

### 12.2 KPI Cards

Five Card visuals display the following measures:

| Card | DAX Measure |
|---|---|
| Submitted Changes | Submitted Changes |
| Closure Rate | Closure Rate |
| Average Approval Cycle | Average Approval Cycle (Days) |
| Open Actions | Open Actions |
| Overdue Actions | Overdue Actions |

Display units should be set to None.

Percentage and elapsed-day values are formatted to one decimal place.

### 12.3 Monthly Submission and Closure Cohorts

Visual type:

```text
Line Chart
```

| Visual Field | Model Field |
|---|---|
| X-axis | Changes[Submission Month] or Submission Month Label |
| Y-axis | Submitted Changes |
| Y-axis | Closed Changes |

Title:

```text
Monthly Submission & Closure Cohorts
```

The chart displays submission-month cohorts and the number of changes from each cohort that have reached closure by the reporting date.

Both month and year must remain visible in the reporting dimension.

### 12.4 Engineering Change Lifecycle Distribution

Visual type:

```text
Donut Chart
```

| Visual Field | Model Field |
|---|---|
| Legend | Changes[status] |
| Values | Submitted Changes |

Title:

```text
Engineering Change Lifecycle Distribution
```

Lifecycle categories include:

- Closed.
- In Review.
- Approved.
- Rejected.

Recommended visual colors:

| Status | Color |
|---|---|
| Closed | #16A085 |
| In Review | #316AC5 |
| Approved | #E89839 |
| Rejected | #DC6262 |

Percentage data labels provide visibility into the proportion of changes in each lifecycle category.

### 12.5 Interactive Slicers

Three dropdown slicers provide executive reporting filters.

| Slicer | Model Field |
|---|---|
| Manufacturing Plant | Changes[plant] |
| Priority | Changes[priority] |
| Change Category | Changes[category] |

The active one-to-many relationships allow Changes table selections to filter associated approvals and implementation actions.

### 12.6 Visual Design

The executive report uses a light blue canvas, white visual containers, contrasting chart colors, and consistent typography.

The visual layout contains:

- Report title and reporting snapshot.
- Three interactive dropdown slicers.
- Five executive KPI cards.
- Monthly submission and closure trend chart.
- Lifecycle status distribution chart.

## 13. Monthly Cohort Reporting Methodology

The monthly trend chart groups engineering changes according to submission month.

The Closed Changes series measures the number of changes from each submission cohort that have reached closure by the reporting snapshot.

It does not measure the number of closure events occurring in each calendar month.

For example, a change submitted in January and closed in March contributes to January's submission cohort and closed-cohort total.

This analytical distinction is important because recently submitted changes have had less time to complete the engineering change lifecycle.

Actual closure-event throughput would require a dedicated calendar model and a relationship or calculation based on the closure timestamp.

This is a potential future enhancement.

## 14. Cross-Platform KPI Validation

The Power BI Executive Overview was compared against the Python and SQL-powered Streamlit dashboard using the same synthetic dataset and reporting snapshot.

### Validation Configuration

| Setting | Value |
|---|---|
| Reporting date | November 29, 2026 |
| Manufacturing plant | All |
| Priority | All |
| Change category | All |
| Engineering change records | 650 |

### Baseline KPI Results

| KPI | Streamlit | Power BI | Result |
|---|---:|---:|---|
| Submitted Changes | 650 | 650 | Match |
| Closure Rate | 69.2% | 69.2% | Match |
| Average Approval Cycle | 19.7 days | 19.7 days | Match |
| Open Actions | 159 | 159 | Match |
| Overdue Actions | 137 | 137 | Match |

All five displayed executive KPI values matched at the baseline reporting date and displayed precision.

### Manufacturing Plant Filter Demonstration

The Power BI report was also evaluated using the Orion manufacturing plant selection.

| KPI | Orion Result |
|---|---:|
| Submitted Changes | 244 |
| Closure Rate | 66.4% |
| Average Approval Cycle | 19.8 days |
| Open Actions | 58 |
| Overdue Actions | 48 |

The changed results demonstrate that manufacturing plant filtering affects the executive analytics.

A complete filtered comparison against Streamlit remains a future validation enhancement.

### Automated Python Testing

The supporting Python and SQL implementation contains 11 automated tests covering:

- Reproducible synthetic data generation.
- Random seed variation.
- Relational data integrity.
- Foreign-key validation.
- Engineering workflow consistency.
- Closed change validation.
- KPI calculation bounds.
- Filtered data subsets.
- Historical reporting snapshots.
- SQL analytical views.
- Synthetic data privacy.
- Missing timestamp handling.

Local test execution:

```text
11 passed in 0.58s
```

The Python test suite does not directly execute Power BI DAX measures.

### Validation Scope

The completed validation establishes agreement for the five displayed executive KPIs at the unfiltered baseline reporting snapshot.

All 14 DAX measures have been implemented.

Additional validation of the remaining measures, department-specific aggregations, and combined slicer selections is planned for a future release.

## 15. Troubleshooting

### Incorrect Record Counts

Verify that all three CSV source files originate from the same generated dataset.

Confirm that the expected baseline counts are:

- Changes: 650.
- Approvals: 1,868.
- Actions: 1,646.

Verify that change_id is unique in the Changes table.

### Incorrect KPI Results

Check the following:

- All report filters are cleared.
- The reporting date is November 29, 2026.
- Date columns use Date/Time data types.
- Missing timestamps remain null.
- Both model relationships are active.
- Cross-filter direction is Single.
- The correct DAX expressions have been implemented.

### Incorrect Closure Rate Formatting

Select the Closure Rate measure and configure:

```text
Measure tools > Format > Percentage
```

Set the decimal places to one.

### Monthly Trend Shows Only Years

Remove the automatic Date Hierarchy from the line chart.

Use Submission Month directly or create the alternative month-year label and sort columns.

### Monthly Trend Combines Different Years

Do not use the Month level alone from the Date Hierarchy.

Use a month-year date or text label that distinguishes October 2025 from October 2026.

### CSV File Not Found During Refresh

Update the Power Query source paths to reference the local project directory.

If using the optional ProjectFolder parameter, update its value to the appropriate path.

### Filters Do Not Update Action KPIs

Verify the following relationship:

```text
Changes[change_id] 1 --> * Actions[change_id]
```

Ensure that the relationship is active and filters from Changes toward Actions.

### DAX Formula Error

Create each measure individually rather than pasting the entire measures file as one expression.

Confirm that all referenced table names, column names, and dependent measures exist.

## 16. Future Power BI Enhancements

The following report pages are planned as future extensions.

### Departmental Bottleneck Analysis

Proposed features:

- Average departmental approval duration.
- Pending approvals by department.
- Late approved reviews.
- Departmental workload comparisons.
- Approval efficiency monitoring.

Detailed departmental analysis is currently available in Streamlit.

### Implementation Action Risk

Proposed features:

- Open and overdue implementation actions.
- Overdue action rate.
- Departmental implementation workloads.
- Action aging analysis.
- Action-level register.
- Conditional formatting for overdue responsibilities.

Implementation action analysis is currently available in Streamlit.

### Engineering Change Register

Proposed features:

- Record-level engineering change information.
- Manufacturing plant and priority filters.
- Lifecycle status filtering.
- Related approval history.
- Associated implementation actions.
- Engineering change drillthrough.

The engineering change register is currently available in Streamlit.

### Additional Technical Enhancements

- Dynamic historical reporting-date selection.
- Dedicated calendar dimension.
- Actual closure-event throughput analysis.
- Shared department dimension.
- Comprehensive DAX validation.
- Parameterized data sources.
- Scheduled data refresh.
- Authorized enterprise PLM and ERP data integration.

## 17. Save and Distribute the Native Report

The native Power BI report is stored as:

```text
Engineering_Change_Analytics.pbix
```

The repository path is:

```text
powerbi/Engineering_Change_Analytics.pbix
```

The file contains the imported synthetic datasets, semantic model, DAX measures, and report visualizations.

Before public distribution:

- Confirm all imported data is synthetic.
- Review stored source file paths.
- Remove sensitive credentials or organizational connections.
- Verify the report opens successfully in Power BI Desktop.
- Verify that report screenshots do not expose private information.
- Document local dataset refresh requirements.

## 18. Implementation Status

| Component | Status |
|---|---|
| Synthetic engineering datasets | Complete |
| Power Query transformations | Complete |
| Three-table semantic model | Complete |
| Active one-to-many relationships | Complete |
| DAX analytical measures | 14 implemented |
| Executive Overview report | Complete |
| Baseline executive KPI validation | 5 of 5 matched |
| Native Power BI report | Included |
| Departmental Power BI report | Future enhancement |
| Implementation risk Power BI report | Future enhancement |
| Engineering change register Power BI report | Future enhancement |

Version 1.0 delivers a functional executive-level Power BI implementation supported by a detailed Python and SQL-powered operational dashboard.

## 19. Data Privacy and Disclaimer

All engineering change records, manufacturing facilities, employee identifiers, departmental approval records, and implementation actions are synthetic.

This project was independently developed for educational and portfolio demonstration purposes.

It is not affiliated with Mitsubishi Heavy Industries, Siemens, SAP, or any other organization.

No proprietary company information or internal engineering documentation was used.

References to PLM and ERP systems describe potential future application areas rather than implemented enterprise integrations.

## Author

**Pooja Kannan**

B.S. Computer Science  
University of Central Florida

- [GitHub](https://github.com/Pooja-kann)
- [LinkedIn](https://www.linkedin.com/in/pooja-kann)
