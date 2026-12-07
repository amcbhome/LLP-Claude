import streamlit as st
from scipy.optimize import linprog
import numpy as np

st.set_page_config(page_title="Product Mix Optimiser", layout="centered")
st.title("Product Mix Optimiser")
st.write(
    "Maximise contribution from Products X and Y subject to material and labour limits. "
    "Enter the available resources and per-unit data below."
)

# ---------------- Inputs ----------------
st.subheader("Available resources")
col1, col2 = st.columns(2)
with col1:
    material_available = st.number_input(
        "Material available (kg)", min_value=0.0, value=15000.0, step=100.0
    )
with col2:
    labour_available = st.number_input(
        "Labour hours available (hr)", min_value=0.0, value=16000.0, step=100.0
    )

st.subheader("Per-unit requirements and contribution")
st.caption("Product X")
x1, x2, x3 = st.columns(3)
with x1:
    mat_x = st.number_input("X material (kg/unit)", min_value=0.0, value=3.0, step=0.1)
with x2:
    lab_x = st.number_input("X labour (hr/unit)", min_value=0.0, value=4.0, step=0.1)
with x3:
    con_x = st.number_input("X contribution (£/unit)", min_value=0.0, value=30.0, step=1.0)

st.caption("Product Y")
y1, y2, y3 = st.columns(3)
with y1:
    mat_y = st.number_input("Y material (kg/unit)", min_value=0.0, value=5.0, step=0.1)
with y2:
    lab_y = st.number_input("Y labour (hr/unit)", min_value=0.0, value=4.0, step=0.1)
with y3:
    con_y = st.number_input("Y contribution (£/unit)", min_value=0.0, value=40.0, step=1.0)


# ---------------- Calculation ----------------
def optimise(material, labour, mat_x, lab_x, con_x, mat_y, lab_y, con_y):
    """Solve the LP. Returns (result_dict, error_message)."""
    # Input validation
    if material < 0 or labour < 0:
        return None, "Available material and labour must be zero or greater."
    if min(mat_x, lab_x, con_x, mat_y, lab_y, con_y) < 0:
        return None, "Per-unit values must be zero or greater."
    if max(mat_x, lab_x, mat_y, lab_y) == 0:
        return None, "At least one product must use material or labour, otherwise the problem is unbounded."

    # linprog minimises, so negate the contribution to maximise it.
    c = np.array([-con_x, -con_y])
    A_ub = np.array([[mat_x, mat_y], [lab_x, lab_y]])
    b_ub = np.array([material, labour])

    try:
        res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=[(0, None), (0, None)], method="highs")
    except Exception as exc:  # unexpected solver failure
        return None, f"The solver failed unexpectedly: {exc}"

    if res.status == 0:
        x, y = res.x
        return {"X": x, "Y": y, "Contribution": -res.fun}, None
    if res.status == 2:
        return None, "No feasible solution exists with these inputs. Check that the limits are not contradictory."
    if res.status == 3:
        return None, "The problem is unbounded. Check the per-unit requirements."
    return None, f"The optimisation could not be completed: {res.message}"


st.divider()
if st.button("Calculate optimisation", type="primary"):
    result, error = optimise(
        material_available, labour_available,
        mat_x, lab_x, con_x,
        mat_y, lab_y, con_y,
    )
    if error:
        st.error(error)
    else:
        st.success("Optimal solution found.")
        r1, r2, r3 = st.columns(3)
        r1.metric("Product X (units)", f"{result['X']:,.2f}")
        r2.metric("Product Y (units)", f"{result['Y']:,.2f}")
        r3.metric("Contribution", f"£{result['Contribution']:,.2f}")
