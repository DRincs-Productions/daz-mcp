"""Compact scene reads and compensated property batches."""
import json
from .bridge import Bridge


class SceneService:
    def __init__(self, bridge=None):
        self.bridge = bridge or Bridge()

    def inventory(self, offset=0, limit=50):
        if offset < 0 or not 1 <= limit <= 200:
            raise ValueError('Invalid pagination')
        return self.bridge.execute('''(function(){
          var rows=[];
          for(var i=OFFSET;i<Math.min(Scene.getNumNodes(),OFFSET+LIMIT);i++){
            var n=Scene.getNode(i),p=n.getNodeParent();
            rows.push({id:Number(n.elementID),name:String(n.getName()),
              label:String(n.getLabel()),parent:p?Number(p.elementID):null});
          }
          return JSON.stringify({total:Scene.getNumNodes(),nodes:rows});
        })()'''.replace('OFFSET', str(offset)).replace('LIMIT', str(limit)))

    def batch(self, groups):
        """Groups are independent; operations inside each group compensate together.

        Reject property overlap across groups to avoid false independence. This
        contract supports numeric static properties, not animation or hierarchy.
        """
        touched = set()
        for group in groups:
            for op in group:
                key = (int(op['node']), str(op['property']))
                if key in touched:
                    raise ValueError('Property overlap across/within groups')
                touched.add(key)
                if not isinstance(op['value'], (int, float)):
                    raise ValueError('Numeric values required')
        payload = json.dumps(groups, allow_nan=False)
        return self.bridge.execute('''(function(){
          var groups=PAYLOAD,report=[];
          for(var g=0;g<groups.length;g++){
            var old=[],error=null,rollbackErrors=[];
            try{
              for(var i=0;i<groups[g].length;i++){
                var o=groups[g][i],n=Scene.findNodeByElementID(o.node);
                if(!n)throw new Error("Node unavailable: "+o.node);
                var p=n.findProperty(o.property);
                if(!p || typeof p.getValue!=="function" || typeof p.setValue!=="function")
                  throw new Error("Property unavailable: "+o.property);
                if(p.getNumKeys()>1)throw new Error("Animated property unsupported");
                if(p.isClamped() && (o.value<p.getMin() || o.value>p.getMax()))
                  throw new Error("Value outside limits");
                old.push({p:p,value:p.getValue()});
                p.setValue(o.value);
                if(Math.abs(p.getValue()-o.value)>0.0001)throw new Error("Readback mismatch");
              }
            }catch(e){
              error=String(e);
              for(var j=old.length-1;j>=0;j--){try{
                old[j].p.setValue(old[j].value);
                if(Math.abs(old[j].p.getValue()-old[j].value)>0.0001)
                  throw new Error("Rollback readback mismatch");
              }catch(r){rollbackErrors.push(String(r));}}
            }
            report.push({group:g,success:error===null,error:error,
              applied:error?0:old.length,rolled_back:error?old.length-rollbackErrors.length:0,
              rollback_errors:rollbackErrors});
          }
          return JSON.stringify({groups:report});
        })()'''.replace('PAYLOAD', payload))
