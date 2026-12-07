import os, json, importlib
def pytest_runtest_setup(item):
    if not hasattr(item, "callspec") or "name" not in item.callspec.params: return
    name=item.callspec.params["name"]; mod=importlib.import_module(name); original=mod.run
    def run():
        rows=original()
        with open(os.path.join(os.environ["QM_LOG_DIR"],name+".json"),"w") as f: json.dump(rows,f)
        return rows
    mod.run=run
