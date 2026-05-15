# NorthStar Urban Mobility and Logistics - Assignment Package

This package contains a complete working structure for the Databases and Analytics coursework.

## Folder structure
- `data/northstar_dataset/` - original dataset CSV files.
- `data/northstar_analysis_ready.csv` - joined and cleaned analysis file produced using Python.
- `notebooks/01_python_northstar_analytics.ipynb` - Google Colab Python analytics notebook.
- `notebooks/02_r_sql_northstar_analytics.ipynb` - R notebook using SQL inside R.
- `notebooks/03_mongodb_atlas_northstar.ipynb` - MongoDB Atlas/PyMongo notebook.
- `r_sql/northstar_sql_analytics.R` - standalone R SQL script.
- `mongodb/mongodb_atlas_design_and_commands.py` - standalone MongoDB/PyMongo commands.
- `reports/NorthStar_Final_Report.docx` - full report with findings, charts and MongoDB design.
- `reports/NorthStar_Final_Report.pdf` - PDF copy of the report.
- `charts/` - generated chart images used in the report.

## Google Colab commands
Upload `northstar_dataset.zip` or this full folder to Colab, then run:

```python
from google.colab import files
uploaded = files.upload()
!unzip -q northstar_dataset.zip -d .
```

For Python libraries:

```python
!pip install pandas numpy matplotlib
```

For MongoDB notebook:

```python
!pip install pymongo dnspython pandas
```

For R notebook/library setup:

```r
install.packages(c('sqldf','dplyr','ggplot2'), repos='https://cloud.r-project.org')
library(sqldf)
library(dplyr)
library(ggplot2)
```

## GitHub submission steps
1. Create a GitHub repository named `northstar-databases-analytics`.
2. Upload the folders: `data`, `notebooks`, `r_sql`, `mongodb`, `charts`, and `reports`.
3. Open each notebook in Google Colab and run it from top to bottom.
4. Add your MongoDB Atlas connection string only inside Colab, not inside GitHub.
5. Copy the GitHub repository link into your Blackboard submission.

## Main analysis result summary
- Deliveries analysed: 950.
- Late delivery rate: 45.8%.
- Failed delivery rate: 13.9%.
- Highest late-rate zone: Airport (56.7%).
- Main complaint type: Delay (101 complaints).
