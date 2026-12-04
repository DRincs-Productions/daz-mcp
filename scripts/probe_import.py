from daz_mcp_ext.bridge import Bridge
print(Bridge().execute('''(function(){
 var m=App.getImportMgr().findImporterByClassName("DzObjImporter"),r=[];
 for(var k in m)if(typeof m[k]==="function")r.push(k);
 return JSON.stringify(r);
})()'''))
