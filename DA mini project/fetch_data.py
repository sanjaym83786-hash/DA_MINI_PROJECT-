import wbgapi as wb
import pandas as pd

print("Fetching data from World Bank...")
# Net migration indicator
indicator = 'SM.POP.NETM'
# Fetch data for all countries from 2000 to 2023
data = wb.data.DataFrame(indicator, time=range(2000, 2024), labels=True)
data.to_csv('migration_data.csv')
print("Data fetched and saved to migration_data.csv!")
