from pathlib import Path
import importlib.util
import sys
here=Path(__file__).resolve().parent
prior=here.parent/'r034-parallel-drop'
sys.path.insert(0,str(prior))
import loads
loads.out=loads.out.parent/here.name
loads.solve('relieved')
