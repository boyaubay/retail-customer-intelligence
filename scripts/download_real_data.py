import sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1];dst=root/'data'/'raw';dst.mkdir(parents=True,exist_ok=True)
print('Source terms: https://www.dunnhumby.com/source-files/')
subprocess.run([sys.executable,'-m','kaggle','datasets','download',
'-d','frtgnn/dunnhumby-the-complete-journey','-p',str(dst),'--unzip'],check=True)
print('Data stored:',dst)
