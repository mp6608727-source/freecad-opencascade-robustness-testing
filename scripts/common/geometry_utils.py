import os

import FreeCAD
import Mesh
import Part

from .io_utils import EXPORT_DIR, FCSTD_DIR, ensure_result_dirs, safe_name


def translated(shape, vector):
    copy = shape.copy()
    copy.translate(FreeCAD.Vector(*vector))
    return copy


def rotated(shape, angle_degrees, axis=(0, 0, 1), center=(0, 0, 0)):
    copy = shape.copy()
    copy.rotate(FreeCAD.Vector(*center), FreeCAD.Vector(*axis), angle_degrees)
    return copy


def scaled(shape, factor, center=(0, 0, 0)):
    copy = shape.copy()
    copy.scale(float(factor), FreeCAD.Vector(*center))
    return copy


def export_step(shape, path):
    ensure_result_dirs()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    shape.exportStep(path)
    return path


def import_step(path):
    shape = Part.Shape()
    shape.read(path)
    return shape


def export_stl(shape, path, deflection=0.1):
    ensure_result_dirs()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mesh = Mesh.Mesh()
    mesh.addFacets(shape.tessellate(deflection))
    mesh.write(path)
    return path


def import_stl(path, tolerance=0.1):
    mesh = Mesh.Mesh(path)
    shape = Part.Shape()
    shape.makeShapeFromMesh(mesh.Topology, tolerance)
    return shape


def export_shape(shape, name, file_format):
    extension = file_format.lower()
    path = os.path.join(EXPORT_DIR, "{}.{}".format(safe_name(name), extension))
    if file_format.upper() in ("STEP", "STP"):
        return export_step(shape, path)
    if file_format.upper() == "STL":
        return export_stl(shape, path)
    raise ValueError("unsupported format: {}".format(file_format))


def import_shape(path, file_format):
    if file_format.upper() in ("STEP", "STP"):
        return import_step(path)
    if file_format.upper() == "STL":
        return import_stl(path)
    raise ValueError("unsupported format: {}".format(file_format))


def save_doc_with_shapes(doc_name, entries, filename=None):
    ensure_result_dirs()
    doc = FreeCAD.newDocument(doc_name)
    for index, entry in enumerate(entries):
        name, shape = entry[0], entry[1]
        placement = entry[2] if len(entry) > 2 else (index * 30, 0, 0)
        obj = doc.addObject("Part::Feature", safe_name(name)[:80])
        obj.Shape = shape
        obj.Placement.Base.x = placement[0]
        obj.Placement.Base.y = placement[1]
        obj.Placement.Base.z = placement[2]
    doc.recompute()
    path = os.path.join(FCSTD_DIR, filename or "{}.FCStd".format(safe_name(doc_name)))
    doc.saveAs(path)
    FreeCAD.closeDocument(doc.Name)
    return path


def make_reference_boolean_pair():
    a = Part.makeBox(10, 10, 10)
    b = Part.makeBox(10, 10, 10, FreeCAD.Vector(5, 3, 2))
    return a, b


def make_boolean_difference_model():
    base = Part.makeBox(20, 12, 8)
    hole = Part.makeCylinder(3, 12, FreeCAD.Vector(10, 6, -2), FreeCAD.Vector(0, 0, 1))
    return base.cut(hole)

