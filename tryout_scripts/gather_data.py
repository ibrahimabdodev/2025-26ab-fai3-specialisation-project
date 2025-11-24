import sys
import os

# Add the root directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_extraction.data_pipeline import DataPipeline
from data_extraction.query_templates import QueryBuilder
  
pipeline = DataPipeline()
query = QueryBuilder.service_history(start_date='2024-01-01')
df = pipeline.query(query)
daf_services = df[df['make'] == 'DAF']

print(daf_services.head())