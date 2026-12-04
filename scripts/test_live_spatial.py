"""Import a locally generated calibration cube into the laboratory and measure it."""
import json
from pathlib import Path
from daz_mcp_ext.spatial import SpatialService

s = SpatialService()
filename = s.bridge.execute('(function(){return String(Scene.getFilename());})()')
if not filename.replace('\\','/').endswith('/.daz-mcp-cache/experiments/daz-mcp-laboratory.duf'):
    raise RuntimeError('Requires laboratory')
path = Path(__file__).resolve().parents[2]/'.daz-mcp-cache/experiments/calibration.obj'
path.write_text('o CalibrationCube\n'+'\n'.join('v %s %s %s'%v for v in
 [(0,0,0),(10,0,0),(10,10,0),(0,10,0),(0,0,10),(10,0,10),(10,10,10),(0,10,10)])+
 '\nf 1 4 3 2\nf 5 6 7 8\nf 1 2 6 5\nf 4 8 7 3\nf 1 5 8 4\nf 2 3 7 6\n')
script='''(function(){
 var importer=App.getImportMgr().findImporterByClassName("DzObjImporter");
 var options=new DzFileIOSettings();importer.getDefaultOptions(options);
 options.setIntValue("RunSilent",1);options.setFloatValue("Scale",1);
 importer.readFile(PATH,options);
 if(importer.getNumImportedNodes()!==1)throw new Error("Expected one imported cube");
 return Number(importer.getImportedNode(0).elementID);
})()'''.replace('PATH',json.dumps(path.as_posix()))
node=s.bridge.execute(script)
try:
    measurement=s.measure(node)
    dimensions=[measurement['bounds']['max'][i]-measurement['bounds']['min'][i] for i in range(3)]
    assert all(abs(v-10)<0.001 for v in dimensions), measurement
    assert s.relation(measurement,measurement)['possible_intersection']
    print(json.dumps({'dimensions_cm':dimensions,'world_bounds':measurement['bounds']}))
finally:
    s.bridge.execute('(function(){var n=Scene.findNodeByElementID('+str(node)+');if(n)Scene.removeNode(n);return true;})()')
