import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.demo_data import create_demo_data
print('Generated synthetic lines:',create_demo_data(ROOT/'data'/'demo'))
