"""Live tests refuse to operate outside the isolated laboratory scene."""
import json
from daz_mcp_ext.scene import SceneService

service = SceneService()
filename = service.bridge.execute('(function(){return String(Scene.getFilename());})()')
if not filename.replace('\\', '/').endswith('/.daz-mcp-cache/experiments/daz-mcp-laboratory.duf'):
    raise RuntimeError('Live tests require the isolated experiment scene')
state = service.inventory()
node = next(n['id'] for n in state['nodes'] if n['name']=='DAZ_MCP_Laboratory')
result = service.batch([
    [{'node':node,'property':'XTranslate','value':10},
     {'node':node,'property':'NotAProperty','value':1}],
    [{'node':node,'property':'YTranslate','value':20}]
])
assert not result['groups'][0]['success'], result
assert result['groups'][0]['rolled_back']==1, result
assert result['groups'][1]['success'], result
position = service.bridge.execute('(function(){var n=Scene.findNodeByElementID('+str(node)+');return JSON.stringify([n.findProperty("XTranslate").getValue(),n.findProperty("YTranslate").getValue()]);})()')
assert position == [0,20], position
restore = service.batch([[{'node':node,'property':'YTranslate','value':0}]])
assert restore['groups'][0]['success'], restore
print(json.dumps({'inventory':state,'controlled_failure':result,'readback':position,'restored':True}))
