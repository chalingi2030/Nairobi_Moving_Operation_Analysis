# Improving Moving Operations Through Data Analysis

A data analysis project for a simulated Nairobi residential moving company. It investigates why some moves take longer than planned and how better booking information can improve duration estimates, crew planning and vehicle selection.

> **Note:** The dataset is synthetic and was created for a learning project (AReL Data Science Capstone). Findings describe a simulated business case, not the real Nairobi moving industry or any real company.

## Business problem

Moving companies must estimate how long each job will take and choose the crew size and vehicle. Underestimates can mean longer jobs, extra labour, different vehicles and higher costs. Management wants evidence on what drives duration and resource needs, and practical ways to plan jobs better.

## Objectives

- Assess the quality and reliability of the moving-job data.
- Identify job and property characteristics associated with longer durations.
- Compare planned and actual duration, crew size and vehicle type.
- Examine how duration and resources relate to operating costs.
- Recommend evidence-based improvements to estimation and planning.

## Dataset

An Excel workbook of simulated operations, January 2024 to November 2026, with 22,000 jobs after duplicate removal (20,483 completed).

| Sheet | Contents |
|---|---|
| `Jobs` | Dates, service type, property type, locations, estimated distance, item count, volume, status |
| `Property_Details` | Floors, lift access, parking access, estate access rules |
| `Household_Items` | Item categories, sizes, quantities, handling flags, volume (77,102 rows; many per job) |
| `Job_Timing` | Planned and actual start, duration, crew size, vehicle type |
| `Job_Costs` | Quoted amount, labour, fuel, packing and total actual cost (KES) |

Tables join on `job_id`. Household items are summarised per job before joining to avoid duplicating jobs.

## Repository structure

```
.
├── data/
│   ├── raw/          # nairobi_moving_operations_dataset.xlsx
│   └── processed/    # nairobi_moving_operations_cleaned.xlsx
├── notebooks/
│   ├── 01_Data_Inspection_and_Understanding.ipynb
│   ├── 02_Data_Cleaning_and_Preparations.ipynb
│   └── 03_Exploratory_Data_Analysis_Nairobi_Moving_Operations.ipynb
├── reports/          # analytical report and executive slide deck
└── README.md
```

## Approach

1. **Inspection:** workbook structure, data types, missing values, duplicates and category labels.
2. **Cleaning:** removed 22 duplicate job rows, standardised labels, converted quoted amounts to numbers, and set invalid values (negative distances and durations, zero item counts) to missing rather than estimating them.
3. **Analysis:** analysed completed jobs only, comparing planned and actual duration, job characteristics, access conditions, crew, vehicle and cost.

## Key findings

| Finding | Result |
|---|---|
| Plans run short | 65.9% of 20,308 completed jobs overran; average 7.39 h actual vs 6.93 h planned (+0.46 h) |
| Service type | Transport Only 5.68 h, Packing & Moving 7.41 h, Full-Service 9.20 h |
| Property size | Bedsitter 4.56 h to 4+ Bedroom 10.31 h |
| Access | Unavailable or restricted lifts, long carries and restricted parking are linked to roughly 1.0 to 1.3 h longer jobs |
| Workload signals | Estimated item count vs duration r = 0.60; recorded item volume r = 0.00 |
| Crew changes | Planned and actual crew matched in 64.6% of jobs (23.1% larger, 12.4% smaller) |
| Cost | Actual duration vs cost r = 0.87; crew size vs cost r = 0.76 |

Correlations show association, not causation: larger crews and vehicles are assigned to harder jobs.

## Recommendations

1. Re-calibrate planned hours against completed-job averages.
2. Estimate by service type and property type together, not with one flat rule.
3. Make lift access, parking and carry distance mandatory booking fields.
4. Keep estimated item count in quotes and audit the item-volume calculation.
5. Record reasons for crew changes and align planned and actual vehicle categories.

## Limitations

- Synthetic data; results do not generalise to real companies.
- About 6.9% of jobs lack actual outcomes; analysis covers completed jobs only.
- Quoted amount (customer revenue) and actual cost (internal cost) are different measures, so the gap is not a quote error or margin.
- Planned 5-Tonne vehicles map to actual 7-Tonne; the category mapping needs clarifying.
- No fleet availability or dispatch data, so no utilisation conclusions are drawn.
- No predictive model was built. Any future model should use only pre-move information to avoid data leakage.

## Getting started

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
pip install pandas numpy plotly matplotlib seaborn openpyxl jupyter
jupyter notebook
```

Run the notebooks in order (01, 02, 03). Notebook 02 writes the cleaned workbook that notebook 03 reads. Adjust the file paths at the top of each notebook if your folders differ.

## Tools

Python, pandas, NumPy, Plotly, Matplotlib, Seaborn, Jupyter.

## Author

**Mandela Chalingi Lotilo**
Data and M&E professional, Kakuma, Kenya
LinkedIn: `<add link>` · Email: `<add email>`

Project brief by [Action for Refugee Life (AReL)](https://www.refugeelife.org).
