"""Transparent first-order macro optics calculations; no lens-specific claims."""
from __future__ import annotations

def _positive(name, value):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
        raise ValueError(name + " must be a positive number.")
    return float(value)

def macro_depth_of_field_mm(aperture_f_number, circle_of_confusion_mm, magnification):
    """Approximate total macro DOF: 2*N*c*(1+m)/m²; thin/symmetric-lens model."""
    n = _positive("aperture_f_number", aperture_f_number)
    c = _positive("circle_of_confusion_mm", circle_of_confusion_mm)
    m = _positive("magnification", magnification)
    return 2.0 * n * c * (1.0 + m) / (m * m)

def field_of_view_mm(sensor_width_mm, sensor_height_mm, magnification):
    """Object-space FOV approximation; ignores focus breathing and distortion."""
    w = _positive("sensor_width_mm", sensor_width_mm)
    h = _positive("sensor_height_mm", sensor_height_mm)
    m = _positive("magnification", magnification)
    return {"width_mm": w / m, "height_mm": h / m}

def exposure_compensation_stops(from_f_number, to_f_number):
    """Relative aperture exposure change only; positive means more exposure."""
    a = _positive("from_f_number", from_f_number)
    b = _positive("to_f_number", to_f_number)
    import math
    return 2.0 * math.log2(a / b)

def focus_stack_estimate(subject_depth_mm, dof_mm, overlap=0.25):
    depth = _positive("subject_depth_mm", subject_depth_mm)
    dof = _positive("dof_mm", dof_mm)
    if not isinstance(overlap, (int, float)) or isinstance(overlap, bool) or not 0 <= overlap < 0.9:
        raise ValueError("overlap must be in [0, 0.9).")
    step = dof * (1.0 - overlap)
    return {"step_mm": step, "frames": max(1, int(__import__("math").ceil(depth / step)))}
