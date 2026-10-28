"""Verify camera state round-trip only in the isolated experiment."""
import json
from daz_mcp_ext.camera import CameraService

service = CameraService()
filename = service.bridge.execute('(function(){return String(Scene.getFilename());})()')
if not filename.replace('\\', '/').endswith('/.daz-mcp-cache/experiments/daz-mcp-laboratory.duf'):
    raise RuntimeError('Requires laboratory scene')
node = service.bridge.execute('''(function(){
 var camera=new DzBasicCamera();camera.setName("DRincs_Test_Camera");
 camera.setLabel("DRincs Test Camera");Scene.addNode(camera);
 return Number(camera.elementID);
})()''')
try:
    initial = service.snapshot(node)
    modified = dict(initial)
    modified['properties'] = dict(initial['properties'], XTranslate=123, YRotate=25)
    modified['focal_length_mm'] = 85
    assert service.restore(modified)['success']
    actual = service.snapshot(node)
    assert actual['properties']['XTranslate'] == 123
    assert actual['focal_length_mm'] == 85
    assert service.restore(initial)['success']
    assert service.snapshot(node) == initial
    print(json.dumps({'camera':node,'round_trip':True,'focal_length_mm':85}))
finally:
    service.bridge.execute('(function(){var n=Scene.findNodeByElementID('+str(node)+');if(n)Scene.removeNode(n);return true;})()')
