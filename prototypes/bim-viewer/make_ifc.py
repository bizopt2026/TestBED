import numpy as np, ifcopenshell, ifcopenshell.api as api, json
f = api.run("project.create_file", version="IFC4")
proj = api.run("root.create_entity", f, ifc_class="IfcProject", name="PMS BIM PoC")
api.run("unit.assign_unit", f, length={"is_metric": True, "raw": "METERS"})
ctx = api.run("context.add_context", f, context_type="Model")
body = api.run("context.add_context", f, context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=ctx)
site = api.run("root.create_entity", f, ifc_class="IfcSite", name="Site")
bldg = api.run("root.create_entity", f, ifc_class="IfcBuilding", name="A동")
api.run("aggregate.assign_object", f, relating_object=proj, products=[site])
api.run("aggregate.assign_object", f, relating_object=site, products=[bldg])
H = 3.5; links = []
col_prof = f.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=0.5, YDim=0.5)
def place(el, x, y, z, rotz=0):
    m = np.eye(4); c, s = np.cos(rotz), np.sin(rotz); m[:3,:3] = [[c,-s,0],[s,c,0],[0,0,1]]; m[:3,3] = [x,y,z]
    api.run("geometry.edit_object_placement", f, product=el, matrix=m)
def pset(el, act, loc, trade):
    ps = api.run("pset.add_pset", f, product=el, name="PMS_Link")
    api.run("pset.edit_pset", f, pset=ps, properties={"ActivityID": act, "LocationCode": loc, "TradeCode": trade})
    links.append({"guid": el.GlobalId, "activity": act, "location": loc, "trade": trade})
for i in range(3):
    st = api.run("root.create_entity", f, ifc_class="IfcBuildingStorey", name=f"{i+1}층")
    api.run("aggregate.assign_object", f, relating_object=bldg, products=[st]); z = i*H
    loc = f"A-{i+1}F"
    sl = api.run("root.create_entity", f, ifc_class="IfcSlab", name=f"{i+1}층 슬래브")
    rep = api.run("geometry.add_slab_representation", f, context=body, depth=0.25, polyline=[(0,0),(12,0),(12,8),(0,8)])
    api.run("geometry.assign_representation", f, product=sl, representation=rep); place(sl, 0, 0, z)
    api.run("spatial.assign_container", f, relating_structure=st, products=[sl]); pset(sl, f"A{i+1}300", loc, "골조")
    for x in (0, 6, 12):
        for y in (0, 8):
            c = api.run("root.create_entity", f, ifc_class="IfcColumn", name=f"C-{i+1}-{x}{y}")
            rep = api.run("geometry.add_profile_representation", f, context=body, profile=col_prof, depth=H)
            api.run("geometry.assign_representation", f, product=c, representation=rep); place(c, x, y, z)
            api.run("spatial.assign_container", f, relating_structure=st, products=[c]); pset(c, f"A{i+1}100", loc, "철골")
    w = api.run("root.create_entity", f, ifc_class="IfcWall", name=f"{i+1}층 외벽")
    rep = api.run("geometry.add_wall_representation", f, context=body, length=12, height=H, thickness=0.2)
    api.run("geometry.assign_representation", f, product=w, representation=rep); place(w, 0, 8, z)
    api.run("spatial.assign_container", f, relating_structure=st, products=[w]); pset(w, f"A{i+1}200", loc, "외장")
f.write("sample.ifc"); json.dump(links, open("links.json","w"), ensure_ascii=False)
print("elements:", len(links), "size:", __import__("os").path.getsize("sample.ifc"))
