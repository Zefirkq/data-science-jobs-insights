import pandas as pd
import numpy as np
import re

# loading csv
df = pd.read_csv('Uncleaned_DS_jobs.csv', engine='python', on_bad_lines='warn')

# deleting index
if 'index' in df.columns:
    df = df.drop(columns=['index'])

# function for clearing and parsing salary
def parse_salary(salary_str):
    if pd.isna(salary_str) or str(salary_str).strip() in ['-1', '-1.0', 'Unknown']:
        return np.nan, np.nan
    
    s = str(salary_str).lower()
    #  pattern for salary
    match = re.search(r'\$?(\d+(?:,\d+)*(?:\.\d+)?)\s*[kmb]?\s*-\s*\$?(\d+(?:,\d+)*(?:\.\d+)?)\s*[kmb]?', s)
    
    if match:
        # Remove ',' and convert to float
        min_sal = float(match.group(1).replace(',', ''))
        max_sal = float(match.group(2).replace(',', ''))
        
        # Scale depending on the suffix 
        if 'k' in s:
            min_sal *= 1000
            max_sal *= 1000
        elif 'm' in s:
            min_sal *= 1000000
            max_sal *= 1000000
            
        return min_sal, max_sal
    
    return np.nan, np.nan

# We apply the function and create two new numeric columns.
print("clearing salary...")
df[['min_salary', 'max_salary']] = df['Salary Estimate'].apply(
    lambda x: pd.Series(parse_salary(x))
)

# Clearing the rating (replacing -1 with a NaN)
df['Rating'] = df['Rating'].replace(-1, np.nan)

# Clearing the company name
# We remove the "stuck" rating and row breaks at the end of the name (for example, "Company\n4.2")
df['Company Name'] = df['Company Name'].astype(str).str.replace(r'\n\d+\.\d+', '', regex=True)
df['Company Name'] = df['Company Name'].str.strip()

# Clearing the job description
# Replace all multiple spaces and line breaks with one regular space
df['Job Description'] = df['Job Description'].astype(str).str.replace(r'\s+', ' ', regex=True).str.strip()

#Standardization of omissions in categorical columns
cols_to_clean = ['Headquarters', 'Size', 'Founded', 'Type of ownership', 'Industry', 'Sector', 'Revenue', 'Competitors']
for col in cols_to_clean:
    if col in df.columns:
        # Replace all the "unknown" options with a single string value 'Unknown'
        df[col] = df[col].astype(str).replace(
            ['-1', '-1.0', 'Unknown', 'Unknown / Non-Applicable', 'nan'], 'Unknown'
        )
        df[col] = df[col].str.strip()

# 8. deleting rows where the job title and company are completely missing
df = df.dropna(subset=['Job Title', 'Company Name'], how='all')

# 9. Saving the result
output_file = "Cleaned_DS_jobs.csv"
df.to_csv(output_file, index=False, encoding='utf-8')

print(f" The cleaning is complete! The file is saved as '{output_file}'")
print(df[['Job Title', 'Salary Estimate', 'Company Name', 'Location']].head(3).to_string(index=False))