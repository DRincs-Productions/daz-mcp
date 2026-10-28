"""Detect externally performed transform changes in the laboratory."""
import json
from daz_mcp_ext.tracking import TrackingService

service = TrackingService()
before = service.snapshot()
if not before['scene_file'].replace('\\','/').endswith('/.daz-mcp-cache/experiments/daz-mcp-laboratory.duf'):
    raise RuntimeError('Requires laboratory')
node = next(n for n in before['nodes'] if n['name']=='DAZ_MCP_Laboratory')
initial = node['channels']['XTranslate']
try:
    result = service.batch([[{'node':node['id'],'property':'XTranslate','value':initial+7}]])
    assert result['groups'][0]['success'], result
    diff = service.compare(before, service.snapshot())
    assert diff['changed']==[{'id':node['id'],'fields':['channels']}], diff
    print(json.dumps({'detected':diff}))
finally:
    result = service.batch([[{'node':node['id'],'property':'XTranslate','value':initial}]])
    assert result['groups'][0]['success'], result
    assert not service.compare(before,service.snapshot())['changed']
