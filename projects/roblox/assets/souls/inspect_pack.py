import bpy
for c in bpy.data.collections:
    if c.asset_data: print("COL",c.name,"|",c.asset_data.license,"|",c.asset_data.author,"|",[ (o.name,o.type) for o in c.objects][:8])
for o in bpy.data.objects:
    if o.type=="MESH" and ("body" in o.name.lower() or (o.asset_data)): print("OBJ",o.name,len(o.data.vertices),[round(x,2) for x in o.dimensions],[m.type for m in o.modifiers],o.asset_data.license if o.asset_data else None,[k.name for k in o.data.shape_keys.key_blocks][:9] if o.data.shape_keys else "")
