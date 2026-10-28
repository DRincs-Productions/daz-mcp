"""Scene state snapshots and compact, explicit change reports."""
from .scene import SceneService


class TrackingService(SceneService):
    def snapshot(self):
        return self.bridge.execute('''(function(){
          var nodes=[];
          for(var i=0;i<Scene.getNumNodes();i++){
            var n=Scene.getNode(i),parent=n.getNodeParent(),channels={};
            var names=["XTranslate","YTranslate","ZTranslate","XRotate","YRotate","ZRotate","Scale"];
            for(var j=0;j<names.length;j++){
              var p=n.findProperty(names[j]);if(p)channels[names[j]]=p.getValue();
            }
            nodes.push({id:Number(n.elementID),name:String(n.getName()),label:String(n.getLabel()),
              parent:parent?Number(parent.elementID):null,channels:channels});
          }
          return JSON.stringify({scene_file:String(Scene.getFilename()),nodes:nodes,
             scope:"node identity, hierarchy and local transform channels"});
        })()''')

    @staticmethod
    def compare(before, after):
        if before['scene_file'] != after['scene_file']:
            raise ValueError('Cannot compare different scene files')
        first = {n['id']: n for n in before['nodes']}
        second = {n['id']: n for n in after['nodes']}
        changed = []
        for key in sorted(first.keys() & second.keys()):
            fields = [field for field in ('name', 'label', 'parent', 'channels')
                      if first[key][field] != second[key][field]]
            if fields:
                changed.append({'id': key, 'fields': fields})
        return {'added': sorted(second.keys()-first.keys()),
                'removed': sorted(first.keys()-second.keys()), 'changed': changed,
                'scope': after['scope']}
