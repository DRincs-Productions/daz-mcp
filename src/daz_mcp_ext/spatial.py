"""World-space numeric measurements with explicit approximation labels."""
import math
from .scene import SceneService


class SpatialService(SceneService):
    def measure(self, node_id):
        return self.bridge.execute('''(function(){
          var n=Scene.findNodeByElementID(__NODE__);
          if(!n)throw new Error("Node unavailable");
          var p=n.getWSPos(),b=n.getWSBoundingBox();
          return JSON.stringify({id:Number(n.elementID),position:[p.x,p.y,p.z],
            bounds:{min:[b.minX,b.minY,b.minZ],max:[b.maxX,b.maxY,b.maxZ]},
            frame:"world",units:"DAZ centimeters",method:"axis_aligned_bounds"});
        })()'''.replace('__NODE__', str(int(node_id))))

    @staticmethod
    def relation(first, second):
        a, b = first['bounds'], second['bounds']
        overlap = [min(a['max'][i], b['max'][i])-max(a['min'][i], b['min'][i])
                   for i in range(3)]
        distance = math.sqrt(sum(max(0, -value)**2 for value in overlap))
        return {'separation_cm': distance, 'overlap_axes_cm': overlap,
                'possible_intersection': all(v > 0 for v in overlap),
                'method': 'AABB broad phase', 'exact_collision': None,
                'warning': 'Bounding-box overlap does not establish mesh penetration'}
