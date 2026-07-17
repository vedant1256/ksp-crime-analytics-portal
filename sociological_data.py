# sociological_data.py
import pandas as pd
import numpy as np

def generate_sociological_dataset():
    np.random.seed(42)
    sample_size = 500

    age_groups = ['18-25', '26-35', '36-50', '51+']
    genders = ['Male', 'Female', 'Other']
    socio_economic = ['Low Income', 'Middle Income', 'High Income']
    crime_types = ['Vehicle Theft', 'Chain Snatching', 'Cyber Crime', 'Burglary', 'Assault']

    data = {
        'Incident_ID': [f'INC-{1000 + i}' for i in range(sample_size)],
        'Age_Group': np.random.choice(age_groups, size=sample_size, p=[0.35, 0.40, 0.18, 0.07]),
        'Gender': np.random.choice(genders, size=sample_size, p=[0.70, 0.28, 0.02]),
        'Socio_Economic_Status': np.random.choice(socio_economic, size=sample_size, p=[0.55, 0.35, 0.10]),
        'Crime_Type': np.random.choice(crime_types, size=sample_size, p=[0.30, 0.25, 0.20, 0.15, 0.10])
    }

    return pd.DataFrame(data)

def get_sociological_insights():
    df = generate_sociological_dataset()
    
    return {
        'age': df['Age_Group'].value_counts().to_dict(),
        'gender': df['Gender'].value_counts().to_dict(),
        'income': df['Socio_Economic_Status'].value_counts().to_dict(),
        'cross_tab': pd.crosstab(df['Crime_Type'], df['Socio_Economic_Status']).to_dict()
    }