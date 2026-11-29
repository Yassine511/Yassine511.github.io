# Run inside Autodesk Fusion (Fusion MCP "script" call, or Utilities > Scripts) with the case designs open.
# For every open design it meshes each visible printed body, in its assembled position, and writes
# <OUT>/<design name>.json for tools/js/fusion-to-glb.mjs. Nothing in the design is changed.
# Used for the hydroponics page: "PCB Enclosure Rev 2.0" and "Sensor Case".
import adsk.core, adsk.fusion, json, os

OUT = os.path.join(os.path.expanduser('~'), 'fusion-mesh-export')
# Not printed, so left out of the web model.
SKIP = ('PCB:1', 'Hydroponics Controller PCB - Rev 2.0:1', 'Reference Modules (do not print):1')


def run(_context: str):
    os.makedirs(OUT, exist_ok=True)
    app = adsk.core.Application.get()
    for doc in app.documents:
        des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        root = des.rootComponent
        parts = []

        def bodies_of(occ):
            out = list(occ.bRepBodies)
            for ch in occ.childOccurrences:
                out += bodies_of(ch)
            return out

        for occ in root.occurrences:
            if occ.name in SKIP or not occ.isVisible:
                continue
            for b in bodies_of(occ):
                if not b.isVisible:
                    continue
                mc = b.meshManager.createMeshCalculator()
                mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.HighQualityTriangleMesh)
                m = mc.calculate()
                parts.append({'part': occ.name.split(':')[0], 'body': b.name, 'app': b.appearance.name if b.appearance else '',
                              'p': list(m.nodeCoordinatesAsFloat), 'n': list(m.normalVectorsAsFloat), 'i': list(m.nodeIndices)})
        fn = os.path.join(OUT, doc.name.replace(' ', '_') + '.json')
        with open(fn, 'w') as f:
            json.dump(parts, f)
        print(doc.name, len(parts), 'bodies', sum(len(p['i']) // 3 for p in parts), 'triangles ->', fn)
