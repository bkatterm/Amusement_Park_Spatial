# Spatial Market Access Analysis: U.S. Amusement Parks
**BK Research & Analytics**

Spatial analysis of market access and underserved zones across 74 medium and large U.S. amusement parks using ZCTA-level demographic data. This is an early model - further versions will explore markets in more detail and explore analysis of markets by park types and sizes in more detail.

## What It Does
- Distance ring analysis (50/100/200 mile buffers) per park
- Gravity decay modeling (inverse distance weighting, β=1.5)
- Underserved zone identification (ZCTAs >200 miles from nearest major park)
- DBSCAN clustering of underserved regions
- Opportunity scoring index (population + income + proximity)
- Income segmentation with Mann-Whitney U test
- Two static visualizations: opportunity choropleth and income distribution comparison

## Setup

### 1. Clone the repo
```
git clone https://github.com/bkatterm/Amusement_Park_Spatial.git
cd amusement-park-spatial
```

### 2. Install dependencies
```
pip install -r requirements.txt
```

### 3. Download the ZCTA shapefile
The Census TIGER/Line ZCTA shapefile (500k, 2020 vintage) is too large for GitHub hosting. Download it directly from the Census Bureau:

`https://www2.census.gov/geo/tiger/GENZ2020/shp/cb_2020_us_zcta520_500k.zip`

Unzip and place these four files in the project directory alongside the CSVs:
- `cb_2020_us_zcta520_500k.shp`
- `cb_2020_us_zcta520_500k.dbf`
- `cb_2020_us_zcta520_500k.prj`
- `cb_2020_us_zcta520_500k.shx`

### 4. Run
```
python amusement_park_spatial.py
```

## Data Sources
| File | Description | Source |
|------|-------------|--------|
| `Amusement_Parks.csv` | 74 medium and large U.S. parks | BK R&A |
| `zcta_demographics.csv` | 33,622 ZCTAs, ACS 5-Year demographic attributes | U.S. Census Bureau |
| `cb_2020_us_zcta520_500k.shp` | ZCTA polygon boundaries | Census TIGER/Line 2020 |

## Outputs
| File | Description |
|------|-------------|
| `opportunity_choropleth.png` | Opportunity score map, CONUS 48 states |
| `income_distribution.png` | Income comparison, served vs. underserved ZCTAs |

## Dataset Caveats
- `Patroned_Acres`: Wikipedia/public sources, a lot of these numbers likely reflect the total property footprint rather than patron-accessible acreage. Not used in spatial pipeline in this version of the code.
- `Attraction_Count`: Wikipedia-sourced, methodology inconsistent across parks. This info will be    verfied individually by park in upcoming versions. 
- `State` column in `zcta_demographics.csv`: null from Census pipeline, derived in code from ZCTA prefix (first 3 digits of zip code).
- 1,842 null `Agg_Income` and 3,141 null `Median_Inc` values reflect Census suppression on small-population ZCTAs. Retained as NaN, excluded from aggregations.
