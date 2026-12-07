import os, sys, subprocess, json, time, concurrent.futures, pathlib
root=pathlib.Path(__file__).resolve().parent; code=root/'QuantumMotif_Code_Package'; py=str(root/'env/bin/python'); logs=root/'logs'; env=dict(os.environ, PYTHONNOUSERSITE='1', PYTHONPATH='', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MPLBACKEND='Agg', MPLCONFIGDIR=str(root/'mplconfig'), PYTEST_DISABLE_PLUGIN_AUTOLOAD='1');
mods=['accretive_symmetrizer.checks_theory','indefinite_regime.checks_psd','indefinite_regime.checks','complex_regime.checks_rational','benchmarks.run_benchmarks','accretive_symmetrizer.checks_sharp','certified_verification.adversarial','complex_regime.checks','definite_regime.checks','diophantine_encoding.checks','accretive_symmetrizer.checks','complex_regime.checks_diagonal','sign_balanced.checks','realisation.checks','certified_verification.checks']
# Run the actual pytest regression test for each module, capturing the returned check rows without rerunning them.
plugin=root/'capture_plugin.py'; plugin.write_text('''import os, json, importlib\ndef pytest_runtest_setup(item):\n    if not hasattr(item, "callspec") or "name" not in item.callspec.params: return\n    name=item.callspec.params["name"]; mod=importlib.import_module(name); original=mod.run\n    def run():\n        rows=original()\n        with open(os.path.join(os.environ["QM_LOG_DIR"],name+".json"),"w") as f: json.dump(rows,f)\n        return rows\n    mod.run=run\n'''); env['PYTHONPATH']=str(root); env['QM_LOG_DIR']=str(logs)
def task(m):
 t=time.monotonic(); p=logs/(m+'.json'); args=['-m','pytest','-q','-p','capture_plugin',f'tests/test_regression.py::test_module[{m}]'] if m in mods else ['-m','pytest','-q','tests/test_boundary.py','tests/test_units.py','tests/test_verifier_domain.py'];
 with (logs/(m+'.log')).open('w') as f:
  s=subprocess.run([py,'-u',*args],cwd=code,env=env,stdout=f,stderr=subprocess.STDOUT)
 r=json.loads(p.read_text()) if p.exists() else []; status=dict(module=m,exit=s.returncode,checks=len(r),passed=sum(x['passed'] for x in r),seconds=round(time.monotonic()-t,2)); print(status,flush=True); return status
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 statuses=list(ex.map(task,mods+['unit_tests']))
(logs/'module_status.json').write_text(json.dumps(statuses,indent=2)); print('ALL MODULES DONE',flush=True)
