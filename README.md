# HousingAnalyzer

# Display data

# table_ids:
"18100205": housing indexes, monthly
"34100066": building permits, monthly (large, unused in testing)
"34100156": housing starts, monthly
"17100009": population estimates, quarterly
"34100145": mortgage rates, monthly
"14100287": labour force stats, monthly (very large, unused in testing)
"34100133": average rent, yearly

# housing indexes columns:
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

# building permits columns:

important:
REF_DATE                     Observation date (YYYY-MM)
GEO                          Geographic area
VALUE                        Total value of building permits
STATUS                       Data status/quality indicator

maybe?
PERMITS                      Type of building permit (residential/non-residential, etc.)
UOM                          Unit of measurement
SCALAR_FACTOR                Scaling factor applied to value
COORDINATE                   Identifier for the series' dimensions
DECIMALS                     Number of decimal places to display

not sure / useless:
VECTOR                       Unique identifier for the data series
SYMBOL                       Additional data symbol
TERMINATED                   Indicates whether the series has terminated
UOM_ID                       Unit of measurement ID
DGUID                        Geographic identifier

# housing starts columns:

important:
REF_DATE                     Observation date (YYYY-MM)
GEO                          Geographic area
VALUE                        Number of housing starts
STATUS                       Data status/quality indicator

maybe?
TYPE                         Type of housing start (e.g. single-detached, multiple units)
UOM                          Unit of measurement
SCALAR_FACTOR                Scaling factor applied to value
COORDINATE                   Identifier for the series' dimensions
DECIMALS                     Number of decimal places to display

not sure / useless:
VECTOR                       Unique identifier for the data series
SYMBOL                       Additional data symbol
TERMINATED                   Indicates whether the series has terminated
UOM_ID                       Unit of measurement ID
DGUID                       Geographic identifier

# population estimates columns:

important:
REF_DATE                     Observation date (YYYY-MM or YYYY-MM-DD, depending on table)
GEO                          Geographic area
VALUE                        Estimated population
STATUS                       Data status/quality indicator

maybe?
AGE                          Age group
SEX                          Sex category
UOM                          Unit of measurement
SCALAR_FACTOR                Scaling factor applied to value
COORDINATE                   Identifier for the series' dimensions
DECIMALS                     Number of decimal places to display

not sure / useless:
VECTOR                       Unique identifier for the data series
SYMBOL                       Additional data symbol
TERMINATED                   Indicates whether the series has terminated
UOM_ID                       Unit of measurement ID
DGUID                       Geographic identifier

# mortgage rates columns:

important:
REF_DATE                     Observation date (YYYY-MM)
GEO                          Geographic area
VALUE                        Mortgage interest rate
STATUS                       Data status/quality indicator

maybe?
TYPE                         Type of mortgage rate (e.g. fixed/variable, term)
UOM                          Unit of measurement (likely percent)
SCALAR_FACTOR                Scaling factor applied to value
COORDINATE                   Identifier for the series' dimensions
DECIMALS                     Number of decimal places to display

not sure / useless:
VECTOR                       Unique identifier for the data series
SYMBOL                       Additional data symbol
TERMINATED                   Indicates whether the series has terminated
UOM_ID                       Unit of measurement ID
DGUID                       Geographic identifier

# labour force stats columns:

important:
REF_DATE                     Observation date (YYYY-MM)
GEO                          Geographic area
VALUE                        Labour force observation (depends on selected measure)
STATUS                       Data status/quality indicator

maybe?
Labour force characteristics  Type of labour force measure (e.g. employment, unemployment, participation rate)
Age group                    Age category
Sex                          Sex category
UOM                          Unit of measurement
SCALAR_FACTOR                Scaling factor applied to value
COORDINATE                   Identifier for the series' dimensions
DECIMALS                     Number of decimal places to display

not sure / useless:
VECTOR                       Unique identifier for the data series
SYMBOL                       Additional data symbol
TERMINATED                   Indicates whether the series has terminated
UOM_ID                       Unit of measurement ID
DGUID                       Geographic identifier

# average rent columns:

important:
REF_DATE                     Observation year (YYYY)
GEO                          Geographic area
VALUE                        Average rent amount
STATUS                       Data status/quality indicator

maybe?
Type of unit                 Type of rental unit (e.g. bedroom count)
Structural type              Type of building (e.g. apartment, townhouse)
UOM                          Unit of measurement (likely dollars)
SCALAR_FACTOR                Scaling factor applied to value
COORDINATE                   Identifier for the series' dimensions
DECIMALS                     Number of decimal places to display

not sure / useless:
VECTOR                       Unique identifier for the data series
SYMBOL                       Additional data symbol
TERMINATED                   Indicates whether the series has terminated
UOM_ID                        Unit of measurement ID
DGUID                         Geographic identifier

# Data Automation Tool Used
Prefect

# Database framework

Pandas