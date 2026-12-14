# HousingAnalyzer

# Display data

# table_ids:
"18100205": housing indexes, monthly
"34100066": building permits, monthly
"34100156": housing starts, monthly
"17100009": population estimates, quarterly
"34100145": mortgage rates, monthly
"14100287": labour force stats, monthly
"34100133": average rent, yearly
"98100061": household income, occasionally

important:
REF_DATE                     Observation date (YYYY-MM)
GEO                          Geographic area
New housing price indexes    Type of housing price index (housing price index is percent change in avg price, types differentiate between the price of land and the actual house architecture)
VALUE                        Actual housing price index value
STATUS                       Data status/quality indicator (E means possible inaccurate)

maybe?
DECIMALS                     Number of decimal places to display
COORDINATE                   Identifier for the series' dimensions (identifies combination of values for that row. ex. 1.1 means geo value 1, index val 1)
SCALAR_FACTOR                Scaling factor applied to value
SCALAR_ID                    Scaling factor ID

not sure / useless, removed in transform.py
VECTOR                       Unique identifier for the data series
SYMBOL                       Additional data symbol
TERMINATED                   Indicates whether the series has terminated
UOM                          Unit of measurement
UOM_ID                       Unit of measurement ID
DGUID                        Geographic identifier

# Data Automation Tool Used
Prefect

# Database framework

Pandas