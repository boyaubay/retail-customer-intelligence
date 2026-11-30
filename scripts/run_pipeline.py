import sys,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.analysis import run_analysis
p=argparse.ArgumentParser();p.add_argument('--source',choices=['demo','real'],default='demo')
a=p.parse_args();r=run_analysis(ROOT,a.source)
print(r['reports']['mode']);print(r['kpis']);print(r['ml']);print('Outputs:',r['output_dir'])
