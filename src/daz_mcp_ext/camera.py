"""Camera state capture and verified numeric edits through the existing bridge."""
import json
from .scene import SceneService


class CameraService(SceneService):
    def snapshot(self, node_id):
        return self.bridge.execute('''(function(){
          var n=Scene.findNodeByElementID(__NODE_ID__);
          if(!n || !n.inherits("DzCamera"))throw new Error("Camera unavailable");
          var state={id:Number(n.elementID),label:String(n.getLabel()),properties:{}};
          var names=["XTranslate","YTranslate","ZTranslate","XRotate","YRotate","ZRotate"];
          for(var i=0;i<names.length;i++)state.properties[names[i]]=n.findProperty(names[i]).getValue();
          state.focal_length_mm=n.getFocalLengthControl().getValue();
          return JSON.stringify(state);
        })()'''.replace('__NODE_ID__', str(int(node_id))))

    def restore(self, state):
        return self.bridge.execute('''(function(){
          var s=STATE,n=Scene.findNodeByElementID(s.id);
          if(!n || !n.inherits("DzCamera"))throw new Error("Camera unavailable");
          for(var k in s.properties)n.findProperty(k).setValue(s.properties[k]);
          n.getFocalLengthControl().setValue(s.focal_length_mm);
          var errors=[];
          for(var k in s.properties)if(Math.abs(n.findProperty(k).getValue()-s.properties[k])>0.0001)errors.push(k);
          if(Math.abs(n.getFocalLengthControl().getValue()-s.focal_length_mm)>0.0001)errors.push("focal_length");
          return JSON.stringify({success:errors.length===0,errors:errors});
        })()'''.replace('STATE', json.dumps(state, allow_nan=False)))
