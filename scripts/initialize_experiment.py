"""Initialize the explicitly authorized isolated DAZ experiment scene."""
import json
from pathlib import Path
from daz_mcp_ext.bridge import Bridge

root = Path(__file__).resolve().parents[2]
directory = root / '.daz-mcp-cache' / 'experiments'
directory.mkdir(parents=True, exist_ok=True)
target = directory / 'daz-mcp-laboratory.duf'
script = '''(function(){
 if(Scene.getNumNodes()!==0 || String(Scene.getFilename())!=="")
   throw new Error("Experiment initialization requires an empty unsaved scene");
 var group=new DzNode(); group.setName("DAZ_MCP_Laboratory");
 group.setLabel("DAZ MCP Laboratory"); Scene.addNode(group);
 Scene.saveScene(PATH);
 return JSON.stringify({nodes:Scene.getNumNodes(),file:String(Scene.getFilename())});
})()'''.replace('PATH', json.dumps(target.as_posix()))
result = Bridge().execute(script)
if not target.is_file():
    raise RuntimeError('DAZ did not create the experiment scene file')
print(json.dumps(result))
