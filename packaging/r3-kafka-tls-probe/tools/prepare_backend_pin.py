"""Pure local EndpointSlice/Ready-Pod selection. Never contacts a cluster or arms a profile."""
import argparse,importlib.util,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
parser=argparse.ArgumentParser()
parser.add_argument('--slices',required=True);parser.add_argument('--brokers',required=True)
parser.add_argument('--observed-epoch',required=True,type=int);parser.add_argument('--output',required=True)
a=parser.parse_args()
src=Path(__file__).resolve().parents[1]/'source/run_probe.py'
spec=importlib.util.spec_from_file_location('pin_preparation',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
pin=m.select_backend(json.loads(Path(a.slices).read_text()),json.loads(Path(a.brokers).read_text()),a.observed_epoch)
Path(a.output).write_text(json.dumps({'status':'PROPOSED_DISABLED_PIN_REQUIRES_FRESH_READINESS','backend_pin':pin,'live_observation_performed':False,'deployment_enabled':False,'execution_enabled':False},indent=2)+'\n')
