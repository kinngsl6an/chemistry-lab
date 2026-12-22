import colorsys
import json
import re
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="مختبر التفاعلات", page_icon="🧪", layout="wide")

# كل تفاعل: (الاسم, المادة A, عدد A, المادة B, عدد B, [(الناتج, عدده)])
# الأرقام هي المعادلة الموزونة. مثال: 2 H2 + 1 O2 -> 2 H2O
CATEGORIES = {
    "اتحاد مباشر": [
        ("Water formation", "H2", 2, "O2", 1, [("H2O", 2)]),
        ("Hydrogen chloride", "H2", 1, "Cl2", 1, [("HCl", 2)]),
        ("Hydrogen bromide", "H2", 1, "Br2", 1, [("HBr", 2)]),
        ("Hydrogen iodide", "H2", 1, "I2", 1, [("HI", 2)]),
        ("Hydrogen fluoride", "H2", 1, "F2", 1, [("HF", 2)]),
        ("Haber process (ammonia)", "H2", 3, "N2", 1, [("NH3", 2)]),
        ("Hydrogen sulfide", "H2", 1, "S", 1, [("H2S", 1)]),
        ("Nitrogen dioxide", "N2", 1, "O2", 2, [("NO2", 2)]),
    ],
    "ذرات مفردة": [
        ("Hydrogen atoms form H2", "H", 1, "H", 1, [("H2", 1)]),
        ("Oxygen atoms form O2", "O", 1, "O", 1, [("O2", 1)]),
        ("Nitrogen atoms form N2", "N", 1, "N", 1, [("N2", 1)]),
        ("Chlorine atoms form Cl2", "Cl", 1, "Cl", 1, [("Cl2", 1)]),
        ("Fluorine atoms form F2", "F", 1, "F", 1, [("F2", 1)]),
        ("Bromine atoms form Br2", "Br", 1, "Br", 1, [("Br2", 1)]),
        ("Iodine atoms form I2", "I", 1, "I", 1, [("I2", 1)]),
        ("Hydroxyl radical", "H", 1, "O", 1, [("OH", 1)]),
        ("Hydrogen chloride (atoms)", "H", 1, "Cl", 1, [("HCl", 1)]),
        ("Hydrogen fluoride (atoms)", "H", 1, "F", 1, [("HF", 1)]),
        ("Hydrogen bromide (atoms)", "H", 1, "Br", 1, [("HBr", 1)]),
        ("Hydrogen iodide (atoms)", "H", 1, "I", 1, [("HI", 1)]),
        ("Methane (atoms)", "H", 4, "C", 1, [("CH4", 1)]),
        ("Ammonia (atoms)", "H", 3, "N", 1, [("NH3", 1)]),
        ("Table salt (atoms)", "Na", 1, "Cl", 1, [("NaCl", 1)]),
        ("Sodium fluoride (atoms)", "Na", 1, "F", 1, [("NaF", 1)]),
        ("Potassium chloride (atoms)", "K", 1, "Cl", 1, [("KCl", 1)]),
        ("Magnesium oxide (atoms)", "Mg", 1, "O", 1, [("MgO", 1)]),
        ("Calcium oxide (atoms)", "Ca", 1, "O", 1, [("CaO", 1)]),
        ("Aluminium oxide (atoms)", "Al", 2, "O", 3, [("Al2O3", 1)]),
        ("Iron(II) oxide (atoms)", "Fe", 1, "O", 1, [("FeO", 1)]),
        ("Carbon monoxide (atoms)", "C", 1, "O", 1, [("CO", 1)]),
        ("Sodium oxide (atoms)", "Na", 2, "O", 1, [("Na2O", 1)]),
        ("Sulfur dioxide (atoms)", "S", 1, "O", 2, [("SO2", 1)]),
        ("Nitric oxide (atoms)", "N", 1, "O", 1, [("NO", 1)]),
    ],
    "احتراق وأكسدة": [
        ("Carbon combustion", "C", 1, "O2", 1, [("CO2", 1)]),
        ("Carbon monoxide burning", "CO", 2, "O2", 1, [("CO2", 2)]),
        ("Methane combustion", "CH4", 1, "O2", 2, [("CO2", 1), ("H2O", 2)]),
        ("Ethane combustion", "C2H6", 2, "O2", 7, [("CO2", 4), ("H2O", 6)]),
        ("Propane combustion", "C3H8", 1, "O2", 5, [("CO2", 3), ("H2O", 4)]),
        ("Ethanol combustion", "C2H5OH", 1, "O2", 3, [("CO2", 2), ("H2O", 3)]),
        ("Glucose oxidation", "C6H12O6", 1, "O2", 6, [("CO2", 6), ("H2O", 6)]),
        ("Sulfur burning", "S", 1, "O2", 1, [("SO2", 1)]),
        ("Silicon oxidation", "Si", 1, "O2", 1, [("SiO2", 1)]),
        ("Phosphorus burning", "P", 4, "O2", 5, [("P2O5", 2)]),
        ("Magnesium burning", "Mg", 2, "O2", 1, [("MgO", 2)]),
        ("Aluminium oxidation", "Al", 4, "O2", 3, [("Al2O3", 2)]),
        ("Rusting (iron oxidation)", "Fe", 4, "O2", 3, [("Fe2O3", 2)]),
        ("Sodium oxidation", "Na", 4, "O2", 1, [("Na2O", 2)]),
        ("Potassium oxidation", "K", 4, "O2", 1, [("K2O", 2)]),
        ("Lithium oxidation", "Li", 4, "O2", 1, [("Li2O", 2)]),
        ("Calcium oxidation", "Ca", 2, "O2", 1, [("CaO", 2)]),
        ("Copper oxidation", "Cu", 2, "O2", 1, [("CuO", 2)]),
        ("Zinc oxidation", "Zn", 2, "O2", 1, [("ZnO", 2)]),
        ("Lead oxidation", "Pb", 2, "O2", 1, [("PbO", 2)]),
        ("Nickel oxidation", "Ni", 2, "O2", 1, [("NiO", 2)]),
        ("Mercury oxidation", "Hg", 2, "O2", 1, [("HgO", 2)]),
        ("Nitric oxide oxidation", "NO", 2, "O2", 1, [("NO2", 2)]),
        ("Contact process", "SO2", 2, "O2", 1, [("SO3", 2)]),
        ("Ostwald process", "NH3", 4, "O2", 5, [("NO", 4), ("H2O", 6)]),
    ],
    "هالوجينات وكبريتيدات ونتريدات": [
        ("Table salt formation", "Na", 2, "Cl2", 1, [("NaCl", 2)]),
        ("Potassium chloride", "K", 2, "Cl2", 1, [("KCl", 2)]),
        ("Lithium chloride", "Li", 2, "Cl2", 1, [("LiCl", 2)]),
        ("Magnesium chloride", "Mg", 1, "Cl2", 1, [("MgCl2", 1)]),
        ("Calcium chloride", "Ca", 1, "Cl2", 1, [("CaCl2", 1)]),
        ("Aluminium chloride", "Al", 2, "Cl2", 3, [("AlCl3", 2)]),
        ("Iron(III) chloride", "Fe", 2, "Cl2", 3, [("FeCl3", 2)]),
        ("Copper(II) chloride", "Cu", 1, "Cl2", 1, [("CuCl2", 1)]),
        ("Tin(IV) chloride", "Sn", 1, "Cl2", 2, [("SnCl4", 1)]),
        ("Sodium bromide", "Na", 2, "Br2", 1, [("NaBr", 2)]),
        ("Sodium iodide", "Na", 2, "I2", 1, [("NaI", 2)]),
        ("Sodium fluoride", "Na", 2, "F2", 1, [("NaF", 2)]),
        ("Magnesium fluoride", "Mg", 1, "F2", 1, [("MgF2", 1)]),
        ("Calcium fluoride", "Ca", 1, "F2", 1, [("CaF2", 1)]),
        ("Halogen displacement", "Cl2", 1, "NaBr", 2, [("Br2", 1), ("NaCl", 2)]),
        ("Halogen displacement (iodide)", "Cl2", 1, "NaI", 2, [("I2", 1), ("NaCl", 2)]),
        ("Sodium sulfide", "Na", 2, "S", 1, [("Na2S", 1)]),
        ("Magnesium sulfide", "Mg", 1, "S", 1, [("MgS", 1)]),
        ("Iron sulfide", "Fe", 1, "S", 1, [("FeS", 1)]),
        ("Copper sulfide", "Cu", 2, "S", 1, [("Cu2S", 1)]),
        ("Silver tarnish", "Ag", 2, "S", 1, [("Ag2S", 1)]),
        ("Carbon disulfide", "C", 1, "S", 2, [("CS2", 1)]),
        ("Magnesium nitride", "Mg", 3, "N2", 1, [("Mg3N2", 1)]),
        ("Lithium nitride", "Li", 6, "N2", 1, [("Li3N", 2)]),
    ],
    "فلزات مع الماء والأحماض": [
        ("Sodium in water", "Na", 2, "H2O", 2, [("NaOH", 2), ("H2", 1)]),
        ("Potassium in water", "K", 2, "H2O", 2, [("KOH", 2), ("H2", 1)]),
        ("Calcium in water", "Ca", 1, "H2O", 2, [("Ca(OH)2", 1), ("H2", 1)]),
        ("Magnesium in water", "Mg", 1, "H2O", 2, [("Mg(OH)2", 1), ("H2", 1)]),
        ("Iron in hydrochloric acid", "Fe", 1, "HCl", 2, [("FeCl2", 1), ("H2", 1)]),
        ("Zinc in hydrochloric acid", "Zn", 1, "HCl", 2, [("ZnCl2", 1), ("H2", 1)]),
        ("Magnesium in hydrochloric acid", "Mg", 1, "HCl", 2, [("MgCl2", 1), ("H2", 1)]),
        ("Aluminium in hydrochloric acid", "Al", 2, "HCl", 6, [("AlCl3", 2), ("H2", 3)]),
        ("Zinc in sulfuric acid", "Zn", 1, "H2SO4", 1, [("ZnSO4", 1), ("H2", 1)]),
        ("Magnesium in sulfuric acid", "Mg", 1, "H2SO4", 1, [("MgSO4", 1), ("H2", 1)]),
        ("Iron in sulfuric acid", "Fe", 1, "H2SO4", 1, [("FeSO4", 1), ("H2", 1)]),
        ("Zinc displaces copper", "Zn", 1, "CuSO4", 1, [("ZnSO4", 1), ("Cu", 1)]),
        ("Iron displaces copper", "Fe", 1, "CuSO4", 1, [("FeSO4", 1), ("Cu", 1)]),
    ],
    "أحماض وقواعد وأملاح": [
        ("Neutralization (HCl + NaOH)", "HCl", 1, "NaOH", 1, [("NaCl", 1), ("H2O", 1)]),
        ("Neutralization (HCl + KOH)", "HCl", 1, "KOH", 1, [("KCl", 1), ("H2O", 1)]),
        ("Neutralization (HNO3 + NaOH)", "HNO3", 1, "NaOH", 1, [("NaNO3", 1), ("H2O", 1)]),
        ("Neutralization (H2SO4 + NaOH)", "H2SO4", 1, "NaOH", 2, [("Na2SO4", 1), ("H2O", 2)]),
        ("Vinegar + lye", "CH3COOH", 1, "NaOH", 1, [("CH3COONa", 1), ("H2O", 1)]),
        ("Vinegar + baking soda", "CH3COOH", 1, "NaHCO3", 1,
         [("CH3COONa", 1), ("H2O", 1), ("CO2", 1)]),
        ("Limestone + acid", "HCl", 2, "CaCO3", 1, [("CaCl2", 1), ("H2O", 1), ("CO2", 1)]),
        ("Soda ash + acid", "Na2CO3", 1, "HCl", 2, [("NaCl", 2), ("H2O", 1), ("CO2", 1)]),
        ("CO2 absorbed by lye", "NaOH", 2, "CO2", 1, [("Na2CO3", 1), ("H2O", 1)]),
        ("Ammonium chloride", "NH3", 1, "HCl", 1, [("NH4Cl", 1)]),
        ("Silver chloride precipitate", "AgNO3", 2, "NaCl", 2, [("AgCl", 2), ("NaNO3", 2)]),
        ("Lead iodide precipitate", "Pb(NO3)2", 1, "KI", 2, [("PbI2", 1), ("KNO3", 2)]),
        ("Barium sulfate precipitate", "BaCl2", 1, "Na2SO4", 1, [("BaSO4", 1), ("NaCl", 2)]),
        ("Ester formation", "CH3COOH", 1, "C2H5OH", 1, [("CH3COOC2H5", 1), ("H2O", 1)]),
    ],
    "أكاسيد وماء وغازات": [
        ("Acid rain formation", "H2O", 1, "SO3", 1, [("H2SO4", 1)]),
        ("Carbonic acid (soda fizz)", "CO2", 1, "H2O", 1, [("H2CO3", 1)]),
        ("Slaking lime", "CaO", 1, "H2O", 1, [("Ca(OH)2", 1)]),
        ("Lime absorbs CO2", "CaO", 1, "CO2", 1, [("CaCO3", 1)]),
        ("Sulfurous acid", "SO2", 1, "H2O", 1, [("H2SO3", 1)]),
        ("Water-gas shift", "CO", 1, "H2O", 1, [("CO2", 1), ("H2", 1)]),
        ("Steam reforming", "CH4", 1, "H2O", 1, [("CO", 1), ("H2", 3)]),
        ("Magnesium burns in CO2", "Mg", 2, "CO2", 1, [("MgO", 2), ("C", 1)]),
        ("Thermite reaction", "Fe2O3", 1, "Al", 2, [("Al2O3", 1), ("Fe", 2)]),
        ("Copper oxide reduction", "CuO", 1, "H2", 1, [("Cu", 1), ("H2O", 1)]),
        ("Blast furnace", "Fe2O3", 1, "CO", 3, [("Fe", 2), ("CO2", 3)]),
    ],
    "كيمياء عضوية": [
        ("Methane chlorination", "CH4", 1, "Cl2", 1, [("CH3Cl", 1), ("HCl", 1)]),
        ("Hydrogenation of ethylene", "C2H4", 1, "H2", 1, [("C2H6", 1)]),
        ("Bromine test for alkenes", "C2H4", 1, "Br2", 1, [("C2H4Br2", 1)]),
        ("Hydration of ethylene", "C2H4", 1, "H2O", 1, [("C2H5OH", 1)]),
    ],
}

# ---------- كل العناصر الـ118 (تظهر في المختبر حتى لو ما لها تفاعل بعد) ----------
ELEMENT_SYMBOLS = [
    "H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne",
    "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar", "K", "Ca",
    "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn",
    "Ga", "Ge", "As", "Se", "Br", "Kr", "Rb", "Sr", "Y", "Zr",
    "Nb", "Mo", "Tc", "Ru", "Rh", "Pd", "Ag", "Cd", "In", "Sn",
    "Sb", "Te", "I", "Xe", "Cs", "Ba", "La", "Ce", "Pr", "Nd",
    "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb",
    "Lu", "Hf", "Ta", "W", "Re", "Os", "Ir", "Pt", "Au", "Hg",
    "Tl", "Pb", "Bi", "Po", "At", "Rn", "Fr", "Ra", "Ac", "Th",
    "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es", "Fm",
    "Md", "No", "Lr", "Rf", "Db", "Sg", "Bh", "Hs", "Mt", "Ds",
    "Rg", "Cn", "Nh", "Fl", "Mc", "Lv", "Ts", "Og",
]

# ---------- تفاعلات إضافية ----------
NEW_CATEGORIES = {
    "قلويات وأملاح": [
        ("Rubidium in water", "Rb", 2, "H2O", 2, [("RbOH", 2), ("H2", 1)]),
        ("Caesium in water", "Cs", 2, "H2O", 2, [("CsOH", 2), ("H2", 1)]),
        ("Strontium in water", "Sr", 1, "H2O", 2, [("Sr(OH)2", 1), ("H2", 1)]),
        ("Barium in water", "Ba", 1, "H2O", 2, [("Ba(OH)2", 1), ("H2", 1)]),
        ("Potassium in hydrochloric acid", "K", 2, "HCl", 2, [("KCl", 2), ("H2", 1)]),
        ("Sodium in hydrochloric acid", "Na", 2, "HCl", 2, [("NaCl", 2), ("H2", 1)]),
        ("Calcium in hydrochloric acid", "Ca", 1, "HCl", 2, [("CaCl2", 1), ("H2", 1)]),
        ("Rubidium chloride", "Rb", 2, "Cl2", 1, [("RbCl", 2)]),
        ("Caesium chloride", "Cs", 2, "Cl2", 1, [("CsCl", 2)]),
        ("Strontium chloride", "Sr", 1, "Cl2", 1, [("SrCl2", 1)]),
        ("Barium chloride formation", "Ba", 1, "Cl2", 1, [("BaCl2", 1)]),
        ("Barium oxide", "Ba", 2, "O2", 1, [("BaO", 2)]),
        ("Strontium oxide", "Sr", 2, "O2", 1, [("SrO", 2)]),
        ("Sodium oxide + water", "Na2O", 1, "H2O", 1, [("NaOH", 2)]),
        ("Magnesium oxide + HCl", "MgO", 1, "HCl", 2, [("MgCl2", 1), ("H2O", 1)]),
        ("Calcium oxide + HCl", "CaO", 1, "HCl", 2, [("CaCl2", 1), ("H2O", 1)]),
        ("Magnesium hydroxide + HCl", "Mg(OH)2", 1, "HCl", 2, [("MgCl2", 1), ("H2O", 2)]),
        ("Calcium hydroxide + HCl", "Ca(OH)2", 1, "HCl", 2, [("CaCl2", 1), ("H2O", 2)]),
        ("Aluminium hydroxide + HCl", "Al(OH)3", 1, "HCl", 3, [("AlCl3", 1), ("H2O", 3)]),
        ("Baking soda + HCl", "NaHCO3", 1, "HCl", 1, [("NaCl", 1), ("H2O", 1), ("CO2", 1)]),
        ("Magnesium carbonate + HCl", "MgCO3", 1, "HCl", 2, [("MgCl2", 1), ("H2O", 1), ("CO2", 1)]),
        ("Potassium hydroxide absorbs CO2", "KOH", 2, "CO2", 1, [("K2CO3", 1), ("H2O", 1)]),
        ("Limestone + sulfuric acid", "CaCO3", 1, "H2SO4", 1, [("CaSO4", 1), ("H2O", 1), ("CO2", 1)]),
        ("Barium chloride + sulfuric acid", "BaCl2", 1, "H2SO4", 1, [("BaSO4", 1), ("HCl", 2)]),
        ("Calcium chloride + soda ash", "CaCl2", 1, "Na2CO3", 1, [("CaCO3", 1), ("NaCl", 2)]),
        ("Silver nitrate + HCl", "AgNO3", 1, "HCl", 1, [("AgCl", 1), ("HNO3", 1)]),
        ("Copper(II) sulfate + NaOH", "CuSO4", 1, "NaOH", 2, [("Cu(OH)2", 1), ("Na2SO4", 1)]),
        ("Iron(III) chloride + NaOH", "FeCl3", 1, "NaOH", 3, [("Fe(OH)3", 1), ("NaCl", 3)]),
        ("Magnesium sulfate + NaOH", "MgSO4", 1, "NaOH", 2, [("Mg(OH)2", 1), ("Na2SO4", 1)]),
        ("Calcium nitrate + soda ash", "Ca(NO3)2", 1, "Na2CO3", 1, [("CaCO3", 1), ("NaNO3", 2)]),
        ("Lead nitrate + table salt", "Pb(NO3)2", 1, "NaCl", 2, [("PbCl2", 1), ("NaNO3", 2)]),
        ("Ethanol + sodium", "C2H5OH", 2, "Na", 2, [("C2H5ONa", 2), ("H2", 1)]),
    ],
    "هالوجينات وكبريت وفوسفور ونيتروجين": [
        ("Chlorine + hydrogen bromide", "Cl2", 1, "HBr", 2, [("Br2", 1), ("HCl", 2)]),
        ("Bromine + potassium iodide", "Br2", 1, "KI", 2, [("I2", 1), ("KBr", 2)]),
        ("Chlorine + potassium bromide", "Cl2", 1, "KBr", 2, [("Br2", 1), ("KCl", 2)]),
        ("Potassium bromide formation", "K", 2, "Br2", 1, [("KBr", 2)]),
        ("Potassium iodide formation", "K", 2, "I2", 1, [("KI", 2)]),
        ("Potassium fluoride formation", "K", 2, "F2", 1, [("KF", 2)]),
        ("Magnesium bromide", "Mg", 1, "Br2", 1, [("MgBr2", 1)]),
        ("Calcium bromide", "Ca", 1, "Br2", 1, [("CaBr2", 1)]),
        ("Aluminium bromide", "Al", 2, "Br2", 3, [("AlBr3", 2)]),
        ("Aluminium iodide", "Al", 2, "I2", 3, [("AlI3", 2)]),
        ("Calcium iodide", "Ca", 1, "I2", 1, [("CaI2", 1)]),
        ("Zinc iodide", "Zn", 1, "I2", 1, [("ZnI2", 1)]),
        ("Potassium sulfide", "K", 2, "S", 1, [("K2S", 1)]),
        ("Zinc sulfide", "Zn", 1, "S", 1, [("ZnS", 1)]),
        ("Aluminium sulfide", "Al", 2, "S", 3, [("Al2S3", 1)]),
        ("Calcium sulfide", "Ca", 1, "S", 1, [("CaS", 1)]),
        ("Lead sulfide", "Pb", 1, "S", 1, [("PbS", 1)]),
        ("Mercury sulfide", "Hg", 1, "S", 1, [("HgS", 1)]),
        ("Phosphorus trichloride", "P", 4, "Cl2", 6, [("PCl3", 4)]),
        ("Phosphorus pentachloride", "P", 2, "Cl2", 5, [("PCl5", 2)]),
        ("Iodine monochloride", "I2", 1, "Cl2", 1, [("ICl", 2)]),
        ("Bromine monochloride", "Br2", 1, "Cl2", 1, [("BrCl", 2)]),
        ("Hydrogen sulfide burning", "H2S", 2, "O2", 3, [("SO2", 2), ("H2O", 2)]),
        ("Nitrogen dioxide + water", "NO2", 3, "H2O", 1, [("HNO3", 2), ("NO", 1)]),
        ("Calcium + nitrogen", "Ca", 3, "N2", 1, [("Ca3N2", 1)]),
        ("Aluminium nitride", "Al", 2, "N2", 1, [("AlN", 2)]),
        ("Xenon tetrafluoride", "Xe", 1, "F2", 2, [("XeF4", 1)]),
        ("Sodium hydride", "Na", 2, "H2", 1, [("NaH", 2)]),
        ("Calcium hydride", "Ca", 1, "H2", 1, [("CaH2", 1)]),
        ("Lithium hydride", "Li", 2, "H2", 1, [("LiH", 2)]),
    ],
    "فلزات انتقالية وأكاسيدها": [
        ("Iron(III) bromide", "Fe", 2, "Br2", 3, [("FeBr3", 2)]),
        ("Zinc from zinc oxide", "ZnO", 2, "C", 1, [("Zn", 2), ("CO2", 1)]),
        ("Chromium oxidation", "Cr", 4, "O2", 3, [("Cr2O3", 2)]),
        ("Chromium oxide thermite", "Cr2O3", 1, "Al", 2, [("Al2O3", 1), ("Cr", 2)]),
        ("Titanium(IV) chloride", "Ti", 1, "Cl2", 2, [("TiCl4", 1)]),
        ("Titanium dioxide", "Ti", 1, "O2", 1, [("TiO2", 1)]),
        ("Nickel(II) chloride", "Ni", 1, "Cl2", 1, [("NiCl2", 1)]),
        ("Cobalt(II) chloride", "Co", 1, "Cl2", 1, [("CoCl2", 1)]),
        ("Cobalt(II) oxide", "Co", 2, "O2", 1, [("CoO", 2)]),
        ("Cadmium oxide", "Cd", 2, "O2", 1, [("CdO", 2)]),
        ("Gold(III) chloride", "Au", 2, "Cl2", 3, [("AuCl3", 2)]),
        ("Platinum(II) chloride", "Pt", 1, "Cl2", 1, [("PtCl2", 1)]),
        ("Silver chloride formation", "Ag", 2, "Cl2", 1, [("AgCl", 2)]),
        ("Tin(IV) oxide", "Sn", 1, "O2", 1, [("SnO2", 1)]),
        ("Copper + nitric acid", "Cu", 3, "HNO3", 8, [("Cu(NO3)2", 3), ("NO", 2), ("H2O", 4)]),
        ("Silver + nitric acid", "Ag", 3, "HNO3", 4, [("AgNO3", 3), ("NO", 1), ("H2O", 2)]),
        ("Magnesium + nitric acid", "Mg", 1, "HNO3", 2, [("Mg(NO3)2", 1), ("H2", 1)]),
        ("Zinc + acetic acid", "Zn", 1, "CH3COOH", 2, [("Zn(CH3COO)2", 1), ("H2", 1)]),
    ],
    "كربون وبورون وسيليكون وغيرها": [
        ("Carbon + steam", "C", 1, "H2O", 1, [("CO", 1), ("H2", 1)]),
        ("Ethylene combustion", "C2H4", 1, "O2", 3, [("CO2", 2), ("H2O", 2)]),
        ("Acetylene combustion", "C2H2", 2, "O2", 5, [("CO2", 4), ("H2O", 2)]),
        ("Acetylene + hydrogen", "C2H2", 1, "H2", 1, [("C2H4", 1)]),
        ("Methanol combustion", "CH3OH", 2, "O2", 3, [("CO2", 2), ("H2O", 4)]),
        ("Ethylene + chlorine", "C2H4", 1, "Cl2", 1, [("C2H4Cl2", 1)]),
        ("Boron burning", "B", 4, "O2", 3, [("B2O3", 2)]),
        ("Boron trichloride", "B", 2, "Cl2", 3, [("BCl3", 2)]),
        ("Silicon tetrachloride", "Si", 1, "Cl2", 2, [("SiCl4", 1)]),
        ("Arsenic oxidation", "As", 4, "O2", 3, [("As2O3", 2)]),
        ("Selenium dioxide", "Se", 1, "O2", 1, [("SeO2", 1)]),
    ],
}

CATEGORIES.update(NEW_CATEGORIES)

ALL_RXN = [r for rs in CATEGORIES.values() for r in rs]

SPECIES = sorted(set(ELEMENT_SYMBOLS) | {s for r in ALL_RXN for s in [r[1], r[3]] + [p for p, _ in r[5]]} | {"H2O(s)", "H2O(g)", "FIRE"})
def _pastel(i):
    r, g, b = colorsys.hls_to_rgb((i * 0.618034) % 1, 0.74, 0.6)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))

COLOR = {s: _pastel(i) for i, s in enumerate(SPECIES)}

def term(n, key):
    """يكتب الرقم قبل المادة إذا كان أكبر من 1"""
    return f"{n} {key}" if n > 1 else key

def equation(r):
    """يرجع معادلة التفاعل كنص"""
    _, a, ca, b, cb, prods = r
    lhs = f"{term(ca, a)}  +  {term(cb, b)}"
    rhs = "  +  ".join(term(n, p) for p, n in prods)
    return f"{lhs}  ⟶  {rhs}"

def run(r, a_count, b_count):
    """يرجع (عدد مرات التفاعل, الوحدات بعد التفاعل) لتفاعل واحد"""
    _, a, ca, b, cb, prods = r
    times = min(a_count // ca, b_count // cb)
    if times == 0:
        return 0, [(a, a_count), (b, b_count)]
    made = [(p, n * times) for p, n in prods]
    left = [(a, a_count - times * ca), (b, b_count - times * cb)]
    return times, [(k, n) for k, n in made + left if n > 0]

# ---------- ألوان وحالات المواد ----------
COLOR["H2O"] = "#2a9df4"        # الماء أزرق
COLOR["Br2"] = "#b5452c"
COLOR["Hg"] = "#c9d1d9"
COLOR["H2SO4"] = "#ffd27a"
COLOR["C2H5OH"] = "#f5e6a8"
COLOR["CH3COOH"] = "#eef6ff"
COLOR["HNO3"] = "#f4f48a"
COLOR["CS2"] = "#cfe9b8"
COLOR["H2O(s)"] = "#bfe9ff"     # ثلج
COLOR["H2O(g)"] = "#e6f6ff"     # بخار
COLOR["FIRE"] = "#ff7a1a"       # نار

STATE_AR = {"l": "سائل", "g": "غاز", "s": "صلب"}

# ---------- أنواع المواد ----------
LIQUIDS = {"H2O", "C2H5OH", "CH3COOH", "Br2", "CS2", "H2SO4", "HNO3", "C2H4Br2", "Hg"}
LIGHT_GASES = {"H2", "H", "OH", "CH4", "NH3", "HF", "CO", "C2H4", "N2"}
HEAVY_GASES = {"Cl2", "F2", "Cl", "F", "HCl", "HBr", "HI", "CO2", "SO2", "NO2", "H2S", "CH3Cl", "C3H8"}
OTHER_GASES = {"O2", "O", "N", "NO", "C2H6"}

# ---------- فيزياء العناصر والمركبات الجديدة ----------
LIGHT_GASES |= {"He", "Ne", "C2H2", "H2O(g)"}
HEAVY_GASES |= {"Ar", "Kr", "Xe", "Rn", "BrCl"}
LIQUIDS |= {"Br", "CH3OH", "C2H4Cl2", "PCl3"}

def lum(hex_color):
    n = int(hex_color[1:], 16)
    r, g, b = n >> 16 & 255, n >> 8 & 255, n & 255
    return 0.299 * r + 0.587 * g + 0.114 * b

def text_on(hex_color):
    return "#0b1020" if lum(hex_color) > 140 else "#ffffff"

def shade(hex_color, k):
    """يغمّق اللون (k سالب) أو يفتّحه (k موجب)"""
    n = int(hex_color[1:], 16)
    r, g, b = n >> 16 & 255, n >> 8 & 255, n & 255
    t, f = (0, -k) if k < 0 else (255, k)
    m = lambda v: round(v + (t - v) * f)
    return f"rgb({m(r)},{m(g)},{m(b)})"

# العناصر البسيطة: رمز عنصر أو جزيء عنصر (H2, O2, Na, Cl2...). الباقي مركبات.
SIMPLE = re.compile(r"[A-Z][a-z]?2?")
COMPOUNDS = [s for s in SPECIES if not SIMPLE.fullmatch(s)]

# ---------- المختبر ثلاثي الأبعاد + الجدول الدوري ----------
LANTHANIDES = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
ACTINIDES = ["Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es", "Fm", "Md", "No", "Lr"]

# مواقع العناصر في الجدول الدوري: الصف والعمود
_ROWS = {
    1: "H:1 He:18",
    2: "Li:1 Be:2 B:13 C:14 N:15 O:16 F:17 Ne:18",
    3: "Na:1 Mg:2 Al:13 Si:14 P:15 S:16 Cl:17 Ar:18",
    4: "K:1 Ca:2 Sc:3 Ti:4 V:5 Cr:6 Mn:7 Fe:8 Co:9 Ni:10 Cu:11 Zn:12 Ga:13 Ge:14 As:15 Se:16 Br:17 Kr:18",
    5: "Rb:1 Sr:2 Y:3 Zr:4 Nb:5 Mo:6 Tc:7 Ru:8 Rh:9 Pd:10 Ag:11 Cd:12 In:13 Sn:14 Sb:15 Te:16 I:17 Xe:18",
    6: "Cs:1 Ba:2 Hf:4 Ta:5 W:6 Re:7 Os:8 Ir:9 Pt:10 Au:11 Hg:12 Tl:13 Pb:14 Bi:15 Po:16 At:17 Rn:18",
    7: "Fr:1 Ra:2 Rf:4 Db:5 Sg:6 Bh:7 Hs:8 Mt:9 Ds:10 Rg:11 Cn:12 Nh:13 Fl:14 Mc:15 Lv:16 Ts:17 Og:18",
    8: " ".join(f"{s}:{c}" for s, c in zip(LANTHANIDES, range(3, 18))),
    9: " ".join(f"{s}:{c}" for s, c in zip(ACTINIDES, range(3, 18))),
}
POS = {}
for _row, _txt in _ROWS.items():
    for _tok in _txt.split():
        _sym, _col = _tok.split(":")
        POS[_sym] = (_row, int(_col))
assert set(POS) == set(ELEMENT_SYMBOLS), "table layout does not match the 118 elements"

_ALKALI = {"Li", "Na", "K", "Rb", "Cs", "Fr"}
_ALKALINE = {"Be", "Mg", "Ca", "Sr", "Ba", "Ra"}
_HALOGEN = {"F", "Cl", "Br", "I", "At", "Ts"}
_NOBLE = {"He", "Ne", "Ar", "Kr", "Xe", "Rn", "Og"}
_METALLOID = {"B", "Si", "Ge", "As", "Sb", "Te", "Po"}
_NONMETAL = {"H", "C", "N", "O", "P", "S", "Se"}

def _cat(sym):
    if sym in LANTHANIDES: return "lanthanide"
    if sym in ACTINIDES: return "actinide"
    if sym in _ALKALI: return "alkali"
    if sym in _ALKALINE: return "alkaline"
    if sym in _HALOGEN: return "halogen"
    if sym in _NOBLE: return "noble"
    if sym in _METALLOID: return "metalloid"
    if sym in _NONMETAL: return "nonmetal"
    return "transition" if 3 <= POS[sym][1] <= 12 else "post"

CAT_NAME = {
    "alkali": "قلويات", "alkaline": "قلويات ترابية", "transition": "فلزات انتقالية",
    "post": "فلزات أخرى", "metalloid": "أشباه فلزات", "nonmetal": "لا فلزات",
    "halogen": "هالوجينات", "noble": "غازات نبيلة", "lanthanide": "لانثانيدات",
    "actinide": "أكتينيدات",
}

TABLE_DATA = [{"s": s, "z": z + 1, "r": POS[s][0], "c": POS[s][1], "k": _cat(s)}
              for z, s in enumerate(ELEMENT_SYMBOLS)]

# العناصر اللي تدخل في أي تفاعل (الباقي باهت في الجدول)

def phys2(s):
    if s == 'FIRE':   # النار ثابتة ما تتحرك، وتسخّن اللي حولها
        return dict(st='s', kind='fire', up=0.0, d=1.0, e=0.0, mu=0.0, fr=1.0, m=1e9)
    # الفيزياء لكل مادة: kind = نوع الجسم، up = تسارع للأعلى (للغازات)، e = مرونة، mu = احتكاك، fr = احتكاك الأرض، m = كتلة
    if s in LIQUIDS:
        return dict(st="l", kind="liq", up=0.0, d=0.999, e=0.1, mu=0.1, fr=0.97, m=1.0)
    if s in LIGHT_GASES:
        return dict(st="g", kind="gas", up=14.0, d=0.98, e=0.5, mu=0.0, fr=1.0, m=0.4)
    if s in HEAVY_GASES:
        return dict(st="g", kind="gas", up=-4.0, d=0.98, e=0.5, mu=0.0, fr=1.0, m=0.9)
    if s in OTHER_GASES:
        return dict(st="g", kind="gas", up=0.0, d=0.98, e=0.5, mu=0.0, fr=1.0, m=0.6)
    return dict(st="s", kind="box", up=0.0, d=0.9995, e=0.25, mu=0.5, fr=0.9, m=3.0)

PHYS2 = {s: phys2(s) for s in SPECIES}

# التفاعلات اللي تحتاج حرارة (احتراق/أكسدة/تفاعلات بالحرارة)
BURN_RE = re.compile(r"combustion|burn|oxidation|thermite|blast furnace|ostwald|reforming|contact process", re.I)
RULES_JSON = json.dumps([
    {"name": r[0], "A": r[1], "ca": r[2], "B": r[3], "cb": r[4],
     "prods": [[p, n] for p, n in r[5]], "burn": bool(BURN_RE.search(r[0]))}
    for r in ALL_RXN
], ensure_ascii=False)

# القائمة السفلية: الكل، ثم كل تصنيف، ثم المركبات (للعرض)
# القائمة: أساسية (مواد المدرسة فقط)، ثم التصنيفات من الجدول، ثم المركبات
BASIC = ["H", "He", "C", "N", "O", "Ne", "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar", "K", "Ca", "Li", "Ba",
         "Fe", "Cu", "Zn", "Ag", "Sn", "Pb", "Hg", "Au", "I", "Br",
         "H2O", "H2", "O2", "CO2", "NaCl", "HCl", "NaOH", "H2SO4", "HNO3", "NH3", "CH4", "C2H5OH", "CH3COOH",
         "NaHCO3", "CaCO3", "CaCl2", "AgNO3", "KI", "Pb(NO3)2", "KMnO4", "CuSO4", "FIRE"]
BASIC = [b for b in BASIC if b in SPECIES]
DOCK = ([{"k": "basic", "name": "⭐ أساسية", "items": BASIC}]
        + [{"k": k, "name": CAT_NAME[k], "items": [e["s"] for e in TABLE_DATA if e["k"] == k]} for k in CAT_NAME]
        + [{"k": "compound", "name": "مركبات", "items": COMPOUNDS}])

# ---------- بيانات كل مادة: الاسم العربي، الحالة في الطبيعة، التصنيف، والتحذير ----------
ELEMENT_AR = dict(x.split(":") for x in """
H:هيدروجين He:هيليوم Li:ليثيوم Be:بيريليوم B:بورون C:كربون N:نيتروجين O:أكسجين F:فلور Ne:نيون
Na:صوديوم Mg:ماغنيسيوم Al:ألومنيوم Si:سيليكون P:فوسفور S:كبريت Cl:كلور Ar:أرغون K:بوتاسيوم
Ca:كالسيوم Sc:سكانديوم Ti:تيتانيوم V:فاناديوم Cr:كروم Mn:منغنيز Fe:حديد Co:كوبالت Ni:نيكل
Cu:نحاس Zn:خارصين Ga:غاليوم Ge:جرمانيوم As:زرنيخ Se:سيلينيوم Br:بروم Kr:كريبتون Rb:روبيديوم
Sr:سترونتيوم Y:إيتريوم Zr:زركونيوم Nb:نيوبيوم Mo:موليبدينوم Tc:تكنيشيوم Ru:روثينيوم Rh:روديوم
Pd:بلاديوم Ag:فضة Cd:كادميوم In:إنديوم Sn:قصدير Sb:أنتيمون Te:تيلوريوم I:يود Xe:زينون
Cs:سيزيوم Ba:باريوم La:لانثانوم Ce:سيريوم Pr:براسيوديميوم Nd:نيوديميوم Pm:بروميثيوم Sm:ساماريوم
Eu:يوروبيوم Gd:جادولينيوم Tb:تربيوم Dy:ديسبروسيوم Ho:هولميوم Er:إربيوم Tm:ثوليوم Yb:إيتيربيوم
Lu:لوتيتيوم Hf:هافنيوم Ta:تانتالوم W:تنغستن Re:رينيوم Os:أوزميوم Ir:إيريديوم Pt:بلاتين
Au:ذهب Hg:زئبق Tl:ثاليوم Pb:رصاص Bi:بزموت Po:بولونيوم At:أستاتين Rn:رادون Fr:فرانسيوم
Ra:راديوم Ac:أكتينيوم Th:ثوريوم Pa:بروتكتينيوم U:يورانيوم Np:نبتونيوم Pu:بلوتونيوم Am:أمريسيوم
Cm:كيوريوم Bk:بيركيليوم Cf:كاليفورنيوم Es:أينشتاينيوم Fm:فيرميوم Md:مندليفيوم No:نوبليوم
Lr:لورنسيوم Rf:رذرفورديوم Db:دوبنيوم Sg:سيبورغيوم Bh:بوهريوم Hs:هاسيوم Mt:مايتنيريوم
Ds:دارمشتاديوم Rg:رونتجينيوم Cn:كوبرنيسيوم Nh:نيهونيوم Fl:فليروفيوم Mc:موسكوفيوم
Lv:ليفرموريوم Ts:تينيسين Og:أوغانيسون
""".split())

COMPOUND_AR = {
    "H2O": "ماء", "H2O(s)": "ثلج", "H2O(g)": "بخار ماء", "H2O2": "ماء الأكسجين",
    "CO2": "ثاني أكسيد الكربون", "CO": "أول أكسيد الكربون", "SO2": "ثاني أكسيد الكبريت",
    "SO3": "ثالث أكسيد الكبريت", "NO": "أكسيد النيتريك", "NO2": "ثاني أكسيد النيتروجين",
    "NH3": "أمونيا", "NH4Cl": "كلوريد الأمونيوم", "CH4": "ميثان", "C2H6": "إيثان",
    "C3H8": "بروبان", "C2H4": "إيثيلين", "C2H2": "أستيلين", "C2H5OH": "كحول الإيثانول",
    "CH3OH": "كحول الميثانول", "CH3COOH": "حمض الخليك (الخل)", "C6H12O6": "جلوكوز",
    "HCl": "حمض الهيدروكلوريك", "HBr": "حمض الهيدروبروميك", "HI": "حمض الهيدرويوديك",
    "HF": "حمض الهيدروفلوريك", "H2S": "كبريتيد الهيدروجين", "H2SO4": "حمض الكبريتيك",
    "HNO3": "حمض النيتريك", "H2CO3": "حمض الكربونيك", "H2SO3": "حمض الكبريتوز",
    "NaCl": "ملح الطعام", "NaOH": "الصودا الكاوية", "KOH": "البوتاس الكاوي",
    "Ca(OH)2": "الجير المطفأ", "NaHCO3": "صودا الخبز", "Na2CO3": "صودا الغسيل",
    "CaCO3": "الحجر الجيري", "CaO": "الجير الحي", "MgO": "أكسيد المغنيسيوم",
    "Al2O3": "أكسيد الألومنيوم", "Fe2O3": "صدأ الحديد", "FeO": "أكسيد الحديدوز",
    "CuO": "أكسيد النحاس", "ZnO": "أكسيد الخارصين", "Na2O": "أكسيد الصوديوم",
    "NaNO3": "نترات الصوديوم", "AgNO3": "نترات الفضة", "KNO3": "نترات البوتاسيوم",
    "CuSO4": "كبريتات النحاس", "ZnSO4": "كبريتات الخارصين", "FeSO4": "كبريتات الحديدوز",
    "MgSO4": "كبريتات المغنيسيوم", "Na2SO4": "كبريتات الصوديوم", "BaSO4": "كبريتات الباريوم",
    "NaF": "فلوريد الصوديوم", "KCl": "كلوريد البوتاسيوم", "CaCl2": "كلوريد الكالسيوم",
    "MgCl2": "كلوريد المغنيسيوم", "AgCl": "كلوريد الفضة", "FeCl3": "كلوريد الحديد III",
    "CuCl2": "كلوريد النحاس II", "NaBr": "بروميد الصوديوم", "KI": "يوديد البوتاسيوم",
    "PbI2": "يوديد الرصاص", "CH3COONa": "خلات الصوديوم", "CS2": "ثاني كبريتيد الكربون",
    "Ag2S": "كبريتيد الفضة", "Cu(NO3)2": "نترات النحاس II", "Mg(OH)2": "هيدروكسيد المغنيسيوم",
    "Fe(OH)3": "هيدروكسيد الحديد III", "Cu(OH)2": "هيدروكسيد النحاس II", "Li2O": "أكسيد الليثيوم",
    "FIRE": "نار",
}

# الحالة الطبيعية في درجة حرارة الغرفة
GAS_RT = {"H2", "He", "N2", "O2", "F2", "Ne", "Cl2", "Ar", "Kr", "Xe", "Rn", "H", "O", "N", "F", "Cl",
          "HCl", "HBr", "HI", "HF", "CO", "CO2", "SO2", "NO", "NO2", "NH3", "CH4", "C2H6", "C2H4",
          "C2H2", "C3H8", "H2S", "H2O(g)", "CH3Cl"}
LIQ_RT = {"Br2", "Br", "Hg", "H2O", "C2H5OH", "CH3OH", "CH3COOH", "H2SO4", "HNO3", "CS2",
          "C2H4Br2", "PCl3", "C2H4Cl2"}

CAT_WARN = {
    "alkali": "يتفاعل بعنف مع الماء ويطلق هيدروجين قابل للاشتعال. لا تلمسه بيدك.",
    "alkaline": "يتفاعل مع الماء والأحماض. تجنب ملامسته للجلد والعين.",
    "halogen": "سام ومهيج للتنفس. لا تستنشقه، وافتح التهوية.",
    "noble": "غاز خامل وآمن نسبياً، لكنه يزيح الأكسجين في الأماكن المغلقة.",
    "transition": "بعض مركباته سامة بالتراكم. تجنب الاستنشاق واللمس.",
    "post": "تجنب الاستنشاق واللمس، وتعامل معه بحذر.",
    "metalloid": "تجنب الاستنشاق واللمس، وبعض أشكاله سامة.",
    "nonmetal": "قد يكون مهيجاً أو سامّاً، تعامل معه بحذر.",
    "lanthanide": "تعامل معه بحذر ومع مشرف فقط.",
    "actinide": "بعضه مشع. لا تتعامل معه بدون مشرف.",
}
WARN_SPECIAL = {
    "Hg": "سام جداً ويضر الجهاز العصبي. إذا انسكب لا تلمسه، ابتعد وأبلغ المعلم فوراً.",
    "Na": "يتفاعل بعنف مع الماء ويطلق هيدروجين قابل للاشتعال. لا تضعه بالماء.",
    "K": "يتفاعل بعنف مع الماء ويشتعل تلقائياً. لا تضعه بالماء.",
    "Li": "يتفاعل مع الماء ويطلق هيدروجين قابل للاشتعال.",
    "Rb": "يشتعل تلقائياً ويتفاعل بعنف مع الماء.", "Cs": "يشتعل تلقائياً ويتفاعل بعنف مع الماء.",
    "Ca": "يتفاعل مع الماء بقوة. تجنب ملامسته للجلد والعين.",
    "Mg": "يشتعل بلهب أبيض ساطع. لا تقرب منه النار بدون حماية.",
    "P": "الفوسفور الأبيض يشتعل تلقائياً في الهواء وسام. لا تتعامل معه بدون مشرف.",
    "F2": "غاز سام جداً وأكال يسبب حروقاً شديدة. ممنوع التعامل معه بدون مشرف ومعدات.",
    "Cl2": "غاز سام يهيج الرئتين. ابتعد عنه وافتح التهوية فوراً.",
    "Br2": "سائل أحمر سام وأكال، أبخرته تهيج العين والتنفس.",
    "Br": "أبخرته سامة ومهيجة، تجنب استنشاقها.",
    "I2": "يهيج العين والجلد. لا تستنشق أبخرته.",
    "H2": "قابل للاشتعال بشدة. ابعد عن النار واللهب.",
    "O2": "يساعد على الاشتعال. ابعد عن المواد القابلة للاشتعال.",
    "CO": "غاز سام عديم الرائحة يمنع وصول الأكسجين للدم. ابتعد وافتح التهوية.",
    "H2S": "غاز سام برائحة البيض الفاسد يضر الأعصاب. ابتعد فوراً.",
    "NO2": "غاز سام ومهيج للتنفس. لا تستنشقه.", "SO2": "غاز سام ومهيج للتنفس. لا تستنشقه.",
    "NH3": "غاز سام ومهيج للعين والتنفس.", "NO": "غاز سام ومهيج للتنفس.",
    "HCl": "حمض أكال للغاية. يحرق الجلد والعين.", "HBr": "حمض أكال للغاية. يحرق الجلد والعين.",
    "HI": "حمض أكال للغاية. يحرق الجلد والعين.",
    "HF": "حمض خطير جداً، يخترق الجلد ويسبب حروقاً عميقة. ممنوع التعامل معه بدون مشرف.",
    "H2SO4": "حمض كبريتيك أكال جداً. إذا لمسك اغسله بالماء الكثير فوراً.",
    "HNO3": "حمض نيتريك أكال ومؤكسد يصبغ الجلد ويحرقه.",
    "NaOH": "قلوي أكال يحرق الجلد والعين. اغسله بالماء الكثير فوراً.",
    "KOH": "قلوي أكال يحرق الجلد والعين. اغسله بالماء الكثير فوراً.",
    "C2H5OH": "قابل للاشتعال. ابعد عن النار والحرارة.",
    "CH3OH": "قابل للاشتعال، وسام جداً إذا ابتلع.",
    "CS2": "سائل شديد الاشتعال وسام. ابعد عن أي مصدر حرارة.",
    "CH4": "غاز قابل للاشتعال ويكون خطيراً مع الهواء. ابعد عن النار.",
    "C2H6": "غاز قابل للاشتعال. ابعد عن النار.", "C3H8": "غاز قابل للاشتعال. ابعد عن النار.",
    "C2H4": "غاز قابل للاشتعال. ابعد عن النار.", "C2H2": "غاز شديد الاشتعال. ابعد عن النار.",
    "AgNO3": "يصبغ الجلد ويسبب حروقاً، وضار للعين.",
    "CuSO4": "ضار إذا ابتلع، ويهيج العين والجلد.",
    "H2O(s)": "ثلج بارد جداً. لا تلمسه بيد عارية لمدة طويلة لتجنب حروق البرد.",
    "H2O(g)": "بخار ساخن جداً عند التسخين. يسبب حروقاً.",
    "FIRE": "نار حقيقية وخطرة. ابعد عنها ولا تقرّب منها أي شيء قابل للاشتعال.",
}
GENERIC_WARN = "مركب كيميائي. تعامل معه بحذر، ولا تستنشقه أو تلمسه بدون معرفة خصائصه."

def _state_ar(s):
    if s in GAS_RT: return "غاز"
    if s in LIQ_RT: return "سائل"
    return "صلب"

INFO = {}
for _s in SPECIES:
    _is_el = _s in POS
    if _s == "FIRE":
        _cat_ar = "مصدر حرارة"
    elif _is_el:
        _cat_ar = CAT_NAME[_cat(_s)]
    else:
        _cat_ar = "مركب"
    _warn = WARN_SPECIAL.get(_s) or (CAT_WARN[_cat(_s)] if _is_el else GENERIC_WARN)
    INFO[_s] = {
        "ar": ELEMENT_AR.get(_s) or COMPOUND_AR.get(_s, _s),
        "f": _s,
        "st": "نار" if _s == "FIRE" else _state_ar(_s),
        "cat": _cat_ar,
        "warn": _warn,
    }

# جزيئات العناصر (مثل Cl2 و O2): نعرض اسم العنصر مع كلمة "جزيء"
for _s in SPECIES:
    if re.fullmatch(r"[A-Z][a-z]?2", _s) and _s[:-1] in POS:
        _b = _s[:-1]
        INFO[_s]["ar"] = "جزيء " + ELEMENT_AR[_b]
        INFO[_s]["cat"] = CAT_NAME[_cat(_b)]
        INFO[_s]["warn"] = WARN_SPECIAL.get(_s) or CAT_WARN[_cat(_b)]

ELEMENT_EN = dict(x.split(":") for x in """
H:Hydrogen He:Helium Li:Lithium Be:Beryllium B:Boron C:Carbon N:Nitrogen O:Oxygen F:Fluorine Ne:Neon
Na:Sodium Mg:Magnesium Al:Aluminium Si:Silicon P:Phosphorus S:Sulfur Cl:Chlorine Ar:Argon K:Potassium
Ca:Calcium Sc:Scandium Ti:Titanium V:Vanadium Cr:Chromium Mn:Manganese Fe:Iron Co:Cobalt Ni:Nickel
Cu:Copper Zn:Zinc Ga:Gallium Ge:Germanium As:Arsenic Se:Selenium Br:Bromine Kr:Krypton Rb:Rubidium
Sr:Strontium Y:Yttrium Zr:Zirconium Nb:Niobium Mo:Molybdenum Tc:Technetium Ru:Ruthenium Rh:Rhodium
Pd:Palladium Ag:Silver Cd:Cadmium In:Indium Sn:Tin Sb:Antimony Te:Tellurium I:Iodine Xe:Xenon
Cs:Caesium Ba:Barium La:Lanthanum Ce:Cerium Pr:Praseodymium Nd:Neodymium Pm:Promethium Sm:Samarium
Eu:Europium Gd:Gadolinium Tb:Terbium Dy:Dysprosium Ho:Holmium Er:Erbium Tm:Thulium Yb:Ytterbium
Lu:Lutetium Hf:Hafnium Ta:Tantalum W:Tungsten Re:Rhenium Os:Osmium Ir:Iridium Pt:Platinum Au:Gold
Hg:Mercury Tl:Thallium Pb:Lead Bi:Bismuth Po:Polonium At:Astatine Rn:Radon Fr:Francium Ra:Radium
Ac:Actinium Th:Thorium Pa:Protactinium U:Uranium Np:Neptunium Pu:Plutonium Am:Americium Cm:Curium
Bk:Berkelium Cf:Californium Es:Einsteinium Fm:Fermium Md:Mendelevium No:Nobelium Lr:Lawrencium
Rf:Rutherfordium Db:Dubnium Sg:Seaborgium Bh:Bohrium Hs:Hassium Mt:Meitnerium Ds:Darmstadtium
Rg:Roentgenium Cn:Copernicium Nh:Nihonium Fl:Flerovium Mc:Moscovium Lv:Livermorium Ts:Tennessine Og:Oganesson
""".split())
COMPOUND_EN = {
    "H2O": "Water", "H2O(s)": "Ice", "H2O(g)": "Water vapor", "CO2": "Carbon dioxide",
    "CO": "Carbon monoxide", "NH3": "Ammonia", "CH4": "Methane", "NaCl": "Sodium chloride",
    "NaOH": "Sodium hydroxide", "H2SO4": "Sulfuric acid", "HCl": "Hydrochloric acid",
    "HNO3": "Nitric acid", "CaCO3": "Calcium carbonate", "C2H5OH": "Ethanol",
    "CH3COOH": "Acetic acid", "Fe2O3": "Iron(III) oxide", "CuSO4": "Copper(II) sulfate",
    "AgNO3": "Silver nitrate", "H2S": "Hydrogen sulfide", "SO2": "Sulfur dioxide",
    "C6H12O6": "Glucose", "NaHCO3": "Sodium bicarbonate", "FIRE": "Fire",
}
for _s, _e in list(ELEMENT_EN.items()):
    pass
for _s in SPECIES:
    if _s in INFO:
        _base = _s[:-1] if (_s[-1:] == "2" and _s[:-1] in ELEMENT_EN) else _s
        INFO[_s]["en"] = ELEMENT_EN.get(_base) or COMPOUND_EN.get(_s)

# ---------- بيانات الواقعية: الكتل الذرية، ألوان، خطورة، درجات الانصهار والغليان ----------
ATOMIC_MASS = {k: float(v) for k, v in (x.split(":") for x in """
H:1.008 He:4.0026 Li:6.94 Be:9.0122 B:10.81 C:12.011 N:14.007 O:15.999 F:18.998 Ne:20.180
Na:22.990 Mg:24.305 Al:26.982 Si:28.085 P:30.974 S:32.06 Cl:35.45 Ar:39.948 K:39.098 Ca:40.078
Sc:44.956 Ti:47.867 V:50.942 Cr:51.996 Mn:54.938 Fe:55.845 Co:58.933 Ni:58.693 Cu:63.546 Zn:65.38
Ga:69.723 Ge:72.630 As:74.922 Se:78.971 Br:79.904 Kr:83.798 Rb:85.468 Sr:87.62 Y:88.906 Zr:91.224
Nb:92.906 Mo:95.95 Tc:98 Ru:101.07 Rh:102.91 Pd:106.42 Ag:107.87 Cd:112.41 In:114.82 Sn:118.71
Sb:121.76 Te:127.60 I:126.90 Xe:131.29 Cs:132.91 Ba:137.33 La:138.91 Ce:140.12 Pr:140.91 Nd:144.24
Pm:145 Sm:150.36 Eu:151.96 Gd:157.25 Tb:158.93 Dy:162.50 Ho:164.93 Er:167.26 Tm:168.93 Yb:173.05
Lu:174.97 Hf:178.49 Ta:180.95 W:183.84 Re:186.21 Os:190.23 Ir:192.22 Pt:195.08 Au:196.97 Hg:200.59
Tl:204.38 Pb:207.2 Bi:208.98 Po:209 At:210 Rn:222 Fr:223 Ra:226 Ac:227 Th:232.04 Pa:231.04 U:238.03
Np:237 Pu:244 Am:243 Cm:247 Bk:247 Cf:251 Es:252 Fm:257 Md:258 No:259 Lr:266 Rf:267 Db:268 Sg:269
Bh:270 Hs:277 Mt:278 Ds:281 Rg:282 Cn:285 Nh:286 Fl:289 Mc:290 Lv:293 Ts:294 Og:294
""".split())}

REAL_DATA = {
    "mass": ATOMIC_MASS,
    # لون المحلول الناتج: [اللون, الاسم بالعربي]
    "sol": {
        "CuSO4": ["#2f7bd9", "أزرق"], "Cu(NO3)2": ["#3b8ad6", "أزرق"], "CuCl2": ["#2fa59a", "أخضر مزرق"],
        "FeCl3": ["#d9a520", "أصفر برتقالي"], "FeCl2": ["#a8c97a", "أخضر فاتح"], "FeSO4": ["#9ccc65", "أخضر باهت"],
        "NiCl2": ["#4caf6a", "أخضر"], "CoCl2": ["#e0508f", "وردي"], "KMnO4": ["#8e24aa", "بنفسجي"],
        "K2Cr2O7": ["#ff8f00", "برتقالي"], "CrCl3": ["#6a4fb0", "بنفسجي"],
    },
    # الرواسب: [اللون, الاسم بالعربي]
    "ppt": {
        "AgCl": ["#f4f4f4", "أبيض"], "BaSO4": ["#f6f6f6", "أبيض"], "PbI2": ["#ffd800", "أصفر ذهبي"],
        "Cu(OH)2": ["#3f7fe0", "أزرق"], "Fe(OH)3": ["#b5521b", "بني محمر"], "Mg(OH)2": ["#f2f2f2", "أبيض"],
        "Al(OH)3": ["#f0f0f0", "أبيض جيلاتيني"], "CaCO3": ["#f5f2e6", "أبيض"], "Ag2S": ["#2b2b2b", "أسود"],
        "AgBr": ["#f3ecb8", "أصفر باهت"], "Zn(OH)2": ["#f4f4f4", "أبيض"],
    },
    # ألوان الغازات: [اللون, الشفافية]. غير المذكور: غاز عديم اللون
    "gasc": {
        "Cl2": ["#c4dd3a", 0.5], "Cl": ["#c4dd3a", 0.5], "F2": ["#e8f08a", 0.35], "F": ["#e8f08a", 0.35],
        "NO2": ["#a2501b", 0.55], "Br2": ["#b5452c", 0.5], "Br": ["#b5452c", 0.5], "I2": ["#8a4fc9", 0.5],
        "H2O(g)": ["#ffffff", 0.42], "Ne": ["#ff7a3a", 0.3], "He": ["#fff0b3", 0.22], "Ar": ["#c9a8ff", 0.25],
        "Kr": ["#d9d2ff", 0.25], "Xe": ["#b9a6ff", 0.28], "Rn": ["#8dffb0", 0.25], "HCl": ["#e8f4ff", 0.3],
    },
    "liqc": {
        "H2O": "#6cb4f0", "C2H5OH": "#dbe9ef", "CH3OH": "#dbe9ef", "CH3COOH": "#e3eef3", "H2SO4": "#e7d9a6",
        "HNO3": "#ecec9a", "Br2": "#8a2c14", "Br": "#8a2c14", "CS2": "#d6e6c3", "Hg": "#c3ccd5",
        "C2H4Br2": "#e8e2cf", "C2H4Cl2": "#dce8ea", "PCl3": "#e6eed8",
    },
    "tox": ["Pb", "Tl", "Be", "Cl2", "F2", "Cl", "F", "HCl", "HBr", "HI", "HF", "CO", "SO2", "NO", "NO2", "NH3", "H2S", "CH3Cl",
            "Br2", "Br", "Hg", "PCl3", "CS2", "As", "As2O3", "C2H4Br2", "C2H4Cl2", "CH3OH", "Cd", "Se"],
    "cor": ["H2SO4", "HNO3", "NaOH", "KOH", "LiOH", "RbOH", "CsOH", "Ca(OH)2", "Ba(OH)2", "Sr(OH)2", "HCl", "HBr",
            "HI", "HF", "Br2", "Br", "F2", "Cl2", "PCl3", "CH3COOH", "Na2O", "K2O", "CaO", "AgNO3", "Hg"],
    "fla": ["Mg", "H2", "H", "CH4", "C2H2", "C2H4", "C2H6", "C3H8", "CO", "C2H5OH", "CH3OH", "CS2", "CH3Cl"],
    "wr": ["Li", "Na", "K", "Rb", "Cs", "Fr", "Ca", "Sr", "Ba", "Na2O", "K2O", "Li2O", "CaH2", "LiH", "NaH", "KH"],
    # [درجة الانصهار, درجة الغليان] بالسلزيوس
    "mpbp": {
        "H2O": [0, 100], "C2H5OH": [-114, 78], "CH3OH": [-98, 65], "CH3COOH": [17, 118], "H2SO4": [10, 337],
        "HNO3": [-42, 83], "CS2": [-111, 46], "PCl3": [-94, 76], "C2H4Br2": [10, 131], "C2H4Cl2": [-35, 84],
        "Br2": [-7, 59], "Br": [-7, 59], "Hg": [-39, 357],
        "Na": [98, 883], "K": [63, 759], "Li": [180, 1342], "Rb": [39, 688], "Cs": [28, 671], "Ca": [842, 1484],
        "Mg": [650, 1091], "Al": [660, 2470], "Zn": [420, 907], "Pb": [327, 1749], "Sn": [232, 2602],
        "S": [115, 445], "P": [44, 280], "I2": [114, 184], "I": [114, 184], "Ga": [30, 2400], "Bi": [271, 1564],
        "Cd": [321, 767], "Tl": [304, 1473], "In": [157, 2072], "Se": [221, 685], "Sb": [631, 1587], "Te": [450, 988],
        "Ag": [962, 2162], "As": [615, 615],
        "NaOH": [323, 1388], "KOH": [406, 1327], "NaCl": [801, 1413], "KCl": [770, 1420], "AgNO3": [212, 444],
        "NaNO3": [308, 380], "KNO3": [334, 400], "CaCl2": [772, 1935], "MgCl2": [714, 1412], "NaBr": [747, 1390],
        "KI": [681, 1330], "NaF": [993, 1704], "ZnCl2": [290, 732], "FeCl3": [306, 315], "SnCl2": [247, 623],
        "PbI2": [402, 954], "CH3COONa": [324, 400], "Ca(OH)2": [580, 2850],
        "NH3": [-78, -33], "Cl2": [-101, -34], "SO2": [-72, -10], "H2S": [-86, -60], "HCl": [-114, -85],
        "HBr": [-87, -66], "HI": [-51, -35], "HF": [-83, 19.5], "CH3Cl": [-97, -24], "C3H8": [-188, -42],
        "C2H6": [-182, -89], "CO2": [-78, -78], "CH4": [-182, -161], "C2H4": [-169, -104], "C2H2": [-80, -84],
        "NO2": [-11, 21], "O2": [-218, -183], "N2": [-210, -196], "H2": [-259, -253], "F2": [-220, -188],
        "CO": [-205, -191], "NO": [-164, -152],
    },
}
REAL_JSON = json.dumps(REAL_DATA, ensure_ascii=False)
_HAZ = set(REAL_DATA["tox"] + REAL_DATA["cor"] + REAL_DATA["fla"] + REAL_DATA["wr"])
for _s in INFO:
    if _s not in _HAZ and _s not in WARN_SPECIAL and _s != "FIRE":
        INFO[_s]["warn"] = "لا يحتاج وقاية خاصة في الظروف العادية. اتبع قواعد النظافة في المختبر."
for _s in INFO:
    INFO[_s]["hz"] = _s in _HAZ


LAB_TEMPLATE = r'''
<!DOCTYPE html>
<html dir="rtl" lang="ar"><head>
<meta name="viewport" content="width=device-width, initial-scale=1"><meta charset="utf-8">
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; }
  body {
    padding: 16px; font-family: "Segoe UI", Tahoma, Arial, sans-serif; color: #e8ecf7;
    background: radial-gradient(900px 420px at 50% -120px, #26377a 0%, transparent 70%), #0a0f1f;
  }
  button, input { font-family: inherit; }
  .head { display: flex; align-items: center; justify-content: space-between; margin: 0 2px 12px; }
  .title { font-size: 22px; font-weight: 800; letter-spacing: .2px;
           background: linear-gradient(90deg, #7ec8ff, #b38cff 55%, #ff9a6b);
           -webkit-background-clip: text; background-clip: text; color: transparent; }
  .panel { background: rgba(16, 24, 46, .78); border: 1px solid rgba(120,150,220,.18);
           border-radius: 16px; box-shadow: 0 12px 32px rgba(0,0,0,.35); }
  #top { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; padding: 10px 12px; margin-bottom: 12px; }
  .btn { padding: 8px 14px; border-radius: 11px; border: 1px solid rgba(120,150,220,.28);
         background: linear-gradient(180deg, #24335f, #17213f); color: #e8ecf7;
         font-size: 14px; font-weight: 600; cursor: pointer; white-space: nowrap;
         transition: transform .12s ease, box-shadow .2s ease, border-color .2s ease; }
  .btn:hover { transform: translateY(-1px); box-shadow: 0 6px 18px rgba(70,130,255,.28); border-color: rgba(120,160,255,.5); }
  .btn:active { transform: translateY(0); }
  .btn.on { background: linear-gradient(180deg, #b44a1c, #7a2e12); border-color: #ff8a3d; box-shadow: 0 6px 18px rgba(255,120,50,.3); }
  .btn:focus-visible, .tab:focus-visible, .chip:focus-visible { outline: 2px solid #7ec8ff; outline-offset: 2px; }
  .slider { display: flex; align-items: center; gap: 8px; font-size: 13px; color: #aab3cc; white-space: nowrap; }
  input[type=range] { -webkit-appearance: none; appearance: none; width: 130px; height: 6px; border-radius: 6px;
                      background: linear-gradient(90deg, #3aa0ff, #7a5cff); outline: none; cursor: pointer; }
  input[type=range]::-webkit-slider-thumb { -webkit-appearance: none; width: 16px; height: 16px; border-radius: 50%;
                      background: #fff; box-shadow: 0 0 0 4px rgba(91,141,224,.35); }
  input[type=range]::-moz-range-thumb { width: 16px; height: 16px; border: none; border-radius: 50%; background: #fff; }
  input[type=number] { width: 70px; background: #0e1427; color: #e8ecf7; border: 1px solid rgba(120,150,220,.28);
                       border-radius: 9px; padding: 5px 8px; }
  #tval { display: inline-block; min-width: 52px; text-align: center; direction: ltr; unicode-bidi: isolate; }
  #badge { padding: 6px 14px; border-radius: 999px; font-weight: 700; font-size: 14px; color: #fff;
           background: linear-gradient(90deg, #2b4a8a, #5b3c9a); box-shadow: 0 4px 14px rgba(91,60,154,.4); }
  #count { margin-inline-start: auto; font-size: 13px; color: #9aa6c7; white-space: nowrap; padding: 5px 10px;
           border-radius: 999px; background: rgba(255,255,255,.05); }
  #room { position: relative; width: 100%; max-width: 800px; margin: 0 auto; aspect-ratio: 800 / 560; border-radius: 18px; overflow: hidden;
          border: 1px solid rgba(120,150,220,.22); box-shadow: 0 24px 60px rgba(0,0,0,.5); }
  #room canvas { display: block; width: 100%; height: 100%; cursor: crosshair; touch-action: none; }
  #cams { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 12px; align-items: center; }
  #cams span { font-size: 13px; color: #9aa6c7; margin-inline-end: 4px; }
  #hint { font-size: 12.5px; line-height: 1.9; color: #8c97b5; padding: 10px 14px; margin-top: 12px; }
  #dock { margin-top: 12px; padding: 12px; }
  #tabs { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; margin-bottom: 10px; }
  .tab { padding: 6px 13px; border-radius: 999px; border: 1px solid rgba(120,150,220,.22);
         background: rgba(30,42,78,.7); color: #c7d0ea; font-size: 12.5px; cursor: pointer;
         transition: background .2s, transform .12s; }
  .tab:hover { background: #2a3b6e; transform: translateY(-1px); }
  .tab.on { background: linear-gradient(90deg, #3a6fd0, #6a4fd0); border-color: #7ea8ff; color: #fff;
            box-shadow: 0 4px 14px rgba(70,110,230,.35); }
  #search { padding: 7px 14px; border-radius: 999px; border: 1px solid rgba(120,150,220,.22); background: #0b1224;
            color: #e8ecf7; font-size: 13px; width: 180px; margin-inline-start: auto; max-width: 100%; outline: none; }
  #search:focus { border-color: #7ec8ff; box-shadow: 0 0 0 3px rgba(126,200,255,.2); }
  #chips { display: grid; grid-template-columns: repeat(auto-fill, minmax(96px, 1fr)); gap: 8px; max-height: 260px; overflow: auto; padding: 4px; }
  .chip { min-width: 42px; padding: 7px 9px; border-radius: 10px; border: none; font-size: 13px; font-weight: 800;
          cursor: pointer; text-align: center;
          box-shadow: 0 2px 6px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.35);
          transition: transform .12s ease, box-shadow .2s ease; }
  .chip:hover { transform: translateY(-2px); box-shadow: 0 6px 14px rgba(0,0,0,.45); }
  .chip.on { outline: 2px solid #fff; outline-offset: 2px; box-shadow: 0 0 16px rgba(255,255,255,.35); }
  #log { height: 120px; overflow: auto; font-size: 13px; padding: 10px 14px; margin-top: 12px; }
  #log div { padding: 5px 0; border-bottom: 1px dashed rgba(120,150,220,.15); }
  #log div:last-child { border-bottom: none; }
  #log b { color: #ffd38a; }
  #info { position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); width: min(380px, 92vw);
          padding: 16px 18px; z-index: 40; display: none; }
  .i-head { display: flex; justify-content: space-between; align-items: center; gap: 10px;
            font-size: 18px; font-weight: 800; margin-bottom: 10px; }
  #iBody { font-size: 14px; line-height: 2; color: #d7def2; }
  #iBody .warn { margin-top: 8px; padding: 10px 12px; border-radius: 12px; background: rgba(255,90,60,.15);
                 border: 1px solid rgba(255,90,60,.45); color: #ffd1c6; line-height: 1.8; }
  #iAdd { margin-top: 12px; width: 100%; }
  .i-top { display: flex; gap: 12px; align-items: center; margin-bottom: 8px; }
  #iAvatar { width: 96px; height: 96px; flex-shrink: 0; }
  #iPhoto { flex: 1; min-height: 90px; display: flex; align-items: center; justify-content: center; }
  #iPhoto img { width: 100%; max-height: 120px; object-fit: cover; border-radius: 12px; display: block; }
  .ph-load { font-size: 12.5px; color: #8c97b5; text-align: center; padding: 8px; }
  #iWiki { font-size: 13px; line-height: 1.9; color: #b8c3e0; margin-top: 10px; }
  #mobBtn { display: none; }
  html, body.mobile { height: 100%; overflow: hidden; }
  body.mobile { padding: 4px 4px 80px; }
  body.mobile .head, body.mobile #hint, body.mobile #cams, body.mobile #log,
  body.mobile #gLab, body.mobile #cntLab { display: none; }
  body.mobile #top { gap: 8px; padding: 8px; margin-bottom: 8px; }
  body.mobile #badge { max-width: 130px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; padding: 6px 10px; }
  body.mobile #count { font-size: 12px; padding: 4px 8px; }
  body.mobile .btn { padding: 8px 10px; font-size: 13px; }
  body.mobile #room { max-width: none; border-radius: 14px; aspect-ratio: 400 / 440; }
  body.mobile #mobBtn { display: block; position: fixed; left: 50%; bottom: 14px; transform: translateX(-50%);
                        z-index: 31; padding: 14px 26px; font-size: 16px; border-radius: 999px;
                        box-shadow: 0 10px 26px rgba(70,130,255,.35); }
  body.mobile #dock { position: fixed; left: 0; right: 0; bottom: 0; margin: 0; z-index: 30;
                      border-radius: 20px 20px 0 0; max-height: 62vh; display: flex; flex-direction: column;
                      transform: translateY(105%); transition: transform .25s ease; }
  body.mobile #dock.open { transform: translateY(0); }
  body.mobile #tabs { flex-wrap: nowrap; overflow-x: auto; padding-bottom: 4px; }
  body.mobile #search { width: 140px; flex-shrink: 0; }
  body.mobile #chips { display: grid; grid-template-columns: repeat(auto-fill, minmax(54px, 1fr));
                       max-height: none; overflow: auto; flex: 1; }
  body.mobile .chip { min-width: 0; padding: 10px 4px; font-size: 13px; }
  .overlay { position: fixed; inset: 0; background: rgba(4,8,18,.72); display: flex; align-items: center;
             justify-content: center; z-index: 60; }
  .card { width: min(460px, 92vw); padding: 22px; text-align: center; }
  .s-title { font-size: 20px; font-weight: 800; color: #ffd38a; margin-bottom: 12px; }
  .s-text { font-size: 14.5px; line-height: 2.1; color: #e3e9fa; margin-bottom: 16px; }
  #safe.hidden { display: none; }
  @media (max-width: 680px) {
    body { padding: 10px; }
    input[type=range] { width: 100px; }
    #count { margin-inline-start: 0; }
    #search { width: 100%; margin-inline-start: 0; }
    .chip { min-width: 48px; padding: 10px; font-size: 14px; }
    #chips { max-height: 300px; }
  }
  #tools { display: flex; gap: 14px; flex-wrap: wrap; align-items: center; padding: 8px 12px; margin-bottom: 12px; }
  #tools .grp { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
  #tools .lab { font-size: 12.5px; color: #9aa6c7; }
  .btn.tg.on { background: linear-gradient(180deg, #1f8a52, #145a36); border-color: #4be08e; box-shadow: 0 6px 18px rgba(40,200,120,.3); }
  #safeBox { min-width: 150px; font-size: 12.5px; color: #c7d0ea; }
  #safeTrack { height: 8px; border-radius: 6px; background: rgba(255,255,255,.12); overflow: hidden; margin-top: 4px; }
  #safeFill { height: 100%; width: 100%; background: #3ad07a; transition: width .3s, background .3s; }
  #toolsBtn { display: none; }
  #expBar { display: none; padding: 10px 14px; margin-bottom: 12px; border-color: rgba(255,200,100,.35); }
  .eb-head { display: flex; gap: 10px; align-items: center; justify-content: space-between; font-size: 16px; }
  #ebTime { color: #9aa6c7; font-size: 13px; margin-inline-start: auto; }
  #ebGoal { font-size: 13px; color: #c7d0ea; margin: 6px 0; line-height: 1.8; }
  .st { font-size: 13.5px; padding: 3px 0; color: #9aa6c7; }
  .st.done { color: #8fe3b0; } .st.cur { color: #ffd38a; font-weight: 700; }
  #expBar.fold #ebGoal, #expBar.fold #ebSteps { display: none; }
  #qty { margin-top: 12px; padding: 10px 14px; }
  .q-head { font-weight: 700; margin-bottom: 6px; } .q-note { font-size: 12px; color: #8c97b5; font-weight: 400; }
  .tbl { width: 100%; border-collapse: collapse; font-size: 13px; }
  .tbl th, .tbl td { padding: 4px 8px; border-bottom: 1px solid rgba(120,150,220,.15); text-align: right; }
  .tbl th { color: #9aa6c7; font-weight: 600; } .tbl tr.tot td { color: #ffd38a; font-weight: 700; } .tbl tr.badr td { color: #ff8a7a; }
  #modal { z-index: 80; }
  #modalCard { width: min(580px, 94vw); max-height: 88vh; overflow: auto; padding: 20px; text-align: right; background: rgba(16,24,46,.97); border: 1px solid rgba(120,150,220,.3); border-radius: 16px; }
  .mtabs { display: flex; gap: 6px; margin-bottom: 12px; }
  .opt { display: block; width: 100%; text-align: right; margin: 6px 0; }
  .expc { display: flex; align-items: center; gap: 12px; width: 100%; text-align: right; margin: 6px 0; padding: 10px 14px; white-space: normal; }
  .expc .ei { font-size: 26px; } .expc .et { flex: 1; line-height: 1.6; } .expc small { color: #9aa6c7; font-weight: 400; } .expc .eb { color: #8fe3b0; font-weight: 800; }
  .fld { width: 100%; background: #0e1427; color: #e8ecf7; border: 1px solid rgba(120,150,220,.28); border-radius: 9px; padding: 8px 10px; margin: 5px 0; font-size: 14px; }
  .fld.col { width: 60px; padding: 2px; height: 38px; }
  .row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  .chk { display: inline-block; margin: 4px 8px 4px 0; font-size: 13px; color: #c7d0ea; }
  .bad { color: #ff8a7a; margin: 8px 0; } .okm { color: #8fe3b0; margin: 8px 0; }
  .vlist { text-align: right; line-height: 1.9; font-size: 13.5px; color: #ffd1c6; padding-inline-start: 22px; }
  .rep { text-align: center; padding: 10px; } .rep .score { font-size: 44px; font-weight: 900; color: #ffd38a; } .rep small { font-size: 16px; color: #9aa6c7; }
  body.mobile #tools { display: none; position: fixed; top: 56px; left: 4px; right: 4px; z-index: 35; gap: 8px; }
  body.mobile #tools.show { display: flex; }
  body.mobile #toolsBtn { display: inline-block; }
  body.mobile #qty { display: none; }
  body.mobile #expBar { position: fixed; left: 4px; right: 4px; top: 56px; z-index: 34; max-height: 42vh; overflow: auto; margin: 0; }
  @media (min-width: 1100px) {
  }
  .chip { position: relative; }
  .chip b { display: block; font-size: 15px; }
  .chip small { display: block; font-size: 11px; font-weight: 600; opacity: .9; }
  .chip i.hz { position: absolute; top: 5px; inset-inline-end: 6px; width: 9px; height: 9px; border-radius: 50%; background: #ff4d3d; box-shadow: 0 0 0 2px rgba(255,255,255,.85); }
  body.mobile #chips { grid-template-columns: repeat(auto-fill, minmax(80px, 1fr)); }
  /* الجوال: الأدوات والسجل والكميات والتجارب تظهر تحت المختبر مباشرة */
  html, body.mobile { height: auto; overflow-y: auto; overflow-x: hidden; }
  body.mobile #toolsBtn { display: none !important; }
  body.mobile #tools { display: flex !important; position: static; flex-wrap: wrap; gap: 6px; padding: 8px; margin: 0 0 8px; z-index: auto; }
  body.mobile #tools .grp { gap: 4px; flex-wrap: wrap; }
  body.mobile #tools .btn { padding: 6px 8px; font-size: 12px; }
  body.mobile #tools .lab { font-size: 12px; }
  body.mobile #safeBox { min-width: 120px; }
  body.mobile #expBar { display: block !important; position: static; max-height: none; overflow: visible; margin: 0 0 8px; padding: 8px; }
  body.mobile #expBar.fold #ebGoal, body.mobile #expBar.fold #ebSteps { display: block; }
  body.mobile #log { display: block !important; max-height: 130px; overflow-y: auto; font-size: 12px; margin: 0 0 8px; padding: 8px; }
  body.mobile #qty { display: block !important; max-height: 180px; overflow-y: auto; font-size: 12px; margin: 0 0 8px; padding: 8px; }
  body.mobile #qty .tbl { font-size: 11px; }
  body.mobile #qty .tbl th, body.mobile #qty .tbl td { padding: 3px 4px; }
  #stage { display: flex; gap: 12px; align-items: flex-start; justify-content: center; width: 100%; }
  #stage #room { flex: 0 1 800px; min-width: 0; margin: 0; }
  #info { position: absolute !important; top: 50% !important; left: 50% !important; transform: translate(-50%, -50%) !important;
          width: min(400px, 92%) !important; max-height: calc(100% - 16px) !important; overflow: auto !important; display: none !important;
          z-index: 70; background: rgba(16, 24, 46, .98) !important; border-radius: 18px; margin: 0; box-shadow: 0 24px 70px rgba(0,0,0,.65); }
  #info.show { display: block !important; }
  #info #iClose { display: block !important; position: absolute; top: 10px; inset-inline-end: 10px; z-index: 5; width: 46px; height: 46px;
                  padding: 0; border-radius: 50%; font-size: 20px; background: rgba(255,90,60,.92); color: #fff; border: none; }
  #info .i-head { padding-inline-end: 66px !important; }
  #iBack { position: absolute; inset: 0; background: rgba(5,8,18,.62); z-index: 65; display: none; }
  #iBack.show { display: block; }
  .tox-banner { background: #4a1212; border: 1px solid #ff5a4a; color: #ffd1c6; border-radius: 10px; padding: 8px; margin: 6px 0; font-size: 13px; line-height: 1.7; }
  body.mobile { display: flex; flex-direction: column; }
  body.mobile #top { order: 1; }
  body.mobile #expBar { order: 2; }
  body.mobile #stage { order: 3; }
  body.mobile #tools { order: 4; }
  body.mobile #qty { order: 5; }
  body.mobile #log { order: 6; }
  body.mobile #hint { order: 7; }
  body.mobile #stage { flex-direction: column; align-items: stretch; flex: none; }
  body.mobile { padding-bottom: 14px; }
  body.mobile #mobBtn { display: none !important; }
  body.mobile #dock { position: static !important; transform: none !important; order: 4; margin: 0 0 8px; max-height: none; border-radius: 14px; z-index: auto; }
  body.mobile #tools { order: 5; }
  body.mobile #qty { order: 6; }
  body.mobile #log { order: 7; }
  body.mobile #hint { order: 8; }
  body.mobile #chips { max-height: 230px; overflow-y: auto; flex: none; }
  body.mobile #stage #room { flex: none; }

  /* ===== v20: تصميم جديد للوحة المعلومات ===== */
  #info { padding: 0 !important; }
  #info .i-head { flex-direction: column; align-items: flex-start; gap: 0; margin: 0; padding: 14px 16px 12px;
                  background: linear-gradient(135deg, rgba(70,100,185,.35), rgba(20,30,60,0));
                  border-bottom: 1px solid rgba(120,150,220,.18); }
  #info #iName { display: flex; flex-direction: column; align-items: flex-start; gap: 7px; }
  #info .i-ar { font-size: 22px; font-weight: 800; color: #fff; line-height: 1.25; }
  #info .i-f { direction: ltr; font-size: 13px; font-weight: 700; color: #ffd38a; padding: 2px 11px; border-radius: 999px;
               background: rgba(255,211,138,.12); border: 1px solid rgba(255,211,138,.3); }
  #info .i-top { position: relative; height: 150px; margin: 0; display: flex; align-items: center; justify-content: center;
                 background: radial-gradient(circle at 50% 45%, rgba(90,120,200,.32), rgba(10,16,34,.95) 75%); }
  #info #iAvatar { width: 116px; height: 116px; position: relative; z-index: 2; flex-shrink: 0;
                   filter: drop-shadow(0 6px 10px rgba(0,0,0,.45)); }
  #info #iPhoto { position: absolute; inset: 0; min-height: 0; display: none; }
  #info.has-photo #iPhoto { display: block; }
  #info #iPhoto img { width: 100%; height: 100%; max-height: none; object-fit: cover; border-radius: 0; }
  #info.has-photo #iAvatar { position: absolute; width: 62px; height: 62px; bottom: 10px; inset-inline-start: 10px;
                             background: rgba(12,18,38,.85); border: 2px solid rgba(255,255,255,.4); border-radius: 14px; }
  #info #iBody { padding: 14px 14px 4px; font-size: 14px; line-height: 1.7; }
  #info .i-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 10px; }
  #info .i-stat { background: rgba(255,255,255,.05); border: 1px solid rgba(120,150,220,.16); border-radius: 12px; padding: 8px 10px; }
  #info .i-stat small { display: block; font-size: 11.5px; color: #8c97b5; margin-bottom: 3px; }
  #info .i-stat b { font-size: 14px; font-weight: 700; color: #eef2ff; }
  #info .i-tags { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
  #info .i-tag { font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 999px;
                 background: rgba(255,90,60,.14); border: 1px solid rgba(255,90,60,.4); color: #ffc9bd; }
  #info #iBody .warn { margin-top: 0; font-size: 13px; }
  #info .i-empty { color: #9aa6c7; font-size: 13.5px; text-align: center; padding: 18px 6px; }
  #info #iWiki { margin: 0; padding: 4px 14px 12px; font-size: 12.5px; line-height: 1.9; color: #aeb9d6; }
  #info #iWiki:empty { display: none; }
  #info #iWiki:not(:empty)::before { content: '📖 من ويكيبيديا'; display: block; margin-bottom: 4px;
                                     font-size: 11.5px; font-weight: 700; color: #8c97b5; }
  #info #iAdd { width: calc(100% - 28px); margin: 0 14px 14px; padding: 11px; font-size: 14px; border-radius: 12px; }
  /* ===== تصميم أبيض: المختبر في النص والمواد شريط تحت ===== */
  :root { --ink: #111318; --line: #e7e7ea; --ac: #ff5a1f; --soft: #f5f5f6; }
  html body { background: #fff !important; color: var(--ink) !important; }
  .head { display: none; }
  html body :is(#top,#tools,#dock,#mbar,#setPanel,#info,#hhelp,#modalCard,.card,#expBar,#qty,#log,#nav) { background: #fff !important; color: var(--ink) !important; border: 1px solid var(--line) !important; border-radius: 18px; box-shadow: 0 8px 28px rgba(17,19,24,.08) !important; }
  html body :is(#top,#tools,#setPanel,#info,#hhelp,#modalCard,.card,#expBar,#qty,#log,#dock) :is(span,label,div,b,small,h3,td,th,li,summary,a) { color: var(--ink) !important; }
  html body :is(.btn,.tab,.chip), html body #hpal :is(.hchip,.hnav) { background: var(--soft) !important; color: var(--ink) !important; border: 1px solid var(--line) !important; border-radius: 999px; box-shadow: none; text-decoration: none; transition: transform .15s, background .2s; }
  html body :is(.btn,.tab,.chip):hover { transform: translateY(-2px); background: #ffe9e0 !important; }
  html body :is(.btn.on,.btn.tg.on,.tab.on,.chip.on,#badge) { background: var(--ac) !important; border-color: var(--ac) !important; color: #fff !important; }
  html body :is(.btn.on,.tab.on,.chip.on,#badge) :is(b,small,span) { color: #fff !important; }
  html body #info :is(.i-head,.i-stat,.warn,.i-tag,.i-top,.tox-banner), html body #hhelp .g { background: var(--soft) !important; border-color: var(--line) !important; }
  html body :is(#search,select,input[type=number]) { background: var(--soft) !important; color: var(--ink) !important; border: 1px solid var(--line) !important; border-radius: 999px; }
  html body input[type=range] { background: var(--ac) !important; }
  html body #safeTrack { background: var(--line); } html body #safeFill { background: #16a34a !important; }
  html body :is(.hov) { outline: 3px solid var(--ac) !important; }
  html body .chip i.hz { background: var(--ac); }
  #nav { display: flex; align-items: center; gap: 4px; padding: 6px 14px; position: relative; z-index: 50; }
  #nav .brand { font-size: 18px; margin-inline-end: 22px; }
  #nav button { background: none; border: 0; color: var(--ink); font-family: inherit; font-size: 14px; font-weight: 600; padding: 8px 14px; border-radius: 999px; cursor: pointer; }
  #nav button:hover { background: var(--soft); }
  #nav .cta { margin-inline-start: auto; background: #16a34a; color: #fff; }
  #nav .dd { position: relative; }
  #nav .dd > div { display: none; position: absolute; top: 112%; right: 0; min-width: 200px; background: #fff; border: 1px solid var(--line); border-radius: 14px; padding: 6px; box-shadow: 0 18px 44px rgba(0,0,0,.14); }
  #nav .dd.open > div { display: grid; animation: drop .2s ease; }
  #setPanel { display: none; position: absolute; top: 66px; left: 14px; width: min(400px,92vw); max-height: 80vh; overflow: auto; z-index: 75; padding: 16px; }
  #setPanel.show { display: block; animation: drop .25s ease; }
  #setPanel h3 { font-size: 13px; margin: 14px 0 6px; opacity: .6; }
  #setPanel .line { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between; padding: 7px 0; border-bottom: 1px solid var(--line); font-size: 14px; }
  #setPanel input[type=checkbox] { width: 20px; height: 20px; accent-color: var(--ac); }
  body #setPanel #gLab, body #setPanel #cntLab { display: flex !important; }
  body.mobile #setPanel #safeBtn { display: inline-block !important; }
  html body.no-hint.no-hint #hint, html body.no-log.no-log #log, html body.no-qty.no-qty #qty { display: none !important; }
  .overlay { align-items: flex-start; padding-top: 40px; overflow: auto; }
  body.mobile #nav { order: 0; margin-bottom: 6px; flex-wrap: wrap; }
  html:has(body:not(.mobile)) { height: 100%; overflow: hidden; }
  body:not(.mobile) { height: 100vh; max-width: none; padding: 10px 12px; display: grid; gap: 10px; grid-template-columns: minmax(0,1fr); grid-template-rows: auto minmax(0,1fr) auto; grid-template-areas: "nav" "stage" "dock"; }
  body:not(.mobile) #nav { grid-area: nav; }
  body:not(.mobile) #stage { grid-area: stage; min-height: 0; margin: 0; gap: 10px; }
  body:not(.mobile) #stage #room { flex: 0 0 auto; max-width: none; border: 1px solid var(--line); border-radius: 24px; box-shadow: none; }
  #side { display: contents; }
  body:not(.mobile) #top { position: fixed; top: 86px; left: 50%; transform: translateX(-50%); width: max-content; max-width: 80vw; margin: 0; padding: 6px 12px; z-index: 30; border-radius: 999px; }
  body:not(.mobile) #tools { position: fixed; left: 24px; top: 140px; width: 138px; display: flex; flex-direction: column; gap: 6px; padding: 8px; margin: 0; z-index: 25; max-height: calc(100vh - 300px); overflow: auto; }
  body:not(.mobile) #tools .grp { display: flex; flex-direction: column; align-items: stretch; gap: 5px; }
  body:not(.mobile) #tools .lab { display: none; }
  body:not(.mobile) #tools .btn { font-size: 12.5px; padding: 6px; }
  body:not(.mobile) #tools #safeBox { min-width: 0; }
  body:not(.mobile) #dock { grid-area: dock; margin: 0; padding: 8px 12px; min-width: 0; }
  body:not(.mobile) #tabs { flex-wrap: nowrap; overflow-x: auto; margin-bottom: 6px; }
  body:not(.mobile) .tab { white-space: nowrap; flex-shrink: 0; }
  body:not(.mobile) #search { width: 220px; flex-shrink: 0; }
  body:not(.mobile) #chips { display: flex; overflow-x: auto; max-height: none; gap: 8px; padding: 4px 2px 6px; }
  body:not(.mobile) #chips .chip { flex: 0 0 76px; height: 62px; border-radius: 16px; }
  body:not(.mobile) #log { position: fixed; right: 80px; bottom: 156px; width: 300px; max-height: 90px; height: auto; margin: 0; z-index: 20; }
  body:not(.mobile) :is(#expBar,#qty) { position: fixed; right: 80px; top: 140px; width: 280px; max-height: 40vh; overflow: auto; margin: 0; z-index: 22; }
  body:not(.mobile) #hint { display: none; }
  body.handon:not(.mobile) { grid-template-rows: auto minmax(0,1fr); grid-template-areas: "nav" "stage"; }
  body.handon #log { display: none; }
  body.handon * { animation: none !important; }
  @keyframes drop { from { opacity: 0; translate: 0 -10px; } }
  body:not(.mobile):not(.handon) #nav { animation: drop .5s ease; }
  body:not(.mobile):not(.handon) #dock { animation: drop .6s ease reverse both; animation: up .6s ease; }
  @keyframes up { from { opacity: 0; translate: 0 40px; } }

/* ===== الهوية الموحّدة + تخطيط اللابتوب بدون تداخل ===== */
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&display=swap');
:root { --ink:#12202b; --line:#d8e1e5; --ac:#0b7285; --soft:#f1f5f6; }
html body, html body button, html body input { font-family: Tajawal, Tahoma, sans-serif; }
html body :is(.btn,.tab,.chip):hover { background:#dcf0f3 !important; }
html body :is(.btn.on,.tab.on,.chip.on):hover { background:var(--ac) !important; }
html body :is(#top,#tools,#dock,#log,#qty,#expBar) { box-shadow:0 2px 10px rgba(18,32,43,.07) !important; }
@media (min-width:700px) {
 html body:not(.mobile):not(.handon) { grid-template-columns:150px minmax(0,1fr) 270px; grid-template-rows:auto auto minmax(0,1fr) auto; grid-template-areas:"nav nav nav" "top top top" "tools stage side" "dock dock dock"; }
 html body:not(.mobile):not(.handon) #top { grid-area:top; position:static; transform:none; width:auto; max-width:none; border-radius:14px; }
 html body:not(.mobile):not(.handon) #tools { grid-area:tools; position:static; width:auto; max-height:none; min-height:0; overflow:auto; }
 html body:not(.mobile):not(.handon) #side { grid-area:side; display:flex; flex-direction:column; gap:8px; min-height:0; overflow:auto; }
 html body:not(.mobile):not(.handon) :is(#expBar,#qty,#log) { position:static; width:auto; flex:none; margin:0; max-height:none; }
 html body:not(.mobile):not(.handon) #log { max-height:150px; }
}
@media (min-width:700px) and (max-width:1050px) {
 html body:not(.mobile):not(.handon) { grid-template-columns:118px minmax(0,1fr) 210px; }
}
#hud { position:absolute; top:46px; left:10px; z-index:5; width:178px; padding:8px 10px; border-radius:12px; background:rgba(255,255,255,.92); border:1px solid var(--line); font-size:12px; pointer-events:none; direction:rtl; color:#12202b; }
#hud .bar { height:7px; border-radius:4px; background:linear-gradient(90deg,#d9480f,#e9ecef 50%,#1c7ed6); position:relative; margin:4px 0 6px; }
#hud .bar i { position:absolute; top:-3px; width:4px; height:13px; background:#12202b; border-radius:2px; transform:translateX(50%); }
#hud .lv { font-weight:700; border-radius:6px; padding:2px 8px; color:#fff; display:inline-block; }
#hud .row { display:flex; align-items:center; gap:5px; margin-top:4px; }
html body:not(.mobile) #side #hud { position:static; width:auto; flex:none; pointer-events:auto; }
html body.handon #hud { display:none; }
body.mobile #hud { width:132px; font-size:10.5px; top:6px; left:6px; }
</style>
</head>
<body>
<div class="head"><div class="title">🧪 مختبر التفاعلات</div></div>
<div id="top" class="panel">
  <button class="btn" id="pause">⏸ إيقاف</button>
  <button class="btn" id="safeBtn">📘 احتياطات السلامة</button>
  <button class="btn" id="toolsBtn">🛠 أدوات</button>
  <button class="btn" id="clear">🗑 امسح الكل</button>
  <label class="slider">🌡 الحرارة <input type="range" id="temp" min="-100" max="100" step="5" value="25"> <span id="tval">25°C</span></label>
  <label class="slider" id="cntLab">عدد الوحدات <input type="number" id="cnt" min="1" max="160" value="1"></label>
  <label class="slider" id="gLab">⬇ الجاذبية <input type="range" id="g" min="0" max="2" step="0.05" value="1"></label>
  <span id="badge"></span>
  <span id="count"></span>
</div>
<div id="tools" class="panel">
  <div class="grp"><span class="lab">🛡 وقاية:</span>
    <button class="btn tg" id="pGog">🥽 نظارات</button><button class="btn tg" id="pGlv">🧤 قفازات</button>
    <button class="btn tg" id="pCoat">🥼 معطف</button><button class="btn tg" id="pVent">🌬 شفّاط</button></div>
  <div class="grp"><div id="safeBox"><span id="safeTxt">السلامة 100%</span><div id="safeTrack"><div id="safeFill"></div></div></div></div>
  <div class="grp"><button class="btn" id="bExt">🧯 طفاية</button><button class="btn" id="bShower">🚿 غسيل طوارئ</button></div>
  <div class="grp"><button class="btn on" id="bExp">🎯 التجارب</button>
    <button class="btn" id="bMode">🎨 الوضع الكرتوني</button></div>
</div>
<div id="expBar" class="panel">
  <div class="eb-head"><b id="ebTitle"></b><span id="ebTime"></span><button class="btn" id="ebFold">▾</button></div>
  <div id="ebGoal"></div><div id="ebSteps"></div>
</div>

<div id="room"><canvas id="cv"></canvas></div>
<div id="hint">👆 اضغط في المختبر لإضافة العنصر · 👁 كليك يمين (أو ضغطة مطولة على الجوال) للمعلومات · ✋ اسحب قطرة لتحريكها · 🔗 اسحب مادة فوق أخرى لدمجهما · 💧 الماء يتمطط ويهتز لما يتحرك · ℹ️ صفات المادة تطلع أول مرة بس · 🌡 الموجب يسخّن ويسرّع التفاعلات، والسالب يبرّد ويبطّئها</div>

<button class="btn on" id="mobBtn">➕ اختر مادة</button>
<div id="dock" class="panel">
  <div id="tabs"><input id="search" placeholder="ابحث بالاسم العربي أو الرمز…"></div>
  <div id="chips"></div>
</div>

<div id="log" class="panel"></div>
<div id="qty" class="panel"><div class="q-head">⚖️ الكميات في المختبر <span class="q-note">(كل وحدة = 1 مول، والكتلة = المول × الكتلة المولية)</span></div><div id="qBody"></div></div>


<div id="info" class="panel">
  <div class="i-head"><span id="iName"></span><button class="btn" id="iClose">✕</button></div>
  <div class="i-top"><canvas id="iAvatar" width="120" height="120"></canvas><div id="iPhoto"></div></div>
  <div id="iBody"></div>
  <div id="iWiki"></div>
  <button class="btn on" id="iAdd">➕ ضيفه للمختبر</button>
</div>

<div id="modal" class="overlay" style="display:none"><div id="modalCard" class="panel"></div></div>

<div id="safe" class="overlay">
  <div class="card panel">
    <div class="s-title">⚠️ تنبيه السلامة قبل ما تبدأ</div>
    <div class="s-text">
      هذا المختبر افتراضي للتعلّم، لكن المواد الحقيقية خطرة.<br>
      لا تجرب أي تفاعل في البيت أو المدرسة بدون مشرف.<br>
      ابعد عن النار والحرارة العالية، ولا تلمس أي مادة بيدك.<br>
      الزئبق، والغازات السامة، والصوديوم مع الماء، من أخطر المواد.<br>
      كليك يمين على أي مادة يطلع لك تحذيرها وحالتها في الطبيعة.<br>
      <b>لازم ناخذ احتياطاتنا دائماً.</b>
    </div>
    <button class="btn on" id="safeOk">فهمت، ندخل المختبر</button>
  </div>
</div>

<script>
const DOCK = __DOCK__;
const INFO = __INFO__;
const IS_MOBILE = matchMedia('(pointer: coarse)').matches || innerWidth < 700;
const MS = IS_MOBILE ? 2.0 : 2.4;   // مقياس حجم العناصر (v20: أكبر)
if (IS_MOBILE) document.body.classList.add('mobile');
const RULES = __RULES__;
const COLOR = __COLORS__;
const PHYS = __PHYS__;
const STATE_AR = __STATES__;

// ---------- الثوابت (وحدات: بكسل، ثانية) ----------
const H = IS_MOBILE ? 440 : 560, FLOOR_H = 26;
const FLOOR = H - FLOOR_H;
const GRAV = 900;
const BOX = 14 * MS;              // نصف ضلع المكعب
const LR = 10 * MS;                     // نصف قطر جزيء الماء
const GR = 14 * MS;                     // نصف قطر جزيء الغاز
const SPH_H = 22 * MS, SPH_REST = 6, SPH_K = 900, SPH_VISC = 3;
const MAX_UNITS = 160, MAX_V = 2200;
const MIN_SPEED_GAS = 55;         // حد التصادم القوي للغازات
const HOT_T = 0.3;                // من هذي الحرارة فصاعداً تشتغل التفاعلات اللي تحتاج حرارة
const MIN_SPEED = 90;             // أقل سرعة تصادم يصير فيها التفاعل
const NEAR = 80;
let SUB = IS_MOBILE ? 2 : 4, frameEma = 16, lastCount = '';   // الجوال: خطوتين فيزياء بالفريم بدل ٤
const GAS_MAX = 80;
const GAS_REACH = 40;             // مسافة امتزاج الغازات: الغازات القريبة تقدر تتفاعل

let W = IS_MOBILE ? 400 : 800, G = 1, paused = false, parts = [], current = "H";
let drag = null, pressed = null, flashes = [], temp = 0, heatOn = false, dropN = 1;
const PAIRSET = new Set();
for (const r of RULES) { PAIRSET.add(r.A + '|' + r.B); PAIRSET.add(r.B + '|' + r.A); }

const $ = id => document.getElementById(id);
const roomEl = $('room');
const logEl = $('log'), countEl = $('count'), badge = $('badge');

// ---------- ألوان ----------
function rgbArr(hex) { const n = parseInt(hex.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
function hexA(hex, a) { const [r, g, b] = rgbArr(hex); return `rgba(${r},${g},${b},${a})`; }
function mix(hex, other, t) {
  const A = rgbArr(hex), B = rgbArr(other);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(',')})`;
}
function textOn(hex) { const [r, g, b] = rgbArr(hex); return (0.299 * r + 0.587 * g + 0.114 * b) > 140 ? '#0b1020' : '#ffffff'; }
const lerp = (a, b, t) => a + (b - a) * t;

// ---------- إنشاء الأجسام ----------
const rad = p => p.kind === 'box' ? BOX : (p.kind === 'liq' ? LR : GR);
const inv = p => (p === drag || p.hd || p.dead) ? 0 : 1 / p.ph.m;
const clampX = x => Math.max(BOX, Math.min(W - BOX, x));
const clampY = y => Math.max(BOX, Math.min(FLOOR - BOX, y));

function mk(s, x, y, vx = 0, vy = 0) {
  return {s, x, y, vx, vy, ph: PHYS[s], kind: PHYS[s].kind, dead: false, rho: 0, pr: 0, fx: 0, fy: 0};
}
// ينزل dropN وحدة من العنصر، مرتبة بشبكة حول المؤشر
function addUnit(s, x, y) {
  const room = MAX_UNITS - parts.length;
  if (room <= 0) {
    logEl.insertAdjacentHTML('afterbegin', '<div style="color:#ffb74d">⚠ المختبر ممتلئ (' + MAX_UNITS + ' وحدة). امسح شي أو اضغط 🗑 امسح الكل</div>');
    return false;
  }
  const n = Math.min(dropN, room);
  noteAdded(s, n);
  spawnRing(x, y, '#14b8a6');
  if (n < dropN) logEl.insertAdjacentHTML('afterbegin', '<div style="color:#ffb74d">⚠ نزلت ' + n + ' بس، المختبر ما يكفي للباقي</div>');
  const kind = PHYS[s].kind;
  const sp = kind === 'box' ? 2 * BOX + 4 : Math.round(13 * MS);
  const cols = Math.ceil(Math.sqrt(n));
  for (let k = 0; k < n; k++) {
    const gx = (k % cols) - (cols - 1) / 2, gy = Math.floor(k / cols);
    const px = clampX(x + gx * sp), py = clampY(y - gy * sp);
    parts.push(mk(s, px, py, kind === 'gas' ? (Math.random() - .5) * 30 : 0, 0));
  }
  return true;
}

// سرعة التفاعلات حسب الحرارة: الحرارة تسرّعها، والبرودة توقفها تقريباً
function tempRate() {
  if (temp >= 0) return 1 + 8 * temp;
  return Math.max(0.02, 1 + temp);
}

// ---------- الفيزياء ----------
function integrate(dt) {
  for (const p of parts) {
    if (p.dead || p === drag || p.hd || p.kind === 'fire') continue;
    if (!isFinite(p.x + p.y + p.vx + p.vy)) { p.dead = true; continue; }
    const ph = p.ph;
    if (p.kind === 'gas') {
      p.vy -= ph.up * G * dt;
      const kick = 600 * Math.max(0.15, 1 + temp) * dt;   // حركة الغاز العشوائية، تزيد مع الحرارة
      p.vx += (Math.random() - .5) * kick;
      p.vy += (Math.random() - .5) * kick;
    } else {
      p.vy += GRAV * G * dt;
    }
    const thrown = p.thr > 0; if (thrown) p.thr -= dt;
    const k = Math.pow(thrown ? Math.max(ph.d, 0.996) : ph.d, dt * 60);
    p.vx *= k; p.vy *= k;
    const sp = Math.hypot(p.vx, p.vy);
    if (sp > MAX_V) { p.vx *= MAX_V / sp; p.vy *= MAX_V / sp; }
    if (p.kind === 'gas' && !thrown && sp > GAS_MAX) {              // بعد الرمي: تبطّأ تدريجياً مو توقف فجأة
      const f = Math.max(GAS_MAX / sp, Math.pow(0.93, dt * 60)); p.vx *= f; p.vy *= f;
    }
    p.x += p.vx * dt; p.y += p.vy * dt;
  }
}

function sph(dt) {
  const liq = parts.filter(p => !p.dead && p.kind === 'liq');
  const h2 = SPH_H * SPH_H;
  for (const p of liq) { p.rho = 0; p.fx = 0; p.fy = 0; }
  for (let i = 0; i < liq.length; i++) for (let j = i + 1; j < liq.length; j++) {
    const a = liq[i], b = liq[j], dx = b.x - a.x, dy = b.y - a.y, r2 = dx * dx + dy * dy;
    if (r2 < h2) { const w = 1 - r2 / h2, w3 = w * w * w; a.rho += w3; b.rho += w3; }
  }
  for (const p of liq) p.pr = Math.max(0, p.rho - SPH_REST);
  for (let i = 0; i < liq.length; i++) for (let j = i + 1; j < liq.length; j++) {
    const a = liq[i], b = liq[j], dx = b.x - a.x, dy = b.y - a.y, r2 = dx * dx + dy * dy;
    if (r2 >= h2) continue;
    const r = Math.sqrt(r2) + 1e-6, q = 1 - r / SPH_H, nx = dx / r, ny = dy / r;
    const pf = SPH_K * (a.pr + b.pr) * q;
    a.fx -= pf * nx; a.fy -= pf * ny; b.fx += pf * nx; b.fy += pf * ny;
    const vv = SPH_VISC * q;
    a.fx += vv * (b.vx - a.vx); a.fy += vv * (b.vy - a.vy);
    b.fx += vv * (a.vx - b.vx); b.fy += vv * (a.vy - b.vy);
  }
  for (const p of liq) {
    if (p === drag || p.hd) continue;
    p.vx += p.fx * dt; p.vy += p.fy * dt;
  }
}

function wallFix(p, dt) {
  const r = rad(p), ph = p.ph;
  if (p.x < r) { p.x = r; if (p.vx < 0) p.vx = -p.vx * ph.e; }
  if (p.x > W - r) { p.x = W - r; if (p.vx > 0) p.vx = -p.vx * ph.e; }
  if (p.y < r) { p.y = r; if (p.vy < 0) p.vy = -p.vy * ph.e; }
  if (p.y > FLOOR - r) {
    p.y = FLOOR - r;
    if (p.vy > 0) p.vy = -p.vy * ph.e;
    if (Math.abs(p.vy) < 8) p.vy = 0;
    p.vx *= Math.pow(p.thr > 0 ? Math.max(ph.fr, 0.995) : ph.fr, dt * 60);
  }
}

function resolve(a, b, nx, ny, ov, mu, e) {
  const ia = inv(a), ib = inv(b), t = ia + ib;
  if (t === 0) return;
  a.x -= nx * ov * ia / t; a.y -= ny * ov * ia / t;
  b.x += nx * ov * ib / t; b.y += ny * ov * ib / t;
  const rel = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny;
  if (rel >= 0) return;
  const jn = -(1 + e) * rel / t;
  a.vx -= jn * ia * nx; a.vy -= jn * ia * ny;
  b.vx += jn * ib * nx; b.vy += jn * ib * ny;
  const tx = -ny, ty = nx;
  const vt = (b.vx - a.vx) * tx + (b.vy - a.vy) * ty;
  let jt = -vt / t;
  const lim = mu * jn;
  if (jt > lim) jt = lim; else if (jt < -lim) jt = -lim;
  a.vx -= jt * ia * tx; a.vy -= jt * ia * ty;
  b.vx += jt * ib * tx; b.vy += jt * ib * ty;
}

function circleBox(b, c) {
  const cx = Math.max(b.x - BOX, Math.min(c.x, b.x + BOX));
  const cy = Math.max(b.y - BOX, Math.min(c.y, b.y + BOX));
  const dx = c.x - cx, dy = c.y - cy, d2 = dx * dx + dy * dy, r = rad(c);
  if (d2 >= r * r) return;
  let nx, ny, ov;
  if (d2 > 1e-9) { const d = Math.sqrt(d2); nx = dx / d; ny = dy / d; ov = r - d; }
  else {
    const ex = BOX - Math.abs(c.x - b.x), ey = BOX - Math.abs(c.y - b.y);
    if (ex < ey) { nx = c.x >= b.x ? 1 : -1; ny = 0; ov = ex + r; }
    else { nx = 0; ny = c.y >= b.y ? 1 : -1; ov = ey + r; }
  }
  resolve(b, c, nx, ny, ov, c.ph.mu, (b.ph.e + c.ph.e) / 2);
}

function collide(dt) {
  const list = parts.filter(p => !p.dead);
  for (const p of list) wallFix(p, dt);
  const boxes = list.filter(p => p.kind === 'box');
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], b = boxes[j];
    const dx = b.x - a.x, dy = b.y - a.y, ox = 2 * BOX - Math.abs(dx), oy = 2 * BOX - Math.abs(dy);
    if (ox <= 0 || oy <= 0) continue;
    let nx = 0, ny = 0, ov;
    if (ox < oy) { nx = dx < 0 ? -1 : 1; ov = ox; } else { ny = dy < 0 ? -1 : 1; ov = oy; }
    resolve(a, b, nx, ny, ov, Math.min(a.ph.mu, b.ph.mu), (a.ph.e + b.ph.e) / 2);
  }
  for (const c of list) {
    if (c.kind === 'box') continue;
    for (const b of boxes) circleBox(b, c);
  }
  // الدوائر (الغازات والماء) تصطدم ببعض وترتد
  const circles = list.filter(p => p.kind !== 'box');
  for (let i = 0; i < circles.length; i++) for (let j = i + 1; j < circles.length; j++) {
    const a = circles[i], b = circles[j];
    const dx = b.x - a.x, dy = b.y - a.y, R = rad(a) + rad(b), d2 = dx * dx + dy * dy;
    if (d2 >= R * R) continue;
    const d = Math.sqrt(d2);
    const nx = d > 1e-6 ? dx / d : 1, ny = d > 1e-6 ? dy / d : 0;
    resolve(a, b, nx, ny, R - d, Math.min(a.ph.mu, b.ph.mu), (a.ph.e + b.ph.e) / 2);
  }
}

function boxDist(bx, c) {
  const cx = Math.max(bx.x - BOX, Math.min(c.x, bx.x + BOX));
  const cy = Math.max(bx.y - BOX, Math.min(c.y, bx.y + BOX));
  return Math.hypot(c.x - cx, c.y - cy);
}
function touching(a, b) {
  const m = 3;
  if (a.kind === 'gas' && b.kind === 'gas') return Math.hypot(b.x - a.x, b.y - a.y) <= Math.max(GAS_REACH, rad(a) + rad(b) + 8);   // الغازات تتباعد بالتصادم لمسافة نصفي القطرين، فلازم المدى يغطيها وإلا ما تتفاعل أبداً
  if (a.kind === 'box' && b.kind === 'box') return Math.abs(b.x - a.x) <= 2 * BOX + m && Math.abs(b.y - a.y) <= 2 * BOX + m;
  if (a.kind === 'box') return boxDist(a, b) <= rad(b) + m;
  if (b.kind === 'box') return boxDist(b, a) <= rad(a) + m;
  return Math.hypot(b.x - a.x, b.y - a.y) <= rad(a) + rad(b) + m;
}

let _rsz = -1; const REACT_SP = new Set();
function scanContacts(all) {
  if (PAIRSET.size !== _rsz) { _rsz = PAIRSET.size; REACT_SP.clear(); for (const k of PAIRSET) for (const x of k.split('|')) REACT_SP.add(x); }
  const list = all.filter(p => REACT_SP.has(p.s));
  const pairs = [];
  for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
    const a = list[i], b = list[j];
    if (!PAIRSET.has(a.s + '|' + b.s)) continue;
    if (touching(a, b)) pairs.push([a, b]);
  }
  return pairs;
}

function physics(dt) {
  integrate(dt);
  sph(dt);
  collide(dt);
  collide(dt);
  phaseChanges(dt);
  const pairs = scanContacts(parts.filter(p => !p.dead));
  for (const [a, b] of pairs) {
    if (a.dead || b.dead) continue;
    const sp = Math.hypot(b.vx - a.vx, b.vy - a.vy);
    const bothGas = a.kind === 'gas' && b.kind === 'gas';
    // احتمال التفاعل عند كل تلامس: التصادم القوي يتفاعل فوراً، والباقي يعتمد على الحرارة
    const bothSolid = a.kind === 'box' && b.kind === 'box';
    const base = sp >= (bothGas ? MIN_SPEED_GAS : MIN_SPEED) ? 1 : bothGas ? 0.05 : bothSolid ? 0.01 : 0.008;
    const chance = Math.min(1, base * tempRate());
    if (heatOn) { a.redT = 0.35; b.redT = 0.35; }   // المتفاعلين يصيرون أحمر عند التسخين
    if (Math.random() < chance) tryReact(a, b, temp >= HOT_T);
  }
  parts = parts.filter(p => !p.dead);
}

// ---------- تغيّر الحالة: الماء يتبخر ويتجمد، والثلج يذوب، والبخار يتكثف ----------
const FIRE_R = 55;                       // مدى حرارة النار
const phaseLast = {};
function phaseNote(key, html) {
  const now = performance.now();
  if (!phaseLast[key] || now - phaseLast[key] > 1500) {
    logEl.insertAdjacentHTML('afterbegin', html);
    phaseLast[key] = now;
  }
}
function turnInto(p, newS) {
  p.s = newS;
  p.ph = PHYS[newS];
  p.kind = PHYS[newS].kind;
  p.redT = 0;
  p.wob = 0;
}
function phaseChangesOld(dt) {
  const fires = parts.filter(p => !p.dead && p.kind === 'fire');
  const hot = temp >= HOT_T, cold = temp <= -HOT_T;
  for (const p of parts) {
    if (p.dead || p.kind === 'fire') continue;
    let nearFire = false;
    for (const f of fires) {
      if (Math.hypot(f.x - p.x, f.y - p.y) < FIRE_R) { nearFire = true; break; }
    }
    if (p.s === 'H2O') {
      if ((nearFire || hot) && Math.random() < (nearFire ? 1.5 : 0.5) * dt) {
        turnInto(p, 'H2O(g)');
        phaseNote('evap', nearFire
          ? '<div>🔥 <b>الماء تبخّر</b> بسبب النار</div>'
          : '<div>💨 <b>الماء تبخّر</b> بسبب الحرارة</div>');
      } else if (cold && Math.random() < 0.6 * dt) {
        turnInto(p, 'H2O(s)');
        phaseNote('freeze', '<div>🧊 <b>الماء تجمّد</b> وصار ثلج</div>');
      }
    } else if (p.s === 'H2O(s)') {
      if (nearFire && Math.random() < 2 * dt) {
        turnInto(p, 'H2O');
        phaseNote('melt', '<div>💧 <b>الثلج ذاب</b> بسبب النار</div>');
      } else if (hot && Math.random() < 0.6 * dt) {
        turnInto(p, 'H2O');
        phaseNote('melt', '<div>💧 <b>الثلج ذاب</b> بسبب الحرارة</div>');
      }
    } else if (p.s === 'H2O(g)') {
      if (!nearFire && ((cold && Math.random() < 0.8 * dt) || (temp < 0 && Math.random() < 0.3 * dt))) {
        turnInto(p, 'H2O');
        phaseNote('cond', '<div>💧 <b>البخار تكثّف</b> ورجع ماء</div>');
      }
    }
  }
}

function drawFire(p, now) {
  for (let k = 0; k < 3; k++) {
    const flick = Math.sin(now / 90 + k * 2 + p.x) * 3 + Math.sin(now / 53 + k) * 2;
    const h = 26 - k * 7 + flick, w = 10 - k * 3;
    ctx.beginPath();
    ctx.ellipse(p.x, p.y - h / 2 + 4, w, h / 2, 0, 0, Math.PI * 2);
    ctx.fillStyle = k === 0 ? 'rgba(255,90,20,0.85)' : k === 1 ? 'rgba(255,190,40,0.9)' : 'rgba(255,250,200,0.95)';
    ctx.fill();
  }
  ctx.fillStyle = '#5a3a1a';
  rr(p.x - 12, p.y + 2, 24, 4, 2); ctx.fill();
}

// ---------- التفاعل ----------
function tryReact(a, b, heated) {
  for (const r of RULES) {
    const pair = (a.s === r.A && b.s === r.B) || (a.s === r.B && b.s === r.A);
    if (!pair) continue;
    if (r.burn && !heated) continue;                       // هذا التفاعل يحتاج حرارة عالية
    const need = {};
    need[r.A] = (need[r.A] || 0) + r.ca;
    need[r.B] = (need[r.B] || 0) + r.cb;

    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    // لو باقي المواد المطلوبة (مثل H2 الثانية) مو قريبة، نوسّع البحث: الغازات تتناثر بسرعة وما تجتمع كلها بنفس اللحظة
    let chosen = [], ok = false;
    for (const R of [NEAR, NEAR * 2.6]) {
      const near = parts.filter(q => !q.dead && Math.hypot(q.x - mx, q.y - my) < R)
                        .sort((p, q) => Math.hypot(p.x - mx, p.y - my) - Math.hypot(q.x - mx, q.y - my));
      chosen = []; ok = true;
      for (const s in need) {
        const picks = near.filter(q => q.s === s && !chosen.includes(q)).slice(0, need[s]);
        if (picks.length < need[s]) { ok = false; break; }
        chosen.push(...picks);
      }
      if (ok) break;
    }
    if (!ok) continue;

    // قبل ما نستهلك المواد، نتأكد إن فيه مكان للنواتج، وإلا المواد تختفي بدون ناتج
    const outN = r.prods.reduce((t, [, n]) => t + n, 0);
    const liveN = parts.reduce((t, q) => t + (q.dead ? 0 : 1), 0);
    if (liveN - chosen.length + outN > MAX_UNITS) continue;

    chosen.forEach(q => { q.dead = true; });
    const bvx = (a.vx + b.vx) / 2, bvy = (a.vy + b.vy) / 2;
    r.prods.forEach(([p, n]) => {
      for (let k = 0; k < n; k++) {
        const ang = (k / Math.max(1, n)) * Math.PI * 2 + Math.random() * 0.5;
        const off = k ? 2 * BOX : 0;
        const x = clampX(mx + Math.cos(ang) * off);
        const y = Math.min(FLOOR - BOX, my + Math.sin(ang) * off);
        parts.push(mk(p, x, y, bvx * 0.5, bvy * 0.5));
      }
    });
    flashes.push({x: mx, y: my, t: 0});

    const fmt = (n, s) => n > 1 ? n + ' ' + s : s;
    const lhs = Object.entries(need).map(([s, n]) => fmt(n, s)).join(' + ');
    const rhs = r.prods.map(([p, n]) => fmt(n, p)).join(' + ');
    observe(r, need, mx, my);
    return true;
  }
  return false;
}

function contactMerge(p) {
  for (const q of parts) {
    if (q === p || q.dead) continue;
    if (!PAIRSET.has(p.s + '|' + q.s)) continue;
    if (touching(p, q) && tryReact(p, q, temp >= HOT_T)) { if (p.dead) drag = null; return; }
  }
}

// ---------- الرسم ثنائي الأبعاد ----------
const cv = $('cv'), mainCtx = cv.getContext('2d');
let ctx = mainCtx;
const DR = 12 * MS;                             // نصف قطر رسم قطرة الماء

function rr(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

function drawBench() {
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#18223d'); bg.addColorStop(1, '#0c1226');
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = 'rgba(120,150,220,0.07)'; ctx.lineWidth = 1;
  for (let x = 0; x <= W; x += 40) { ctx.beginPath(); ctx.moveTo(x + .5, 0); ctx.lineTo(x + .5, FLOOR); ctx.stroke(); }
  for (let y = 0; y <= FLOOR; y += 40) { ctx.beginPath(); ctx.moveTo(0, y + .5); ctx.lineTo(W, y + .5); ctx.stroke(); }
  const tb = ctx.createLinearGradient(0, FLOOR, 0, H);
  tb.addColorStop(0, '#3d4a6b'); tb.addColorStop(1, '#1a2134');
  ctx.fillStyle = tb; ctx.fillRect(0, FLOOR, W, FLOOR_H);
  ctx.fillStyle = 'rgba(160,190,255,0.5)'; ctx.fillRect(0, FLOOR, W, 1.5);
}

// لون الجسم: أحمر إذا سخن، وإلا لون المادة
function bodyColor(p) {
  return (heatOn && p.redT > 0) ? '#ff5a3c' : (COLOR[p.s] || '#cccccc');
}

// يحسب كم تتشوه المادة من السرعة والصدمات (يعطي إحساس الماء المطاطي)
function updateWobble() {
  for (const p of parts) {
    if (p.dead || p.kind !== 'liq') continue;
    const pvx = p.pvx ?? p.vx, pvy = p.pvy ?? p.vy;
    const hit = Math.hypot(p.vx - pvx, p.vy - pvy);
    p.wob = Math.min(1, (p.wob || 0) * 0.9 + hit / 120);
    p.pvx = p.vx; p.pvy = p.vy;
  }
}


// ---------- رسم كل مادة بشكلها الحقيقي (كرتوني): سبيكة، سلك، بلورات، غاز، قطرة... ----------
const INK = '#141a2e';
const CATOF = {};
for (const g of DOCK) if (g.k !== 'basic' && g.k !== 'compound') for (const s of g.items) CATOF[s] = g.k;
// شكل ولون كل عنصر كما هو بالواقع. الأشكال: b سبيكة، k مكعب معدن، n حجر معدني، r صخر، c بلورات،
// w سلك ملفوف، d قطرة سائل، g غاز، p مسحوق، a مادة مشعّة تتوهج
const FORMS = {};
`H:g:dff3ff He:g:fff0b3 Li:n:d9dde3 Be:n:aeb7b8 B:c:3b3b44 C:r:2b2b30 N:g:bfe3ff O:g:a8dcff F:g:e6ee9a Ne:g:ff8a4d
Na:n:cfd5de Mg:n:d5dae0 Al:n:d7dbe0 Si:c:6c7a8c P:r:c0392b S:c:f2d230 Cl:g:b6e04a Ar:g:c9a8ff
K:n:d3d7de Ca:n:e4e0d4 Sc:n:c9cdd3 Ti:r:9ea6b2 V:r:a2aab6 Cr:r:c5ccd6 Mn:r:a9919f Fe:r:7b838f Co:r:7f8fb0 Ni:n:bfc7cf
Cu:n:d9803f Zn:r:a9b8c8 Ga:d:cfd8e2 Ge:c:8e9aa6 As:c:8b8f96 Se:r:a33b3b Br:d:a8321f Kr:g:d9d2ff
Rb:n:d6d9de Sr:n:d9d4b8 Y:n:c6cad0 Zr:n:bfc5cc Nb:r:9aa3b0 Mo:r:a6adb8 Tc:a:7fe3a5 Ru:n:aab0ba Rh:n:cfd6de Pd:n:cdd3da
Ag:n:dfe3e8 Cd:n:aab4c4 In:n:b9c0cc Sn:n:c8ccd2 Sb:c:9aa5b8 Te:c:7b8794 I:c:5a3d7a Xe:g:b9a6ff
Cs:n:e8d28a Ba:n:c8ccd0 La:n:bfc4cb Ce:n:b7bcc4 Pr:n:c3d4a8 Nd:n:c6bfd9 Pm:a:7fe3a5 Sm:n:c8cdd2 Eu:n:d0d4da Gd:n:cfd3d9
Tb:n:c9cdd3 Dy:n:c5c9cf Ho:n:cbc7c0 Er:n:d7b9c0 Tm:n:c3c8cd Yb:n:c9cdd3 Lu:n:c3c8cf
Hf:r:a3aab5 Ta:r:7f8a9a W:r:6b7280 Re:r:8d94a0 Os:n:7f94a8 Ir:n:c6cdd6 Pt:n:e1e6ee Au:n:ffc21a Hg:d:cfd6de Tl:n:a7afba
Pb:r:6e7889 Bi:c:d9a3c9 Po:a:7fe3a5 At:a:7fe3a5 Rn:g:8dffb0 Fr:a:7fe3a5 Ra:a:a8ffd0 Ac:a:7fe3a5 Th:a:6ee08a U:a:6ee08a
Pa:a:7fe3a5 Np:a:7fe3a5 Pu:a:7fe3a5 Am:a:7fe3a5 Cm:a:7fe3a5 Bk:a:7fe3a5 Cf:a:7fe3a5 Es:a:7fe3a5 Fm:a:7fe3a5 Md:a:7fe3a5
No:a:7fe3a5 Lr:a:7fe3a5 Rf:a:7fe3a5 Db:a:7fe3a5 Sg:a:7fe3a5 Bh:a:7fe3a5 Hs:a:7fe3a5 Mt:a:7fe3a5 Ds:a:7fe3a5 Rg:a:7fe3a5
Cn:a:7fe3a5 Nh:a:7fe3a5 Fl:a:7fe3a5 Mc:a:7fe3a5 Lv:a:7fe3a5 Ts:a:7fe3a5 Og:a:7fe3a5`
  .split(/\s+/).forEach(t => { const [s, f, c] = t.split(':'); FORMS[s] = [f, '#' + c]; });
// مركبات معروفة بشكلها الحقيقي
const SPECIAL = {
  H2O: ['d', '#2a9df4'], 'H2O(s)': ['k', '#bfe9ff'], 'H2O(g)': ['g', '#f2fbff'],
  NaCl: ['k', '#f5f7fa'], KCl: ['k', '#f0f2f5'], Fe2O3: ['r', '#b7410e'], FeO: ['r', '#3b3b3b'],
  CaCO3: ['r', '#e8e2d0'], CuSO4: ['c', '#2e86de'], SiO2: ['c', '#e9e4d0'], FeSO4: ['c', '#8bc34a'],
  CaO: ['p', '#f2f0e8'], MgO: ['p', '#f5f5f5'], Al2O3: ['p', '#f4f4f4'], ZnO: ['p', '#f8f8f8'], CuO: ['p', '#2a2a2e'],
  NaHCO3: ['p', '#f7f7f7'], Na2CO3: ['p', '#f1f1f1'], 'Ca(OH)2': ['p', '#f6f6f6'], C6H12O6: ['p', '#fafafa'],
  AgCl: ['p', '#f3f3f3'], BaSO4: ['p', '#f5f5f5'], PbI2: ['p', '#ffd800'], CO2: ['g', '#e4eaf0'],
};
const CAT_FORM = { alkali: ['k', '#d3d7de'], alkaline: ['k', '#dcd8c8'], transition: ['b', '#aab4c2'], post: ['b', '#b8bfc9'],
  metalloid: ['c', '#8e9aa6'], nonmetal: ['r', '#8c8c94'], halogen: ['g', '#c8e07a'], noble: ['g', '#d9d2ff'],
  lanthanide: ['b', '#c8ccd2'], actinide: ['a', '#6ee08a'] };
function hsh(s) { let h = 7; for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) >>> 0; return h; }
function rndOf(s) { let h = hsh(s); return () => { h = (h * 1664525 + 1013904223) >>> 0; return h / 4294967296; }; }
function formOf(s) {
  if (SPECIAL[s]) return SPECIAL[s];
  if (FORMS[s]) return FORMS[s];
  const m = /^([A-Z][a-z]?)2$/.exec(s);                          // جزيء عنصر (Cl2, O2): نفس شكل العنصر
  if (m && FORMS[m[1]]) return FORMS[m[1]];
  const st = PHYS[s].st, c = COLOR[s] || '#cccccc';
  return st === 'l' ? ['d', c] : st === 'g' ? ['g', c] : ['c', c];
}
const L = (c, t) => mix(c, '#ffffff', t), D = (c, t) => mix(c, '#000000', t);
function poly(pts, fill, noStroke) {
  ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath();
  ctx.fillStyle = fill; ctx.fill(); if (!noStroke) ctx.stroke();
}
function sparkle(x, y, r) {
  ctx.beginPath();
  ctx.moveTo(x, y - r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.quadraticCurveTo(x, y, x, y + r);
  ctx.quadraticCurveTo(x, y, x - r, y); ctx.quadraticCurveTo(x, y, x, y - r);
  ctx.fillStyle = '#ffffff'; ctx.fill();
}
function vgrad(c, y0, y1, a = 0.3, b = 0.35) {
  const g = ctx.createLinearGradient(0, y0, 0, y1);
  g.addColorStop(0, L(c, a)); g.addColorStop(0.5, c); g.addColorStop(1, D(c, b)); return g;
}

function formBar(c) {                                             // سبيكة (مثل سبيكة الذهب)
  poly([[-8, -9], [8, -9], [12, -2], [-12, -2]], L(c, 0.55));
  poly([[-12, -2], [12, -2], [14, 9], [-14, 9]], vgrad(c, -2, 9, 0.2, 0.38));
  ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 1.1;      // ختم على وجه السبيكة
  rr(-8.5, 0.5, 17, 6.5, 2); ctx.stroke();
  ctx.lineWidth = 1.6; ctx.strokeStyle = 'rgba(255,255,255,0.8)';
  ctx.beginPath(); ctx.moveTo(-5, -6.5); ctx.lineTo(-1, -6.5); ctx.moveTo(-10.5, 0.2); ctx.lineTo(-7, 0.2); ctx.stroke();
  ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
}
function formBlock(c) {                                           // مكعب معدن
  poly([[-10, -4], [6, -4], [12, -10], [-4, -10]], L(c, 0.55));
  poly([[-10, -4], [6, -4], [6, 10], [-10, 10]], vgrad(c, -4, 10, 0.2, 0.25));
  poly([[6, -4], [12, -10], [12, 4], [6, 10]], D(c, 0.3));
  ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 1.4;
  ctx.beginPath(); ctx.moveTo(-8, -1.5); ctx.lineTo(-3, -1.5); ctx.stroke();
  ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
}
function lumpPath(rnd, n, rough) {
  const pts = [];
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2 + (rough ? rnd() * 0.3 : 0), r = 9.5 + rnd() * 3.5;
    pts.push([Math.cos(a) * r * 1.1, Math.sin(a) * r * 0.9 + 1]);
  }
  return pts;
}
function formNugget(c, rnd) {                                     // حجر معدني طبيعي (مثل حجر الذهب)
  const n = 11, pts = [];
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2 + rnd() * 0.25, r = 8.5 + rnd() * 4.5;
    pts.push([Math.cos(a) * r * 1.12, Math.sin(a) * r * 0.88 + 1.5]);
  }
  const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], m0 = mid(pts[n - 1], pts[0]);
  const trace = () => {
    ctx.beginPath(); ctx.moveTo(m0[0], m0[1]);
    for (let i = 0; i < n; i++) { const m = mid(pts[i], pts[(i + 1) % n]); ctx.quadraticCurveTo(pts[i][0], pts[i][1], m[0], m[1]); }
    ctx.closePath();
  };
  trace();
  const g = ctx.createRadialGradient(-4.5, -5, 1, 0, 1, 15);
  g.addColorStop(0, L(c, 0.7)); g.addColorStop(0.4, c); g.addColorStop(1, D(c, 0.45));
  ctx.fillStyle = g; ctx.fill(); ctx.stroke();
  ctx.save(); trace(); ctx.clip();                                // شقوق وتجاعيد داخل الحجر
  ctx.strokeStyle = 'rgba(0,0,0,0.28)'; ctx.lineWidth = 0.9;
  for (let k = 0; k < 4; k++) {
    const x = -8 + rnd() * 16, y = -6 + rnd() * 14;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + 3 + rnd() * 3, y + 1 - rnd() * 3, x + 5 + rnd() * 3, y + 3); ctx.stroke();
  }
  ctx.restore();
  ctx.fillStyle = 'rgba(255,255,255,0.7)';
  ctx.beginPath(); ctx.ellipse(-5, -5.5, 3.2, 1.5, -0.55, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.arc(4.5, -1, 1, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
}
function formRock(c, rnd) {                                       // صخرة بوجوه
  const pts = lumpPath(rnd, 7, true);
  poly(pts, vgrad(c, -12, 12, 0.35, 0.4));
  ctx.strokeStyle = 'rgba(0,0,0,0.3)'; ctx.lineWidth = 0.9;
  ctx.beginPath(); [0, 2, 4].forEach(i => { ctx.moveTo(0, 1); ctx.lineTo(pts[i][0], pts[i][1]); }); ctx.stroke();
  poly([pts[5], pts[6], pts[0], [0, 1]], 'rgba(255,255,255,0.22)', true);
  ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
}
function crystal(bx, by, ang, len, w, c) {
  ctx.save(); ctx.translate(bx, by); ctx.rotate(ang);
  const g = ctx.createLinearGradient(-w, 0, w, 0);
  g.addColorStop(0, L(c, 0.4)); g.addColorStop(0.55, c); g.addColorStop(1, D(c, 0.35));
  poly([[-w, 0], [-w, -len * 0.72], [0, -len], [w, -len * 0.72], [w, 0]], g);
  ctx.strokeStyle = 'rgba(255,255,255,0.45)'; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.moveTo(-w * 0.45, -2); ctx.lineTo(-w * 0.45, -len * 0.7); ctx.moveTo(0, -len); ctx.lineTo(0, -len * 0.72); ctx.stroke();
  ctx.restore(); ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
}
function formCrystals(c) {                                        // بلورات
  crystal(-6, 10, -0.55, 14, 4, c); crystal(6.5, 10, 0.5, 13, 4, c); crystal(0, 10, 0, 20, 6.5, c);
}
function formCoil(c) {                                            // سلك ملفوف
  ctx.lineCap = 'round';
  for (let i = 0; i < 4; i++) {
    const y = -6 + i * 4.6;
    ctx.beginPath(); ctx.ellipse(0, y, 11, 4.2, 0, 0, Math.PI * 2);
    ctx.strokeStyle = INK; ctx.lineWidth = 4.2; ctx.stroke();
    ctx.strokeStyle = c; ctx.lineWidth = 2.8; ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 0.9;
    ctx.beginPath(); ctx.ellipse(0, y - 0.6, 9.5, 3, 0, Math.PI * 1.1, Math.PI * 1.6); ctx.stroke();
  }
  ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
}
function formDrop(c) {                                            // قطرة سائل
  ctx.beginPath();
  ctx.moveTo(0, -13); ctx.bezierCurveTo(3, -8, 11, -3, 11, 3.5); ctx.bezierCurveTo(11, 9, 6, 12, 0, 12);
  ctx.bezierCurveTo(-6, 12, -11, 9, -11, 3.5); ctx.bezierCurveTo(-11, -3, -3, -8, 0, -13); ctx.closePath();
  ctx.fillStyle = vgrad(c, -13, 12, 0.55, 0.45); ctx.fill(); ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,0.65)'; ctx.beginPath(); ctx.ellipse(-5.5, 3, 1.8, 3.6, 0.3, 0, Math.PI * 2); ctx.fill();
}
function formGas(c, noble) {                                      // غاز: سحابة
  const puffs = [[-6.5, 3, 6.3], [0, -3, 8], [6.5, 3, 6.3], [0, 5.5, 7]];
  if (noble) {
    const g = ctx.createRadialGradient(0, 0, 4, 0, 0, 17);
    g.addColorStop(0, hexA(c, 0.55)); g.addColorStop(1, hexA(c, 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 17, 0, Math.PI * 2); ctx.fill();
  }
  ctx.beginPath(); puffs.forEach(([x, y, r]) => { ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, Math.PI * 2); });
  ctx.lineWidth = 3; ctx.stroke(); ctx.fillStyle = c; ctx.fill();
  ctx.lineWidth = 1.4;
  ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.beginPath(); ctx.ellipse(-3.5, -6, 3.2, 1.6, -0.4, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgba(0,0,0,0.12)';
  ctx.beginPath(); ctx.ellipse(1, 9, 8, 2.2, 0, 0, Math.PI * 2); ctx.fill();
}
function formPowder(c, rnd) {                                     // كومة مسحوق
  ctx.beginPath(); ctx.moveTo(-13, 10); ctx.bezierCurveTo(-9, 2, -5, -7, 0, -7);
  ctx.bezierCurveTo(5, -7, 9, 2, 13, 10); ctx.closePath();
  ctx.fillStyle = vgrad(c, -7, 10, 0.3, 0.3); ctx.fill(); ctx.stroke();
  for (let i = 0; i < 26; i++) {
    const x = -10 + rnd() * 20, y = -5 + rnd() * 14;
    if (y < -6 + Math.abs(x) * 0.95 + 1) continue;
    ctx.fillStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.18)' : 'rgba(255,255,255,0.65)';
    ctx.beginPath(); ctx.arc(x, y, 0.7, 0, Math.PI * 2); ctx.fill();
  }
}
function formBeaker(c) {                                          // كأس مختبر فيه سائل
  rr(-9, -11, 18, 22, 3); ctx.fillStyle = 'rgba(210,235,255,0.28)'; ctx.fill();
  ctx.save(); rr(-9, -11, 18, 22, 3); ctx.clip();
  ctx.fillStyle = vgrad(c, -6, 11, 0.25, 0.3); ctx.fillRect(-9, -6, 18, 17);
  ctx.fillStyle = L(c, 0.6); ctx.beginPath(); ctx.ellipse(0, -6, 9, 1.6, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  rr(-9, -11, 18, 22, 3); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-11, -11); ctx.lineTo(11, -11); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.moveTo(-6.5, -3); ctx.lineTo(-6.5, 8); ctx.stroke();
  ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
}
function formGlow(c, rnd) {                                       // مادة مشعّة تتوهج
  const g = ctx.createRadialGradient(0, 0, 3, 0, 0, 17);
  g.addColorStop(0, hexA(c, 0.7)); g.addColorStop(1, hexA(c, 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 17, 0, Math.PI * 2); ctx.fill();
  formRock('#46525e', rnd);
  ctx.fillStyle = c;
  [[-5, -3, 2.2], [4, 3, 2.6], [-1, 6, 1.6], [6, -5, 1.5]].forEach(([x, y, r]) => { ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); });
}

// يرسم المادة بشكلها الواقعي، ويتمطط مع الحركة
function drawForm(p, size, cx, cy, rx, ry, isGas) {
  const [form, c] = formOf(p.s), rnd = rndOf(p.s);
  if (heatOn && p.redT > 0) {                                     // لما تسخن توهّج أحمر
    const g = ctx.createRadialGradient(cx, cy, size * 0.3, cx, cy, size * 1.6);
    g.addColorStop(0, 'rgba(255,90,60,0.75)'); g.addColorStop(1, 'rgba(255,90,60,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, size * 1.6, 0, Math.PI * 2); ctx.fill();
  }
  ctx.save();
  ctx.translate(cx, cy); ctx.scale(rx / 14 * 1.12, ry / 14 * 1.12);
  ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
  if (form !== 'g' && form !== 'a' && form !== 'd') {             // ظل تحت الأجسام الصلبة
    ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.beginPath(); ctx.ellipse(0, 11, 11, 2.4, 0, 0, Math.PI * 2); ctx.fill();
  }
  if (form === 'b') formBar(c);
  else if (form === 'k') formBlock(c);
  else if (form === 'n') formNugget(c, rnd);
  else if (form === 'r') formRock(c, rnd);
  else if (form === 'c') formCrystals(c);
  else if (form === 'w') formCoil(c);
  else if (form === 'd') formDrop(c);
  else if (form === 'g') { ctx.globalAlpha = 0.92; formGas(c, CATOF[p.s] === 'noble' || p.s === 'Ne'); }
  else if (form === 'p') formPowder(c, rnd);
  else if (form === 'l') formBeaker(c);
  else if (form === 'a') formGlow(c, rnd);
  ctx.restore();
}

// الرسم الكرتوني: المادة بشكلها الحقيقي، عيون تنظر باتجاه الحركة، والرمز مكتوب عليها
function drawCartoon(p, now) {
  const base = bodyColor(p);
  const isBox = p.kind === 'box', isGas = p.kind === 'gas';
  const size = isBox ? BOX : (isGas ? GR : DR);
  const sp = Math.hypot(p.vx, p.vy);
  const squish = Math.min(0.28, sp / 900 + (p.wob || 0) * 0.3);
  const jig = Math.sin(now / 180 + p.x * 0.07) * 0.035;
  const rx = size * (1 + squish + jig), ry = size * (1 - squish * 0.6 - jig);
  const cx = p.x, cy = p.y + (isGas ? Math.sin(now / 400 + p.x * 0.05) * 1.5 : 0);
  const ang = sp > 5 ? Math.atan2(p.vy, p.vx) : 0;

  if (!isGas && p.kind !== 'liq') drawForm(p, size, cx, cy, rx, ry, isGas);
  else {                                         // الغاز والسوائل: نفس شكل v17
  // الجسم
  ctx.save();
  ctx.translate(cx, cy);
  if (!isBox) ctx.rotate(ang);
  ctx.beginPath();
  if (isBox) rr(-rx, -ry, 2 * rx, 2 * ry, 7);
  else ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
  const g = ctx.createLinearGradient(0, -ry, 0, ry);
  if (p.s === 'Hg') {
    g.addColorStop(0, '#ffffff'); g.addColorStop(0.4, '#b8c2cc'); g.addColorStop(1, '#4a5260');
  } else if (isGas) {
    g.addColorStop(0, hexA(base, 0.55)); g.addColorStop(1, hexA(base, 0.9));
  } else {
    g.addColorStop(0, '#e6f5ff'); g.addColorStop(0.45, base); g.addColorStop(1, mix(base, '#000000', 0.35));
  }
  ctx.shadowColor = 'rgba(0,0,0,0.3)'; ctx.shadowBlur = 6; ctx.shadowOffsetY = 3;
  ctx.fillStyle = g; ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
  ctx.lineWidth = 2; ctx.strokeStyle = '#141a2e'; ctx.stroke();
  ctx.beginPath(); ctx.ellipse(-rx * 0.35, -ry * 0.45, rx * 0.22, ry * 0.13, 0, 0, Math.PI * 2);
  ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.fill();
  ctx.restore();

  }

  // العيون (تنظر باتجاه الحركة)
  const er = Math.max(2, size * 0.17), ey = cy - ry * 0.2;
  const k = sp || 1, px = (p.vx / k) * er * 0.4, py = (p.vy / k) * er * 0.4;
  for (const side of [-1, 1]) {
    const ex = cx + side * rx * 0.3;
    ctx.beginPath(); ctx.arc(ex, ey, er, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff'; ctx.fill();
    ctx.lineWidth = 1; ctx.strokeStyle = '#141a2e'; ctx.stroke();
    ctx.beginPath(); ctx.arc(ex + px, ey + py, er * 0.5, 0, Math.PI * 2);
    ctx.fillStyle = '#141a2e'; ctx.fill();
  }

  // اسم المادة
  ctx.fillStyle = textOn(base);
  ctx.font = `bold ${isBox ? Math.round((p.s.length > 3 ? 8 : 10) * MS) : Math.max(7, Math.round(size * 0.6))}px "Segoe UI", Arial`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  if (!isGas && p.kind !== 'liq') {             // الرمز أبيض بحدود غامقة عشان يبان على الحجر
    ctx.lineWidth = 3; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(10,15,30,0.92)';
    ctx.strokeText(p.s, cx, cy + ry * 0.55);
    ctx.fillStyle = '#ffffff';
  }
  ctx.fillText(p.s, cx, cy + ry * 0.55);
}

// الماء: القطرات تتصل ببعض عند التلامس
function drawWater(now) {
  const liq = parts.filter(p => !p.dead && p.kind === 'liq');
  for (let i = 0; i < liq.length; i++) for (let j = i + 1; j < liq.length; j++) {
    const a = liq[i], b = liq[j];
    if (Math.hypot(b.x - a.x, b.y - a.y) > 2 * DR * 1.2) continue;
    ctx.strokeStyle = bodyColor(a);
    ctx.lineWidth = DR * 1.5;
    ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
  }
  for (const p of liq) drawCartoon(p, now);
}

// صورة كرتونية صغيرة للمادة داخل نافذة المعلومات
function drawAvatar(s) {
  const av = $('iAvatar'), g = av.getContext('2d');
  g.clearRect(0, 0, av.width, av.height);
  const prev = ctx;
  ctx = g;
  g.setTransform(2.4 / MS, 0, 0, 2.4 / MS, 60, 62);
  drawCartoon({ s, kind: PHYS[s].kind, x: 0, y: 0, vx: 0, vy: 0, wob: 0, redT: 0 }, 0);
  g.setTransform(1, 0, 0, 1, 0, 0);
  ctx = prev;
}

function draw(now) {
  drawBench();
  if (temp !== 0) {                 // المختبر كله يتلوّن: أحمر للحرارة، أزرق للبرودة
    const pulse = temp > 0 ? 0.03 * Math.sin(now / 300) : 0;
    ctx.fillStyle = temp > 0
      ? `rgba(255,40,20,${0.05 + 0.25 * temp + pulse})`
      : `rgba(40,120,255,${0.05 + 0.25 * -temp})`;
    ctx.fillRect(0, 0, W, H);
  }
  drawWater(now);
  for (const p of parts) if (p.kind === 'fire') drawFire(p, now);
  for (const p of parts) if (p.kind === 'gas' || p.kind === 'box') drawCartoon(p, now);
  for (const f of flashes) {
    ctx.beginPath(); ctx.arc(f.x, f.y, 10 + f.t * 40, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(255,170,60,${1 - f.t})`; ctx.lineWidth = 3; ctx.stroke();
  }
  for (const q of parts) if (q.hd && !q.dead) { ctx.beginPath(); ctx.arc(q.x, q.y, rad(q) + 6, 0, Math.PI * 2); ctx.strokeStyle = q.hc || '#4cff8a'; ctx.lineWidth = 3; ctx.setLineDash([4, 4]); ctx.stroke(); ctx.setLineDash([]); }
  if (drag && !drag.dead) {
    ctx.beginPath(); ctx.arc(drag.x, drag.y, rad(drag) + 6, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.setLineDash([4, 4]); ctx.lineWidth = 1.5; ctx.stroke(); ctx.setLineDash([]);
  }
}

// ---------- الإدخال ----------
function cvXY(e) {
  const r = cv.getBoundingClientRect();
  return {x: (e.clientX - r.left) * (cv.width / r.width), y: (e.clientY - r.top) * (cv.height / r.height)};
}
function pick(x, y) {
  for (let i = parts.length - 1; i >= 0; i--) {
    const p = parts[i];
    if (p.dead) continue;
    if (p.kind === 'box') { if (Math.abs(x - p.x) <= BOX && Math.abs(y - p.y) <= BOX) return p; }
    else if (Math.hypot(x - p.x, y - p.y) <= rad(p) + 4) return p;
  }
  return null;
}
let longTimer = null;
cv.addEventListener('pointerdown', e => {
  if (e.button !== 0) return;
  hideInfo();
  const {x, y} = cvXY(e);
  const p = pick(x, y);
  pressed = {x: e.clientX, y: e.clientY, p};
  if (p) {
    drag = p; p.vx = 0; p.vy = 0; handleTouch(p);
    longTimer = setTimeout(() => { if (drag === p) { drag = null; pressed = null; showInfo(p.s); } }, 500);
  }
});
window.addEventListener('pointermove', e => {
  if (pressed && Math.hypot(e.clientX - pressed.x, e.clientY - pressed.y) > 10) clearTimeout(longTimer);
  if (!drag || drag.dead) return;
  const {x, y} = cvXY(e);
  const r = rad(drag);
  const nx = Math.max(r, Math.min(W - r, x)), ny = Math.max(r, Math.min(FLOOR - r, y));
  drag.vx = (nx - drag.x) * 60; drag.vy = (ny - drag.y) * 60;
  drag.x = nx; drag.y = ny;
  contactMerge(drag);
});
window.addEventListener('pointerup', e => {
  clearTimeout(longTimer);
  if (pressed && Math.hypot(e.clientX - pressed.x, e.clientY - pressed.y) < 5) {
    if (pressed.p) { if (!pressed.p.dead) { selectEl(pressed.p.s); } }
    else {
      const {x, y} = cvXY(e);
      addUnit(current, clampX(x), clampY(y));
      maybeInfo(current);
    }
  }
  if (drag && !drag.dead) { drag.vx *= 0.3; drag.vy *= 0.3; }
  drag = null; pressed = null;
});
window.addEventListener('pointercancel', () => { clearTimeout(longTimer); drag = null; pressed = null; });

// ---------- نافذة المعلومات (كليك يمين) ----------
let infoToken = 0;
async function showInfo(s) {
  const d = INFO[s] || { ar: s, f: s, st: '', cat: '', warn: '' };
  const token = ++infoToken;
  $('info').classList.remove('has-photo');
  $('iName').innerHTML = '<span class="i-ar">' + d.ar + '</span><span class="i-f">' + d.f + '</span>';
  $('iBody').innerHTML =
    '<div class="i-grid">' +
      '<div class="i-stat"><small>🧪 الحالة في الطبيعة</small><b>' + (d.st || '—') + '</b></div>' +
      '<div class="i-stat"><small>📂 التصنيف</small><b>' + (d.cat || '—') + '</b></div>' +
    '</div>' + hazTags(s) +
    (SETS.tox.has(s) ? '<div class="tox-banner">☣ مادة سامة: لا تستنشقها ولا تلمسها. اشتغل معها تحت الشفّاط وبالقفازات والنظارات.</div>' : '') +
    (d.warn ? '<div class="warn">⚠️ ' + d.warn + '</div>' : '');
  $('iAdd').onclick = () => { selectEl(s); hideInfo(); };
  $('iPhoto').innerHTML = '';
  $('iWiki').textContent = '';
  drawAvatar(s);
  $('info').classList.add('show'); $('iBack').classList.add('show'); $('info').scrollTop = 0;

  // صورة حقيقية ومعلومات من ويكيبيديا (عربي، وإذا ما لقى نحاول إنجليزي)
  const tries = [[d.ar, 'ar'], [d.en, 'en']].filter(([t]) => t);
  let photo = null, text = '';
  for (const [title, lang] of tries) {
    try {
      const r = await fetch(`https://${lang}.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(title)}`);
      if (!r.ok) continue;
      const j = await r.json();
      if (!text) text = j.extract || '';
      if (j.thumbnail && !photo) photo = j.thumbnail.source;
      if (photo) break;
    } catch (err) { /* نجرب الاسم الثاني */ }
  }
  if (token !== infoToken) return;
  if (photo) { $('iPhoto').innerHTML = `<img src="${photo}" alt="${d.ar}">`; $('info').classList.add('has-photo'); }
  let t = text;
  if (t.length > 360) {                       // نقص عند نهاية جملة، مو في نص الكلمة
    const cut = t.slice(0, 360), i = cut.lastIndexOf('. ');
    t = i > 120 ? cut.slice(0, i + 1) : cut.replace(/\s+\S*$/, '') + '…';
  }
  $('iWiki').textContent = t;
}
function hideInfo() { $('info').classList.remove('show'); $('iBack').classList.remove('show'); const hh = $('hhelp'); if (hh) hh.classList.remove('show'); }

// أول مرة تختار/تضيف مادة تطلع صفاتها تلقائياً، وبعدها لا (تقدر تطلعها وقت ما تبي بالضغطة المطولة)
const seenInfo = new Set();
// أول مرة تضيف مادة: تطلع المعلومات بجنب المختبر. المرة الثانية: تختفي والمختبر يرجع لحجمه
const infoSeen = new Set();
function maybeInfo(s) {
  if (typeof HAND !== 'undefined' && HAND.on) return;     // مع اليد: المعلومات بالقرصة المطولة بس
  if (infoSeen.has(s)) return;
  infoSeen.add(s);
  showInfo(s);
}
$('iClose').onclick = hideInfo;
document.addEventListener('keydown', e => { if (e.key === 'Escape') { hideInfo(); $('safe').classList.add('hidden'); } });
cv.addEventListener('contextmenu', e => {
  e.preventDefault();
  const {x, y} = cvXY(e);
  const p = pick(x, y);
  if (p) showInfo(p.s);
});

// ---------- تنبيه السلامة ----------
$('safeOk').onclick = () => $('safe').classList.add('hidden');
$('safeBtn').onclick = () => $('safe').classList.remove('hidden');

// ---------- قائمة المواد على الجوال: تطلع من تحت وتسكر بالزر ----------
function toggleDock(open) {
  $('dock').classList.toggle('open', open);
  $('mobBtn').textContent = open ? '✕ إغلاق' : '➕ اختر مادة';
}
$('mobBtn').onclick = () => toggleDock(!$('dock').classList.contains('open'));

// ---------- القائمة السفلية ----------
let activeGroup = 0, chipEls = [];
function selectEl(s) {
  current = s;
  badge.textContent = 'العنصر: ' + s;
  for (const c of chipEls) if (c.dataset.s) c.classList.toggle('on', c.dataset.s === s);
}
function buildChips() {
  const box = $('chips');
  box.innerHTML = '';
  chipEls = [];
  const q = $('search').value.trim().toLowerCase();
  for (const s of DOCK[activeGroup].items) {
    const d = INFO[s] || { ar: s, st: '' };
    if (q && !(s.toLowerCase().includes(q) || d.ar.includes(q))) continue;
    const c = document.createElement('button');
    c.className = 'chip';
    const hz = !!d.hz;
    c.innerHTML = '<b></b><small></small>';
    c.firstChild.textContent = s; c.lastChild.textContent = d.ar || s;
    if (hz) { const dot = document.createElement('i'); dot.className = 'hz'; dot.title = 'مادة خطرة'; c.appendChild(dot); }
    c.dataset.s = s;
    c.title = d.ar + ' · ' + d.st;
    c.style.background = COLOR[s] || '#dddddd';
    c.style.color = textOn(COLOR[s] || '#dddddd');
    c.onclick = () => { selectEl(s); if (IS_MOBILE) toggleDock(false); };
    c.oncontextmenu = e => { e.preventDefault(); showInfo(s); };
    if (s === current) c.classList.add('on');
    box.appendChild(c);
    chipEls.push(c);
  }
}
function buildTabs() {
  const tabs = $('tabs');
  DOCK.forEach((g, i) => {
    const t = document.createElement('button');
    t.className = 'tab' + (i === activeGroup ? ' on' : '');
    t.textContent = g.name;
    t.onclick = () => {
      activeGroup = i;
      [...tabs.querySelectorAll('.tab')].forEach((x, j) => x.classList.toggle('on', j === i));
      buildChips();
    };
    tabs.insertBefore(t, $('search'));
  });
}
buildTabs();
$('search').oninput = buildChips;
buildChips();

// ---------- الأزرار ----------
$('pause').onclick = () => {
  paused = !paused;
  $('pause').textContent = paused ? '▶ تشغيل' : '⏸ إيقاف';
};
$('clear').onclick = () => { parts = []; flashes = []; drag = null; logEl.innerHTML = ''; };
$('temp').oninput = () => {
  temp = parseInt($('temp').value, 10) / 100;
  heatOn = temp > 0;
  $('tval').textContent = $('temp').value;
};
$('g').oninput = () => { G = parseFloat($('g').value); };
$('cnt').oninput = () => {
  dropN = Math.max(1, Math.min(MAX_UNITS, parseInt($('cnt').value, 10) || 1));
};

cv.width = W; cv.height = H;

// على الجوال: نحسب حجم المختبر من المساحة الباقية، عشان زر "اختر مادة" ما يغطي الأرضية
// حتى لو شريط الأدوات فوق صار أطول (مثلاً لما تتغير الحرارة أو يطول اسم العنصر)
// ارتفاع الشاشة الحقيقية للجوال (من الصفحة الأم)، وارتفاع الإطار يتبع محتواه عشان كل شي يبان والصفحة تنزل طبيعي
function viewH() {
  try { if (window.parent && window.parent !== window) return window.parent.innerHeight; } catch (e) { /* ما نقدر نقرأها */ }
  return Math.min(screen.height || 800, 900) * 0.85;
}
function fitFrame() {                                    // للجوال والكمبيوتر: الإطار يتبع ارتفاع المحتوى، فما ينقص شي تحت
  try {
    const fe = window.frameElement;
    if (!fe || window.parent === window) return;
    if (!IS_MOBILE) { const vh = Math.max(560, window.parent.innerHeight - 75) + 'px'; if (fe.style.height !== vh) { fe.style.height = vh; dispatchEvent(new Event('resize')); } return; }
    const bb = document.body.getBoundingClientRect(), h = Math.ceil(bb.height + Math.max(0, bb.top)) + 16;
    if (h > 300 && Math.abs(fe.offsetHeight - h) > 3) { fe.style.height = h + 'px'; fe.setAttribute('height', h); }
  } catch (e) { /* نكمل بالارتفاع الافتراضي */ }
}
function fitRoom() {
  if (!IS_MOBILE) return;
  const cs = getComputedStyle(document.body), st = $('stage') || roomEl;
  const padX = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight);
  const hp = 0;                                         // القائمة صارت جوّا الشريط العلوي، تنحسب بموضع المختبر
  const stTop = st.getBoundingClientRect().top + (window.scrollY || 0);
  const avail = viewH() - 70 - stTop - hp - 10;          // 70 = شريط ستريملت فوق
  const wFull = innerWidth - padX;
  const w = avail > 200 ? Math.min(wFull, avail * W / H) : wFull;
  roomEl.style.width = Math.floor(w) + 'px';
  roomEl.style.marginInline = 'auto';
  fitFrame();
}
fitRoom();
fitFrame();
addEventListener('resize', fitRoom);
addEventListener('load', fitFrame);
setInterval(fitFrame, 700);                               // احتياط: لو تغيّر الطول (قائمة الإيماءات، الكاميرا...)
if (window.ResizeObserver) { new ResizeObserver(fitRoom).observe($('top')); if ($('mbar')) new ResizeObserver(fitRoom).observe($('mbar')); new ResizeObserver(fitFrame).observe(document.body); }

selectEl(current);
logEl.innerHTML = '<div style="color:#7e8aab">اختر عنصر من القائمة، واضغط في أي مكان لإضافته تحت المؤشر. شريط الحرارة فوق: الموجب يسخّن ويشغّل التفاعلات اللي تحتاج حرارة، والسالب يبرّد ويبطّئ التفاعلات.</div>';

// =====================================================================
// ===== v19: مختبر واقعي: سلامة، تجارب، كميات، ملاحظات التفاعل، أطوار =====
// =====================================================================
const REAL = __REAL__;
const T0 = performance.now();
let Tc = 25, realMode = true, fireList = [], fx = [], shake = 0, hurtFlash = 0;
const ppe = {goggles: false, gloves: false, coat: false, vent: false};
let safety = 100, violations = [], accident = false;
const EV = {added: {}, rx: [], phase: []};
const PH_S = {st: 's', kind: 'box', up: 0, d: 0.9995, e: 0.25, mu: 0.5, fr: 0.9, m: 3.0};
const PH_L = {st: 'l', kind: 'liq', up: 0, d: 0.999, e: 0.1, mu: 0.1, fr: 0.97, m: 1.0};
const PH_G = {st: 'g', kind: 'gas', up: 0, d: 0.98, e: 0.5, mu: 0.0, fr: 1.0, m: 0.6};
const SETS = {};
for (const k of ['tox', 'cor', 'fla', 'wr']) SETS[k] = new Set(REAL[k]);
const ACIDS = new Set(['HCl', 'HBr', 'HI', 'HF', 'H2SO4', 'HNO3', 'CH3COOH']);
const EXO_RE = /combustion|burn|thermite|oxidation|in water|in hydrochloric|neutraliz|hydride|formation|oxide \+ water|nitric acid|rusting/i;
const BRIGHT_RE = /magnesium burn|thermite|burns in CO2/i;
const AR = s => (INFO[s] && INFO[s].ar) || s;
const KIND_AR = {box: 'صلب', liq: 'سائل', gas: 'غاز', fire: 'نار'};

// ---------- معادلات وكتل مولية ----------
const massCache = {};
function parseF(f) {
  f = f.replace(/\((s|g|l)\)$/, '');
  const st = [{}], re = /([A-Z][a-z]?)(\d*)|(\()|(\))(\d*)/g;
  let m, pos = 0;
  while ((m = re.exec(f))) {
    if (m.index !== pos) return null;
    pos = re.lastIndex;
    if (m[1]) { const c = st[st.length - 1]; c[m[1]] = (c[m[1]] || 0) + (m[2] ? +m[2] : 1); }
    else if (m[3]) st.push({});
    else {
      if (st.length < 2) return null;
      const g = st.pop(), k = m[5] ? +m[5] : 1, c = st[st.length - 1];
      for (const e in g) c[e] = (c[e] || 0) + g[e] * k;
    }
  }
  if (pos !== f.length || st.length !== 1) return null;
  return st[0];
}
function molMass(s) {
  if (s in massCache) return massCache[s];
  const c = parseF(s);
  let m = 0;
  if (c) for (const e in c) m += (REAL.mass[e] || 0) * c[e];
  return (massCache[s] = m);
}
const fmtG = g => g.toFixed(g < 10 ? 2 : 1);
function massLine(s) { const m = molMass(s); return m ? fmtG(m) + ' g/mol' : '—'; }
const mpbpCache = {};
function hasMpbp(s) { return !!(REAL.mpbp[s] || REAL.mpbp[s.replace(/\((s|g)\)$/, '')]); }
function mpbpOf(s) {
  if (mpbpCache[s]) return mpbpCache[s];
  const base = s.replace(/\((s|g)\)$/, '');
  const st = (PHYS[s] || {}).st || 's';
  return (mpbpCache[s] = REAL.mpbp[s] || REAL.mpbp[base] || (st === 'g' ? [-250, -150] : st === 'l' ? [-20, 150] : [1100, 2800]));
}
function mpbpLine(s) {
  if (s === 'FIRE') return '—';
  if (!hasMpbp(s)) return 'غير محدد';
  const [mp, bp] = mpbpOf(s);
  return bp <= mp ? 'يتسامى عند ' + bp + '°م' : mp + '°م / ' + bp + '°م';
}
function hazTags(s) {
  const t = [];
  if (SETS.tox.has(s)) t.push('☣ سام');
  if (SETS.cor.has(s)) t.push('🧪 أكّال');
  if (SETS.fla.has(s)) t.push('🔥 قابل للاشتعال');
  if (SETS.wr.has(s)) t.push('💥 يتفاعل بعنف مع الماء');
  return t.length ? '<div class="i-tags">' + t.map(x => '<span class="i-tag">' + x + '</span>').join('') + '</div>' : '';
}

// ---------- الحرارة الحقيقية والأطوار ----------
function setTc(v) {
  Tc = v;
  temp = v >= 25 ? Math.min(1, (v - 25) / 175) : Math.max(-1, (v - 25) / 125);
  heatOn = temp > 0;
  $('tval').textContent = v + '°C';
}
$('temp').oninput = () => setTc(parseInt($('temp').value, 10));
function nearFireP(p) {
  for (const f of fireList) if (Math.hypot(f.x - p.x, f.y - p.y) < FIRE_R) return true;
  return false;
}
function localT(p) { return Tc + (nearFireP(p) ? 450 : 0) + Math.min(p.heat || 0, p.kind === 'liq' ? 70 : 600); }
function isHot(a, b) { return temp >= HOT_T || Math.max(a.T || Tc, b.T || Tc) >= 80; }
function wantState(s, T) {
  const [mp, bp] = mpbpOf(s);
  if (bp <= mp) return T < bp ? 's' : 'g';        // تسامي (مثل الثلج الجاف)
  return T >= bp ? 'g' : (T >= mp ? 'l' : 's');
}
function setPhase(p, st) {
  p.phase = st;
  const base = PHYS[p.s];
  const ph = Object.assign({}, st === 's' ? PH_S : st === 'l' ? PH_L : PH_G);
  if (st === 'g') ph.up = base.kind === 'gas' ? base.up : (molMass(p.s) < 29 ? 14 : -4);
  p.ph = ph; p.kind = ph.kind; p.wob = 0;
}
const PHASE_TAG = {sl: 'melt', lg: 'evap', ls: 'freeze', gl: 'cond', sg: 'subl', gs: 'deposit'};
function phaseLog(p, from, to) {
  const tag = PHASE_TAG[from + to] || 'chg';
  EV.phase.push({s: p.s, tag});
  const nm = AR(p.s), t = mpbpOf(p.s);
  const msg = {
    melt: `🫠 <b>${nm}</b> انصهر وصار سائل (انصهاره عند ${t[0]}°م)`,
    evap: `💨 <b>${nm}</b> غلى وصار غاز (غليانه عند ${t[1]}°م)`,
    freeze: `🧊 <b>${nm}</b> تجمّد وصار صلب (تجمده عند ${t[0]}°م)`,
    cond: `💧 <b>${nm}</b> تكثّف ورجع سائل`,
    subl: `💨 <b>${nm}</b> تسامى مباشرة من صلب إلى غاز`,
    deposit: `🧊 <b>${nm}</b> تجمّد مباشرة من غاز إلى صلب`,
  }[tag];
  if (msg) phaseNote('p' + p.s + tag, '<div>' + msg + '</div>');
  if (tag === 'evap') { fx.push({k: 'steam', x: p.x, y: p.y, vx: 0, vy: -50, r: 11, t: 0, life: 1}); }
  if ((tag === 'evap' || tag === 'subl') && SETS.tox.has(p.s)) phaseNote('tox' + p.s, '<div style="color:#ffb74d">☣ بخار سام! شغّل الشفّاط 🌬 والبس الوقاية</div>');
}
function phaseChanges(dt) {
  fireList = parts.filter(p => !p.dead && p.kind === 'fire');
  for (const p of parts) {
    if (p.dead || p.kind === 'fire') continue;
    if (p.heat > 0) p.heat = Math.max(0, p.heat - 45 * dt);
    const T = localT(p);
    p.T = T;
    if (p.s === 'H2O' || p.s === 'H2O(s)' || p.s === 'H2O(g)') {
      const want = T >= 100 ? 'H2O(g)' : (T <= 0 ? 'H2O(s)' : 'H2O');
      if (want === p.s) continue;
      const rate = want === 'H2O(g)' ? (nearFireP(p) ? 1.5 : 0.6) : 0.7;
      if (Math.random() >= rate * dt) continue;
      let next = want;
      if (p.s === 'H2O(s)' && want === 'H2O(g)') next = 'H2O';
      if (p.s === 'H2O(g)' && want === 'H2O(s)') next = 'H2O';
      const from = p.s === 'H2O(s)' ? 's' : p.s === 'H2O' ? 'l' : 'g';
      turnInto(p, next);
      const to = next === 'H2O(s)' ? 's' : next === 'H2O' ? 'l' : 'g';
      phaseLog(p, from, to);
      continue;
    }
    const want = wantState(p.s, T);
    const cur = p.phase || PHYS[p.s].st;
    if (want === cur) continue;
    if (Math.random() < 0.8 * dt) { const from = cur; setPhase(p, want); phaseLog(p, from, want); }
  }
}

// ---------- الآثار البصرية ----------
function spawnBubbles(x, y, n) {
  for (let i = 0; i < n; i++) fx.push({k: 'bub', x: x + (Math.random() - .5) * 34, y: y + Math.random() * 10, vx: (Math.random() - .5) * 16,
    vy: -45 - Math.random() * 55, r: 2 + Math.random() * 3.5, t: -Math.random() * 0.4, life: 1.3 + Math.random() * 1.1});
}
function spawnPuff(x, y, c) {
  for (let i = 0; i < 7; i++) fx.push({k: 'puff', x: x + (Math.random() - .5) * 26, y: y + (Math.random() - .5) * 16, vx: (Math.random() - .5) * 14,
    vy: -4 - Math.random() * 8, r: 9, c, t: 0, life: 2.6});
}
function spawnRing(x, y, c) { fx.push({k: 'ring', x, y, c, vx: 0, vy: 0, t: 0, life: 0.7}); }
function spawnSparks(x, y, n) {
  for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, s = 80 + Math.random() * 160;
    fx.push({k: 'spark', x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 60, t: 0, life: 0.5 + Math.random() * 0.4}); }
}
function spawnSplash(x, y, n, c) {
  for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (Math.random() - .5) * 2.2, s = 120 + Math.random() * 220;
    fx.push({k: 'drop', x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, r: 1.6 + Math.random() * 2.4, c, t: 0, life: 0.9 + Math.random() * 0.5}); }
}
function fxTick(dt) {
  for (const f of fx) {
    f.t += dt;
    if (f.t < 0) continue;
    f.x += (f.vx || 0) * dt; f.y += (f.vy || 0) * dt;
    if (f.k === 'drop' || f.k === 'spark') f.vy += 700 * dt;
    if (f.k === 'bub') f.vx += (Math.random() - .5) * 60 * dt;
    if (f.k === 'bub' && f.y < 4) f.t = f.life;
  }
  fx = fx.filter(f => f.t < f.life);
  if (fx.length > 320) fx.splice(0, fx.length - 320);
  shake = Math.max(0, shake - 40 * dt);
  hurtFlash = Math.max(0, hurtFlash - 1.6 * dt);
  mixTick(dt);
}
function heatNear(x, y, amt) {
  for (const p of parts) {
    if (p.dead || p.kind === 'fire') continue;
    const d = Math.hypot(p.x - x, p.y - y);
    if (d < 130) p.heat = Math.min(600, (p.heat || 0) + amt * (1 - d / 140));
  }
}
function tintNear(x, y, c) {
  for (const p of parts) if (!p.dead && p.kind === 'liq' && p.s !== 'Hg' && Math.hypot(p.x - x, p.y - y) < 130) p.tint = c;
}
function toHex(a) { return '#' + a.map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join(''); }
function mixHex(a, b) { const A = rgbArr(a), B = rgbArr(b); return toHex(A.map((v, i) => (v + B[i]) / 2)); }
let mixAcc = 0;
function mixTick(dt) {                       // الألوان تنتشر وتمتزج بين القطرات المتلامسة
  mixAcc += dt;
  if (mixAcc < 0.25) return;
  mixAcc = 0;
  const L = parts.filter(p => !p.dead && p.kind === 'liq' && p.s !== 'Hg');
  for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) {
    const a = L[i], b = L[j];
    if (Math.hypot(b.x - a.x, b.y - a.y) > 2 * LR * 1.5) continue;
    if (a.tint && !b.tint) b.tint = a.tint;
    else if (b.tint && !a.tint) a.tint = b.tint;
    else if (a.tint && b.tint && a.tint !== b.tint) { const m = mixHex(a.tint, b.tint); a.tint = m; b.tint = m; }
  }
}

// ---------- السلامة: أضرار ونتائج الأخطاء ----------
function hurt(d, msg, key) {
  if (accident) return;
  d = Math.max(1, Math.round(d));
  const now = performance.now();
  safety = Math.max(0, safety - d);
  hurtFlash = 1;
  const last = violations[violations.length - 1];
  if (key && last && last.key === key && now - last.at < 5000) { last.d += d; last.at = now; }
  else {
    violations.push({msg, d, key, at: now, t: Math.round((now - T0) / 1000)});
    logEl.insertAdjacentHTML('afterbegin', `<div style="color:#ff8a7a">🩹 <b>-${d}</b> ${msg}</div>`);
  }
  if (safety <= 0) showAccident();
}
let hazLog = [], lastInj = 0, lastLvl = 0;
function incident(kind, w, x, y) {
  const now = performance.now();
  hazLog = hazLog.filter(h => now - h.t < 2500);
  hazLog.push({t: now, w});
  const sum = hazLog.reduce((s, h) => s + h.w, 0);
  const lvl = sum <= 4 ? 1 : sum <= 9 ? 2 : 3;
  if (lvl >= 2) spawnSplash(x, y, lvl * 8, '#9fd4ff');
  if (lvl === 3) shake = 14;
  if (now - lastInj < 1200 && lvl <= lastLvl) return;
  lastInj = now; lastLvl = lvl;
  const msgs = [];
  let dmg = 0;
  const why = kind === 'blast' ? 'انفجار/وميض' : 'رذاذ تفاعل عنيف';
  if (!ppe.goggles) { dmg += lvl === 1 ? 12 : lvl === 2 ? 25 : 35; msgs.push('👁 أصاب الرذاذ عينك بدون نظارات'); }
  else if (lvl === 3) dmg += 4;
  if (!ppe.gloves) { dmg += lvl === 1 ? 6 : lvl === 2 ? 12 : 18; msgs.push('🧤 حرق في يدك بدون قفازات'); }
  if (!ppe.coat && lvl >= 2) { dmg += lvl === 2 ? 8 : 15; msgs.push('🥼 تلفت ملابسك بدون معطف'); }
  if (lvl === 3) { dmg += 15; msgs.push('💥 انفجار قوي: كمية كبيرة مرة وحدة'); }
  if (dmg > 0) hurt(dmg, `${why}: ${msgs.join(' · ')}`);
  else logEl.insertAdjacentHTML('afterbegin', '<div style="color:#8fe3b0">🛡 معدات الوقاية حمتك من ' + why + '</div>');
}
let lastTouchHurt = 0;
function handleTouch(p) {
  const now = performance.now();
  if (now - lastTouchHurt < 4000 || ppe.gloves) return;
  if (SETS.cor.has(p.s) || SETS.wr.has(p.s) || (SETS.tox.has(p.s) && p.kind !== 'gas')) {
    lastTouchHurt = now; hurt(8, `🧤 لمست ${AR(p.s)} بيدك بدون قفازات (مادة خطرة)`);
  } else if ((p.T || 25) >= 150) {
    lastTouchHurt = now; hurt(6, '🔥 لمست جسم ساخن بدون قفازات حرارية');
  }
}
const warned = new Set();
const toxSeen = new Set();
function toxAlert(s) {
  openModal(`<div class="s-title">☣ ${esc(AR(s))}: مادة سامة</div>
    <div class="s-text">لا تستنشقها ولا تلمسها. ${ppe.vent ? 'الشفّاط شغّال ✓' : 'شغّل الشفّاط 🌬 قبل ما تكمل.'} ${ppe.gloves ? '' : 'البس القفازات 🧤.'}</div>
    <button class="btn on" onclick="closeModal()">فهمت</button>`);
}
function noteAdded(s, n) {
  EV.added[s] = (EV.added[s] || 0) + n;
  if (SETS.tox.has(s) && !toxSeen.has(s)) { toxSeen.add(s); setTimeout(() => toxAlert(s), 0); }
  const need = [];
  if (SETS.wr.has(s) || SETS.cor.has(s)) need.push('🥽 نظارات', '🧤 قفازات');
  if (SETS.tox.has(s)) need.push('🌬 شفّاط');
  if (SETS.fla.has(s)) need.push('🥼 معطف');
  if (!need.length) return;
  const ok = ppe.goggles && ppe.gloves && ppe.coat && (!SETS.tox.has(s) || ppe.vent);
  if (ok) return;
  const hits = []; let d = 0;
  if ((SETS.wr.has(s) || SETS.cor.has(s)) && !ppe.goggles) { d += 8; hits.push('👁 رذاذ دخل عينك'); }
  if ((SETS.wr.has(s) || SETS.cor.has(s)) && !ppe.gloves) { d += 8; hits.push('🖐 حرق في يدك من اللمس'); }
  if (SETS.tox.has(s) && !ppe.vent) { d += 10; hits.push('😷 استنشقت أبخرة سامة'); }
  if (SETS.fla.has(s) && !ppe.coat) { d += 6; hits.push('🥼 علق الشرر بملابسك'); }
  if (!warned.has(s)) {
    warned.add(s);
    logEl.insertAdjacentHTML('afterbegin', `<div style="color:#ffb74d">⚠ ${AR(s)}: مادة خطرة. فعّل من شريط الأدوات: ${[...new Set(need)].join('، ')}</div>`);
  }
  if (d) hurt(d, `${AR(s)} بدون وقاية: ${hits.join(' · ')}`, 'add' + s);
}
let hzAcc = 0, toxAcc = 0, lastFlash = 0;
function hazardTick(dt) {
  hzAcc += dt;
  if (hzAcc < 0.25) return;
  const d = hzAcc; hzAcc = 0;
  let tox = 0;
  for (const p of parts) if (!p.dead && p.kind === 'gas' && SETS.tox.has(p.s)) tox++;
  if (tox) {
    if (ppe.vent) {
      for (const p of parts) if (!p.dead && p.kind === 'gas' && SETS.tox.has(p.s) && Math.random() < 1.1 * d) {
        p.dead = true; fx.push({k: 'steam', x: p.x, y: p.y, vx: 0, vy: -70, r: 9, t: 0, life: 0.7});
      }
    } else if (tox >= 2) {
      toxAcc += Math.min(5, 0.5 + 0.4 * tox) * d;
      if (toxAcc >= 1) { const k = Math.floor(toxAcc); toxAcc -= k; hurt(k, `☣ استنشقت غازات سامة (${tox} وحدة). شغّل الشفّاط 🌬`, 'tox'); }
    }
  }
  const now = performance.now();
  if (fireList.length && now - lastFlash > 2500) {
    const fl = parts.filter(p => !p.dead && SETS.fla.has(p.s) && p.kind !== 'box' && fireList.some(f => Math.hypot(f.x - p.x, f.y - p.y) < FIRE_R * 1.3));
    if (fl.length >= 2) {
      lastFlash = now;
      const mx = fl.reduce((s, p) => s + p.x, 0) / fl.length, my = fl.reduce((s, p) => s + p.y, 0) / fl.length;
      fl.forEach(p => { p.heat = Math.min(600, (p.heat || 0) + 250); });
      flashes.push({x: mx, y: my, t: 0}); spawnRing(mx, my, '#ff7a1a'); spawnSparks(mx, my, 14);
      logEl.insertAdjacentHTML('afterbegin', '<div style="color:#ffb74d">🔥 اشتعلت مواد قابلة للاشتعال قرب اللهب!</div>');
      incident('blast', Math.min(fl.length, 8), mx, my);
    }
  }
}

// ---------- ملاحظات التفاعل: غاز، راسب، لون، حرارة، كتل ----------
function observe(r, need, mx, my) {
  const tot = Object.values(need).reduce((x, y) => x + y, 0);
  let mL = 0, mR = 0;
  for (const s in need) mL += need[s] * molMass(s);
  for (const [p, n] of r.prods) mR += n * molMass(p);
  const g = (n, s) => `${n} ${s} (${fmtG(n * molMass(s))} g)`;
  const lhs = Object.entries(need).map(([s, n]) => g(n, s)).join(' + ');
  const rhs = r.prods.map(([p, n]) => g(n, p)).join(' + ');
  const obs = [];
  const gases = r.prods.filter(([p]) => PHYS[p] && PHYS[p].kind === 'gas');
  if (gases.length) {
    spawnBubbles(mx, my, 4 + gases.reduce((x, [, n]) => x + n, 0) * 3);
    obs.push('🫧 تصاعد غاز (' + gases.map(([p]) => p).join('، ') + ')');
  }
  for (const [p] of r.prods) {
    const pp = REAL.ppt[p];
    if (pp) { spawnPuff(mx, my, pp[0]); obs.push(`⬇ تكوّن راسب لونه ${pp[1]} (${AR(p)})`); break; }
  }
  for (const [p] of r.prods) {
    const sc = REAL.sol[p];
    if (sc) { tintNear(mx, my, sc[0]); obs.push(`🎨 تغيّر لون المحلول إلى ${sc[1]}`); break; }
  }
  const exo = r.exo !== undefined ? r.exo : EXO_RE.test(r.name);
  if (exo || r.burn) {
    heatNear(mx, my, r.burn ? 260 : 140);
    spawnRing(mx, my, '#ff9a3c');
    if (r.burn) spawnSparks(mx, my, 10);
    obs.push('🌡 تفاعل طارد للحرارة (ارتفعت الحرارة حول التفاعل)');
  }
  const react = Object.keys(need);
  const viol = react.some(s => SETS.wr.has(s)) && react.some(s => s === 'H2O' || ACIDS.has(s));
  const expl = !viol && react.some(s => SETS.fla.has(s)) && react.some(s => s === 'O2' || s === 'Cl2' || s === 'F2' || s === 'HNO3');
  const bright = BRIGHT_RE.test(r.name);
  if (viol) { spawnSplash(mx, my, 10, '#9fd4ff'); obs.push('💦 تفاعل عنيف وتطاير رذاذ'); }
  if (expl) obs.push('💥 خليط قابل للانفجار');
  if (bright) obs.push('✨ وميض ساطع يؤذي العين');
  logEl.insertAdjacentHTML('afterbegin',
    `<div style="color:#9fe3b5">⚖ ${lhs} ⟶ ${rhs} · كتلة قبل ${fmtG(mL)} g ${Math.abs(mL - mR) < 0.02 * Math.max(mL, 1) ? '=' : '≈'} بعد ${fmtG(mR)} g</div>` +
    (obs.length ? `<div style="color:#ffd38a">👁 الملاحظات: ${obs.join(' · ')}</div>` : ''));
  EV.rx.push(r.name);
  if (viol) incident('splash', tot, mx, my);
  else if (expl) incident('blast', tot, mx, my);
  if (bright && !ppe.goggles) hurt(10, '✨ نظرت للوميض الساطع بدون نظارات واقية');
}

// ---------- الرسم الواقعي ----------
const liqCv = document.createElement('canvas');
liqCv.width = W; liqCv.height = H;
const lctx = liqCv.getContext('2d');
function liqColor(p) {
  if (p.tint) return p.tint;
  if (p.phase === 'l' && PHYS[p.s].st === 's') return '#ff9a3c';          // معدن منصهر متوهج
  return REAL.liqc[p.s] || COLOR[p.s] || '#9ec8ee';
}
function drawShelfDeco() {
  const y = 78;
  ctx.save(); ctx.globalAlpha = 0.36;
  ctx.fillStyle = '#a89b82'; ctx.fillRect(0, y, W, 5);
  ctx.fillStyle = 'rgba(0,0,0,.2)'; ctx.fillRect(0, y + 5, W, 3);
  const xs = IS_MOBILE ? [60, 200, 330] : [90, 250, 420, 610, 720];
  ctx.lineWidth = 1.5; ctx.strokeStyle = 'rgba(70,100,130,.85)';
  xs.forEach((x, i) => {
    const t = i % 3;
    if (t === 0) {
      ctx.beginPath(); ctx.moveTo(x - 6, y - 34); ctx.lineTo(x + 6, y - 34); ctx.lineTo(x + 6, y - 20);
      ctx.lineTo(x + 20, y); ctx.lineTo(x - 20, y); ctx.lineTo(x - 6, y - 20); ctx.closePath();
      ctx.fillStyle = 'rgba(160,200,230,.55)'; ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(70,160,230,.65)'; ctx.beginPath(); ctx.moveTo(x - 14, y - 8); ctx.lineTo(x + 14, y - 8);
      ctx.lineTo(x + 20, y); ctx.lineTo(x - 20, y); ctx.closePath(); ctx.fill();
    } else if (t === 1) {
      const cols = ['rgba(230,90,70,.7)', 'rgba(250,200,60,.7)', 'rgba(80,190,120,.7)'];
      for (let k = -1; k <= 1; k++) {
        rr(x + k * 15 - 5, y - 42, 10, 42, 5); ctx.fillStyle = 'rgba(190,220,240,.5)'; ctx.fill(); ctx.stroke();
        rr(x + k * 15 - 4, y - 22, 8, 22, 4); ctx.fillStyle = cols[k + 1]; ctx.fill();
      }
    } else {
      rr(x - 11, y - 30, 22, 30, 4); ctx.fillStyle = 'rgba(120,80,40,.55)'; ctx.fill(); ctx.stroke();
      rr(x - 5, y - 40, 10, 12, 2); ctx.fillStyle = 'rgba(200,200,210,.7)'; ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.7)'; ctx.fillRect(x - 8, y - 22, 16, 10);
    }
  });
  ctx.restore();
}
function drawBenchReal() {
  const bg = ctx.createLinearGradient(0, 0, 0, FLOOR);
  bg.addColorStop(0, '#eef3f7'); bg.addColorStop(1, '#cdd9e3');
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = 'rgba(90,110,130,0.13)'; ctx.lineWidth = 1;
  for (let x = 0; x <= W; x += 40) { ctx.beginPath(); ctx.moveTo(x + .5, 0); ctx.lineTo(x + .5, FLOOR); ctx.stroke(); }
  for (let y = 0; y <= FLOOR; y += 40) { ctx.beginPath(); ctx.moveTo(0, y + .5); ctx.lineTo(W, y + .5); ctx.stroke(); }
  drawShelfDeco();
  const tm = performance.now() / 1000;
  ctx.fillStyle = 'rgba(94,80,200,.13)';
  for (let i = 0; !HAND.on && i < 18; i++) {
    const bx = (i * 137) % W + Math.sin(tm + i) * 12, by = FLOOR - ((tm * (12 + i % 5 * 6) + i * 71) % FLOOR);
    ctx.beginPath(); ctx.arc(bx, by, 3 + i % 4 * 2, 0, 6.283); ctx.fill();
  }
  const tb = ctx.createLinearGradient(0, FLOOR, 0, H);
  tb.addColorStop(0, '#606b78'); tb.addColorStop(0.3, '#2e353d'); tb.addColorStop(1, '#1a1f25');
  ctx.fillStyle = tb; ctx.fillRect(0, FLOOR, W, FLOOR_H);
  ctx.fillStyle = 'rgba(255,255,255,0.4)'; ctx.fillRect(0, FLOOR, W, 2);
  // حاوية زجاجية: جدران وسماكة القاع وحافة علوية
  const gl = ctx.createLinearGradient(0, 0, 14, 0);
  gl.addColorStop(0, 'rgba(120,180,220,.55)'); gl.addColorStop(1, 'rgba(120,180,220,0)');
  ctx.fillStyle = gl; ctx.fillRect(0, 0, 14, FLOOR);
  const gr = ctx.createLinearGradient(W - 14, 0, W, 0);
  gr.addColorStop(0, 'rgba(120,180,220,0)'); gr.addColorStop(1, 'rgba(120,180,220,.55)');
  ctx.fillStyle = gr; ctx.fillRect(W - 14, 0, 14, FLOOR);
  ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.fillRect(5, 6, 2, FLOOR - 40); ctx.fillRect(W - 8, 6, 1.5, FLOOR - 70);
  const gb = ctx.createLinearGradient(0, FLOOR - 12, 0, FLOOR);
  gb.addColorStop(0, 'rgba(150,200,230,0)'); gb.addColorStop(1, 'rgba(150,200,230,.5)');
  ctx.fillStyle = gb; ctx.fillRect(0, FLOOR - 12, W, 12);
  ctx.fillStyle = 'rgba(200,225,245,.8)'; ctx.fillRect(0, 0, W, 6);
  ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.fillRect(0, 0, W, 1.5);
  // تدريج الحجم (مل)
  ctx.fillStyle = 'rgba(40,70,100,.75)'; ctx.font = '9px "Segoe UI", Arial'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  for (let v = 0; v <= 500; v += 50) {
    const y = FLOOR - v / 500 * (FLOOR - 8);
    const major = v % 100 === 0;
    ctx.fillRect(16, y, major ? 14 : 8, 1.2);
    if (major && v > 0) ctx.fillText(v, 33, y);
  }
  ctx.fillText('mL', 33, 14);
}
function drawBunsen(p, now) {
  const x = p.x, y = p.y;
  ctx.save();
  const fl = Math.sin(now / 80 + x) * 2.5;
  const g = ctx.createRadialGradient(x, y - 14, 4, x, y - 14, 46);
  g.addColorStop(0, 'rgba(255,170,60,.45)'); g.addColorStop(1, 'rgba(255,170,60,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y - 14, 46, 0, 6.283); ctx.fill();
  const cone = (w, h, c) => { ctx.beginPath(); ctx.moveTo(x - w, y); ctx.quadraticCurveTo(x - w, y - h * 0.6, x + fl * 0.4, y - h); ctx.quadraticCurveTo(x + w, y - h * 0.6, x + w, y); ctx.closePath(); ctx.fillStyle = c; ctx.fill(); };
  cone(10, 34 + fl, 'rgba(255,150,40,.85)'); cone(7, 26 + fl, 'rgba(255,215,90,.9)'); cone(4, 16, 'rgba(110,170,255,.95)');
  rr(x - 5, y, 10, 14, 2); ctx.fillStyle = '#8a8f98'; ctx.fill(); ctx.strokeStyle = '#3c4048'; ctx.lineWidth = 1.3; ctx.stroke();
  rr(x - 12, y + 12, 24, 6, 3); ctx.fillStyle = '#4a4f58'; ctx.fill();
  ctx.restore();
}
function drawLiquidsReal() {
  const liq = parts.filter(p => !p.dead && p.kind === 'liq');
  if (!liq.length) return;
  lctx.clearRect(0, 0, W, H);
  const R = DR * 1.05, reach = 2 * DR * 1.25;
  const col = liq.map(liqColor), dcol = IS_MOBILE ? null : col.map(c => mix(c, '#000000', 0.3));
  const links = !(IS_MOBILE && liq.length > 40);
  const pass = (grow, dark) => {
    const C = dark ? dcol : col;
    if (links) {
      lctx.lineCap = 'round';
      for (let i = 0; i < liq.length; i++) for (let j = i + 1; j < liq.length; j++) {
        const a = liq[i], b = liq[j], dx = b.x - a.x, dy = b.y - a.y;
        if (dx > reach || dx < -reach || dy > reach || dy < -reach) continue;
        const d = Math.hypot(dx, dy);
        if (d > reach) continue;
        const rel = Math.hypot(b.vx - a.vx, b.vy - a.vy);
        const k = Math.max(0, 1 - rel / 380) * Math.min(1, (reach - d) / (DR * 0.6) + 0.2);   // الحركة السريعة تفصلهم
        if (k < 0.12) continue;
        lctx.strokeStyle = C[i];
        lctx.lineWidth = 2 * (R + grow) * (0.35 + 0.65 * k);
        lctx.beginPath(); lctx.moveTo(a.x, a.y); lctx.lineTo(b.x, b.y); lctx.stroke();
      }
    }
    for (let i = 0; i < liq.length; i++) {
      const p = liq[i];
      const sp = Math.hypot(p.vx, p.vy), st = Math.min(0.25, sp / 1100 + (p.wob || 0) * 0.25), ang = sp > 5 ? Math.atan2(p.vy, p.vx) : 0;
      lctx.fillStyle = C[i];
      lctx.beginPath(); lctx.ellipse(p.x, p.y, (R + grow) * (1 + st), (R + grow) * (1 - st * 0.6), ang, 0, 6.283); lctx.fill();
    }
  };
  if (dcol) pass(2.2, true);
  pass(0, false);
  ctx.save(); ctx.globalAlpha = 0.8; ctx.drawImage(liqCv, 0, 0); ctx.restore();
  for (const p of liq) {
    ctx.fillStyle = 'rgba(255,255,255,.55)';
    ctx.beginPath(); ctx.ellipse(p.x - R * 0.32, p.y - R * 0.38, R * 0.3, R * 0.15, -0.5, 0, 6.283); ctx.fill();
    if ((p.T || 25) > 120 && p.phase !== 'l') { ctx.fillStyle = 'rgba(255,255,255,.5)'; ctx.beginPath(); ctx.arc(p.x + R * 0.2, p.y - R * 0.1, 1.6, 0, 6.283); ctx.fill(); }
  }
  ctx.save(); ctx.font = `bold ${Math.round(8 * MS)}px "Segoe UI", Arial`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  for (const p of liq) { ctx.lineWidth = 2.4; ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.strokeText(p.s, p.x, p.y + 1); ctx.fillStyle = '#1b2a3a'; ctx.fillText(p.s, p.x, p.y + 1); }
  ctx.restore();
}
function drawSolidReal(p, now) {
  const sp = Math.hypot(p.vx, p.vy), squish = Math.min(0.2, sp / 1200);
  const rx = BOX * (1 + squish), ry = BOX * (1 - squish * 0.6);
  const T = p.T || 25;
  if (T > 300) {                               // يحمرّ ويتوهج بالحرارة
    const a = Math.min(0.8, (T - 300) / 700);
    const g = ctx.createRadialGradient(p.x, p.y, 4, p.x, p.y, BOX * 2.2);
    g.addColorStop(0, `rgba(255,${T > 700 ? 200 : 110},50,${a})`); g.addColorStop(1, 'rgba(255,90,40,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, BOX * 2.2, 0, 6.283); ctx.fill();
  }
  drawForm(p, BOX, p.x, p.y, rx, ry, false);
  ctx.save(); ctx.font = `bold ${Math.round(9 * MS)}px "Segoe UI", Arial`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round'; ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(10,15,30,.9)'; ctx.strokeText(p.s, p.x, p.y + ry * 0.62);
  ctx.fillStyle = '#fff'; ctx.fillText(p.s, p.x, p.y + ry * 0.62); ctx.restore();
}
function drawGasReal(p, now) {
  const c = REAL.gasc[p.s];
  const r = GR * 1.4;
  const col = c ? c[0] : (PHYS[p.s].kind === 'gas' ? '#b8d2e6' : (COLOR[p.s] || '#b8d2e6'));
  const a = c ? c[1] : 0.2;
  const wob = Math.sin(now / 500 + p.x * 0.03) * 2;
  const g = ctx.createRadialGradient(p.x, p.y + wob, 1, p.x, p.y + wob, r);
  g.addColorStop(0, hexA(col, Math.min(1, a * 1.5))); g.addColorStop(0.6, hexA(col, a)); g.addColorStop(1, hexA(col, 0));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y + wob, r, 0, 6.283); ctx.fill();
  ctx.fillStyle = hexA(col === '#ffffff' ? '#9fb4c6' : col, 0.55);
  for (let k = 0; k < 3; k++) {
    const ang = now / 900 + k * 2.1 + p.x, rr2 = r * 0.45;
    ctx.beginPath(); ctx.arc(p.x + Math.cos(ang) * rr2, p.y + wob + Math.sin(ang) * rr2, 1.5, 0, 6.283); ctx.fill();
  }
  ctx.font = `bold ${Math.round(8 * MS)}px "Segoe UI", Arial`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineWidth = 2.4; ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.strokeText(p.s, p.x, p.y + wob);
  ctx.fillStyle = '#3a4a5c'; ctx.fillText(p.s, p.x, p.y + wob);
}
function drawFx() {
  for (const f of fx) {
    if (f.t < 0) continue;
    const k = f.t / f.life;
    ctx.save();
    if (f.k === 'bub') {
      ctx.globalAlpha = 0.85 * (1 - k * 0.6); ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.fillStyle = 'rgba(210,235,255,.35)'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.283); ctx.fill(); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.beginPath(); ctx.arc(f.x - f.r * 0.3, f.y - f.r * 0.3, f.r * 0.28, 0, 6.283); ctx.fill();
    } else if (f.k === 'puff') {
      ctx.globalAlpha = 0.6 * (1 - k); const rad2 = f.r * (1 + k * 1.6);
      const g = ctx.createRadialGradient(f.x, f.y, 1, f.x, f.y, rad2); g.addColorStop(0, hexA(f.c, 0.95)); g.addColorStop(1, hexA(f.c, 0));
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(f.x, f.y, rad2, 0, 6.283); ctx.fill();
    } else if (f.k === 'ring') {
      ctx.globalAlpha = 1 - k; ctx.strokeStyle = f.c; ctx.lineWidth = 3 * (1 - k) + 1;
      ctx.beginPath(); ctx.arc(f.x, f.y, 10 + k * 70, 0, 6.283); ctx.stroke();
    } else if (f.k === 'spark') {
      ctx.globalAlpha = 1 - k; ctx.fillStyle = '#ffb02e'; ctx.beginPath(); ctx.arc(f.x, f.y, 2 * (1 - k) + 0.6, 0, 6.283); ctx.fill();
    } else if (f.k === 'drop') {
      ctx.globalAlpha = 0.9 * (1 - k * 0.5); ctx.fillStyle = f.c; ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.283); ctx.fill();
    } else if (f.k === 'steam') {
      ctx.globalAlpha = 0.4 * (1 - k); const rad2 = f.r * (1 + k * 1.8);
      const g = ctx.createRadialGradient(f.x, f.y, 1, f.x, f.y, rad2); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(f.x, f.y, rad2, 0, 6.283); ctx.fill();
    }
    ctx.restore();
  }
}
function drawHUD(now) {
  // أيقونات الوقاية
  const items = [['🥽', ppe.goggles], ['🧤', ppe.gloves], ['🥼', ppe.coat], ['🌬', ppe.vent]];
  ctx.save();
  rr(8, 10, 4 * 30 + 12, 30, 15); ctx.fillStyle = 'rgba(255,255,255,.72)'; ctx.fill(); ctx.strokeStyle = 'rgba(60,90,120,.35)'; ctx.lineWidth = 1; ctx.stroke();
  ctx.font = '17px "Segoe UI Emoji", "Apple Color Emoji", sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  items.forEach(([e, on], i) => { ctx.globalAlpha = on ? 1 : 0.28; ctx.fillText(e, 28 + i * 30, 26); });
  ctx.restore();
  // ميزان حرارة
  const x = W - 28, top = 56, bot = FLOOR - 30, f = Math.max(0, Math.min(1, (Tc + 100) / 200));
  ctx.save();
  rr(x - 5, top, 10, bot - top, 5); ctx.fillStyle = 'rgba(255,255,255,.8)'; ctx.fill(); ctx.strokeStyle = 'rgba(60,90,120,.6)'; ctx.lineWidth = 1.2; ctx.stroke();
  ctx.beginPath(); ctx.arc(x, bot + 6, 9, 0, 6.283); ctx.fillStyle = '#e03a2e'; ctx.fill(); ctx.stroke();
  const lvl = bot - (bot - top) * f;
  ctx.fillStyle = '#e03a2e'; ctx.fillRect(x - 2.5, lvl, 5, bot - lvl + 4);
  ctx.fillStyle = 'rgba(40,70,100,.8)'; ctx.font = '8px "Segoe UI", Arial'; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
  for (const v of [-100, -50, 0, 25, 50, 100]) { const y = bot - (bot - top) * (v + 100) / 200; ctx.fillRect(x - 11, y, 5, 1); ctx.fillText(v, x - 13, y); }
  ctx.font = 'bold 11px "Segoe UI", Arial'; ctx.textAlign = 'center'; ctx.fillStyle = '#b3261e';
  ctx.fillText(Tc + '°C', x, top - 10);
  ctx.restore();
  if (hurtFlash > 0) { ctx.fillStyle = `rgba(220,30,20,${0.38 * hurtFlash})`; ctx.fillRect(0, 0, W, H); }
}
function drawRealScene(now) {
  ctx.save();
  if (shake > 0) ctx.translate((Math.random() - .5) * shake, (Math.random() - .5) * shake);
  drawBenchReal();
  if (temp !== 0) {
    ctx.fillStyle = temp > 0 ? `rgba(255,60,30,${0.03 + 0.14 * temp})` : `rgba(60,140,255,${0.03 + 0.12 * -temp})`;
    ctx.fillRect(0, 0, W, FLOOR);
  }
  drawLiquidsReal();
  for (const p of parts) if (!p.dead && p.kind === 'box') drawSolidReal(p, now);
  for (const p of parts) if (!p.dead && p.kind === 'fire') drawBunsen(p, now);
  for (const p of parts) if (!p.dead && p.kind === 'gas') drawGasReal(p, now);
  drawFx();
  for (const f of flashes) {
    ctx.beginPath(); ctx.arc(f.x, f.y, 10 + f.t * 40, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(255,150,40,${1 - f.t})`; ctx.lineWidth = 3; ctx.stroke();
  }
  for (const q of parts) if (q.hd && !q.dead) { ctx.beginPath(); ctx.arc(q.x, q.y, rad(q) + 6, 0, Math.PI * 2); ctx.strokeStyle = q.hc || '#4cff8a'; ctx.lineWidth = 3; ctx.setLineDash([4, 4]); ctx.stroke(); ctx.setLineDash([]); }
  if (drag && !drag.dead) {
    ctx.beginPath(); ctx.arc(drag.x, drag.y, rad(drag) + 6, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(40,80,140,0.6)'; ctx.setLineDash([4, 4]); ctx.lineWidth = 1.5; ctx.stroke(); ctx.setLineDash([]);
  }
  drawHUD(now);
  ctx.restore();
}

// ---------- شريط الأدوات: وقاية، طفاية، غسيل، وضع الرسم ----------
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const PPE_BTN = {goggles: 'pGog', gloves: 'pGlv', coat: 'pCoat', vent: 'pVent'};
function syncPpe() { for (const k in PPE_BTN) $(PPE_BTN[k]).classList.toggle('on', ppe[k]); }
for (const k in PPE_BTN) $(PPE_BTN[k]).onclick = () => { ppe[k] = !ppe[k]; syncPpe(); };
$('bExt').onclick = () => {
  const fires = parts.filter(p => !p.dead && p.kind === 'fire');
  if (!fires.length) { logEl.insertAdjacentHTML('afterbegin', '<div>🧯 ما فيه نار تطفيها</div>'); return; }
  fires.forEach(p => { p.dead = true; for (let i = 0; i < 6; i++) fx.push({k: 'steam', x: p.x + (Math.random() - .5) * 20, y: p.y - 10, vx: 0, vy: -50, r: 12, t: 0, life: 0.9}); });
  parts.forEach(p => { if (!p.dead && p.heat) p.heat *= 0.3; });
  logEl.insertAdjacentHTML('afterbegin', '<div>🧯 <b>طفيت النار</b> بالطفاية</div>');
};
let lastShower = -1e9;
$('bShower').onclick = () => {
  const now = performance.now();
  if (now - lastShower < 30000) { logEl.insertAdjacentHTML('afterbegin', '<div style="color:#ffb74d">🚿 انتظر قبل ما تستخدم الغسيل مرة ثانية</div>'); return; }
  if (safety >= 100) { logEl.insertAdjacentHTML('afterbegin', '<div>🚿 ما فيك إصابة تحتاج غسيل</div>'); return; }
  lastShower = now; safety = Math.min(100, safety + 15);
  logEl.insertAdjacentHTML('afterbegin', '<div style="color:#8fe3b0">🚿 غسلت العين/الجلد بالماء 15 دقيقة (إسعاف أولي): <b>+15</b> سلامة</div>');
};
$('bMode').onclick = () => { realMode = !realMode; $('bMode').textContent = realMode ? '🎨 الوضع الكرتوني' : '🔬 الوضع الواقعي'; };
$('toolsBtn').onclick = () => $('tools').classList.toggle('show');
const _clr = $('clear').onclick;
$('clear').onclick = () => { _clr(); fx = []; };

// ---------- النوافذ ----------
function openModal(html) { $('modalCard').innerHTML = html; $('modal').style.display = 'flex'; }
function closeModal() { if (accident) return; $('modal').style.display = 'none'; }
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });
$('modal').addEventListener('pointerdown', e => { if (e.target === $('modal')) closeModal(); });
function showAccident() {
  accident = true; paused = true;
  const list = violations.map(v => `<li>${v.msg} <b>(-${v.d})</b></li>`).join('');
  openModal(`<div class="s-title">🚑 حادث في المختبر!</div>
    <div class="s-text">وصلت السلامة إلى صفر. في المختبر الحقيقي كان لازم توقف التجربة وتطلب المساعدة فوراً.<br>أسباب الحادث:</div>
    <ul class="vlist">${list}</ul>
    <div class="s-text">القاعدة: نظارات + قفازات + معطف دائماً، شفّاط للغازات السامة، وكميات صغيرة للمواد الخطرة.</div>
    <button class="btn on" onclick="restartLab()">🔄 ابدأ من جديد</button>`);
}
function restartLab() {
  accident = false; paused = false; safety = 100; violations = []; parts = []; fx = []; flashes = []; drag = null; hazLog = [];
  logEl.innerHTML = '<div>🔄 بدأت جلسة جديدة. السلامة أولاً!</div>';
  $('modal').style.display = 'none';
  if (expRun && !expRun.finished) renderExpBar();
}

// ---------- لوحة الكميات (مول وجرام) ----------
function qtyRender() {
  const m = {};
  for (const p of parts) if (!p.dead && p.kind !== 'fire') { const o = m[p.s] || (m[p.s] = {n: 0, k: p.kind}); o.n++; }
  const rows = Object.entries(m).sort((a, b) => b[1].n - a[1].n);
  if (!rows.length) { $('qBody').innerHTML = '<span style="color:#7e8aab">المختبر فاضي</span>'; return; }
  let tot = 0;
  const trs = rows.map(([s, o]) => { const g = o.n * molMass(s); tot += g;
    return `<tr><td><b>${esc(s)}</b></td><td>${esc(AR(s))}</td><td>${KIND_AR[o.k] || ''}</td><td>${o.n}</td><td>${molMass(s) ? fmtG(g) : '—'}</td></tr>`; }).join('');
  $('qBody').innerHTML = `<table class="tbl"><tr><th>المادة</th><th>الاسم</th><th>الحالة</th><th>الكمية (مول)</th><th>الكتلة (g)</th></tr>${trs}
    <tr class="tot"><td colspan="4">المجموع</td><td>${fmtG(tot)}</td></tr></table>`;
}

// ---------- التجارب الموجّهة ----------
let expRun = null;
const DIATOMIC = new Set(['H2', 'N2', 'O2', 'F2', 'Cl2', 'Br2', 'I2']);
const cnt = s => (EV.added[s] || 0) - ((expRun && expRun.add0[s]) || 0);
// الجزيء الثنائي يُحسب بزوج الذرات: O + O تعتبر O2
const A = s => DIATOMIC.has(s) ? Math.max(cnt(s), Math.floor(cnt(s.slice(0, -1)) / 2)) : cnt(s);
const RX = name => !!expRun && EV.rx.slice(expRun.rx0).some(r => r === name);
const PHW = tag => !!expRun && EV.phase.slice(expRun.ph0).some(p => p.tag === tag && /^H2O/.test(p.s));
const HISTORY = [];
const PPE_AR = {goggles: '🥽 نظارات', gloves: '🧤 قفازات', coat: '🥼 معطف', vent: '🌬 شفّاط'};
function massQuiz() {
  const before = molMass('Zn') + 2 * molMass('HCl'), after = molMass('ZnCl2') + molMass('H2');
  return [
    {q: 'كم كتلة المتفاعلات (Zn + 2HCl) بالجرام تقريباً؟', o: [fmtG(before), fmtG(before + 12), fmtG(before - 15), fmtG(before * 2)], a: 0, why: `Zn ${fmtG(molMass('Zn'))} + 2 × HCl ${fmtG(molMass('HCl'))} = ${fmtG(before)} g`},
    {q: 'كم كتلة النواتج (ZnCl2 + H2)؟', o: [fmtG(after - 10), 'نفس كتلة المتفاعلات تقريباً', fmtG(after * 1.5), 'أقل بكثير'], a: 1, why: `${fmtG(after)} g ≈ ${fmtG(before)} g: الكتلة محفوظة (قانون لافوازييه)`},
    {q: 'ما الغاز المتصاعد؟', o: ['O2', 'CO2', 'H2', 'Cl2'], a: 2, why: 'الفلز يزيح الهيدروجين من الحمض'},
  ];
}
const EXPS = [
  {id: 'water', icon: '💧', lvl: 'سهل', title: 'تكوين الماء', need: ['goggles'],
   goal: 'تكوّن الماء من الهيدروجين والأكسجين، وتفهم النسبة بينهما في المعادلة الموزونة.',
   steps: [
     {t: 'أضف وحدتين من الهيدروجين H2', ok: () => A('H2') >= 2},
     {t: 'أضف وحدة أكسجين O2', ok: () => A('O2') >= 1},
     {t: 'قرّب الغازين من بعض (اسحب واحد فوق الثاني) لين يتفاعلوا', ok: () => RX('Water formation') || RX('Water formation (atoms)')},
   ],
   quiz: [
     {q: 'كم وحدة H2 تتفاعل مع وحدة O2 واحدة؟', o: ['1', '2', '3', '4'], a: 1, why: 'المعادلة الموزونة: 2H2 + O2 → 2H2O'},
     {q: 'ما ناتج التفاعل؟', o: ['H2O2', 'H2O', 'HO', 'O3'], a: 1, why: 'الناتج الماء H2O'},
     {q: 'ليش الهيدروجين خطر؟', o: ['لأنه سام جداً', 'لأنه قابل للاشتعال ويشتعل بعنف مع الأكسجين', 'لأنه أكّال', 'لأنه مشع'], a: 1, why: 'غاز شديد الاشتعال، وخليطه مع الأكسجين متفجر'},
   ]},
  {id: 'neut', icon: '⚗️', lvl: 'متوسط', title: 'التعادل: حمض + قاعدة', need: ['goggles', 'gloves'],
   goal: 'تجمع حمض الهيدروكلوريك مع هيدروكسيد الصوديوم وتشوف تكوّن ملح وماء.',
   steps: [
     {t: 'أضف وحدة HCl', ok: () => A('HCl') >= 1},
     {t: 'أضف وحدة NaOH', ok: () => A('NaOH') >= 1},
     {t: 'اسحب إحداهما فوق الأخرى لين يحصل التعادل', ok: () => RX('Neutralization (HCl + NaOH)')},
   ],
   quiz: [
     {q: 'ما نوع هذا التفاعل؟', o: ['احتراق', 'تعادل', 'تحلل', 'تكوين'], a: 1, why: 'حمض + قاعدة → ملح + ماء'},
     {q: 'ما ناتج التفاعل؟', o: ['NaCl + H2O', 'NaOH + H2', 'Cl2 + H2O', 'NaH + HClO'], a: 0, why: 'HCl + NaOH → NaCl + H2O'},
     {q: 'ما قيمة pH المحلول المتعادل تماماً؟', o: ['1', '7', '10', '14'], a: 1, why: 'المتعادل pH = 7'},
   ]},
  {id: 'na', icon: '💥', lvl: 'خطر', title: 'الصوديوم مع الماء', need: ['goggles', 'gloves', 'coat'],
   goal: 'تلاحظ تفاعل فلز نشط مع الماء بكمية صغيرة وآمنة، وتتعلم ليش نتعامل معه بحذر.',
   steps: [
     {t: 'أضف وحدتين ماء H2O', ok: () => A('H2O') >= 2},
     {t: 'أضف وحدتين صوديوم Na (لا تزيد عن 4 وحدات!)', ok: () => A('Na') >= 2},
     {t: 'اجمع الصوديوم مع الماء وراقب التفاعل', ok: () => RX('Sodium in water')},
   ],
   quiz: [
     {q: 'ما الغاز المتصاعد من تفاعل الصوديوم مع الماء؟', o: ['O2', 'H2', 'CO2', 'N2'], a: 1, why: '2Na + 2H2O → 2NaOH + H2'},
     {q: 'ليش يُحفظ الصوديوم تحت الزيت؟', o: ['لأنه يتبخر', 'لأنه يتفاعل مع الماء ورطوبة الهواء', 'لأنه ثقيل', 'لأنه مشع'], a: 1, why: 'الفلزات القلوية تتفاعل بسرعة مع الماء والهواء'},
     {q: 'المحلول الناتج (NaOH) يكون:', o: ['حمضي', 'قاعدي', 'متعادل', 'غازي'], a: 1, why: 'هيدروكسيد الصوديوم قاعدة قوية'},
   ]},
  {id: 'ppt', icon: '🌟', lvl: 'متوسط', title: 'المطر الذهبي: ترسيب يوديد الرصاص', need: ['goggles', 'gloves'],
   goal: 'تشاهد تكوّن راسب أصفر ذهبي من خلط محلولين.',
   steps: [
     {t: 'أضف وحدة Pb(NO3)2 (نترات الرصاص)', ok: () => A('Pb(NO3)2') >= 1},
     {t: 'أضف وحدتين KI (يوديد البوتاسيوم)', ok: () => A('KI') >= 2},
     {t: 'اجمعهم وشوف الراسب', ok: () => RX('Lead iodide precipitate')},
   ],
   quiz: [
     {q: 'ما لون راسب PbI2؟', o: ['أبيض', 'أزرق', 'أصفر ذهبي', 'أسود'], a: 2, why: 'يوديد الرصاص II أصفر ذهبي'},
     {q: 'هذا التفاعل من نوع:', o: ['ترسيب (إحلال مزدوج)', 'احتراق', 'تحلل', 'اتحاد مباشر'], a: 0, why: 'تبادل أيونات ينتج مادة قليلة الذوبان'},
   ]},
  {id: 'phase', icon: '🌡', lvl: 'سهل', title: 'حالات الماء', need: [],
   goal: 'تحوّل الماء من سائل إلى بخار ثم إلى ثلج بتغيير درجة الحرارة الحقيقية.',
   steps: [
     {t: 'أضف 3 وحدات ماء H2O', ok: () => A('H2O') >= 3},
     {t: 'ارفع الحرارة لين يغلي الماء (100°م) ويتبخر', ok: () => PHW('evap')},
     {t: 'برّد إلى 0°م أو أقل لين يتجمد', ok: () => PHW('freeze')},
   ],
   quiz: [
     {q: 'عند أي درجة يغلي الماء النقي (ضغط عادي)؟', o: ['50°م', '100°م', '0°م', '212°م'], a: 1, why: 'يغلي عند 100°م'},
     {q: 'عند أي درجة يتجمد الماء؟', o: ['0°م', '-10°م', '32°م', '10°م'], a: 0, why: 'يتجمد عند 0°م'},
     {q: 'تحول الصلب إلى سائل يسمى:', o: ['تكثف', 'انصهار', 'تسامي', 'تبخر'], a: 1, why: 'انصهار'},
   ]},
  {id: 'mass', icon: '⚖️', lvl: 'متوسط', title: 'قانون حفظ الكتلة', need: ['goggles', 'gloves'],
   goal: 'تجري تفاعل الخارصين مع الحمض وتتأكد أن كتلة المتفاعلات = كتلة النواتج.',
   steps: [
     {t: 'أضف وحدة Zn', ok: () => A('Zn') >= 1},
     {t: 'أضف وحدتين HCl', ok: () => A('HCl') >= 2},
     {t: 'اجمعهم، وقارن الكتلة قبل وبعد في السجل (⚖)', ok: () => RX('Zinc in hydrochloric acid')},
   ],
   quiz: massQuiz},
  {id: 'vin', icon: '🥄', lvl: 'سهل', title: 'تعادل الخل مع الصودا الكاوية', need: ['goggles', 'gloves'],
   goal: 'تعادل حمض ضعيف (الخل) مع قاعدة قوية (NaOH)، وتشوف تكوّن الملح والماء.',
   steps: [
     {t: 'أضف وحدة CH3COOH (الخل)', ok: () => A('CH3COOH') >= 1},
     {t: 'أضف وحدة NaOH', ok: () => A('NaOH') >= 1},
     {t: 'اجمعهم لين يصير التعادل', ok: () => RX('Vinegar + lye')},
   ],
   quiz: [
     {q: 'ناتج التعادل بين الخل والصودا الكاوية؟', o: ['خلات الصوديوم والماء', 'كلوريد الصوديوم والهيدروجين', 'أكسجين وصوديوم', 'هيدروكسيد الصوديوم فقط'], a: 0, why: 'CH3COOH + NaOH → CH3COONa + H2O'},
     {q: 'ليش نلبس النظارات مع NaOH؟', o: ['لأنه يسبب حروقاً في العين', 'لأنه يلون الغاز', 'لأن الماء ساخن', 'ما فيه سبب'], a: 0, why: 'القاعدة القوية تحرق الأنسجة'},
     {q: 'الخل هو حمض:', o: ['ضعيف', 'قوي جداً', 'قاعدة', 'متعادل'], a: 0, why: 'حمض الأسيتيك حمض ضعيف'},
   ]},
  {id: 'soda', icon: '🫧', lvl: 'سهل', title: 'فوران صودا الخبز', need: ['goggles'],
   goal: 'تشوف تصاعد ثاني أكسيد الكربون من تفاعل صودا الخبز مع الحمض.',
   steps: [
     {t: 'أضف وحدة NaHCO3 (صودا الخبز)', ok: () => A('NaHCO3') >= 1},
     {t: 'أضف وحدة HCl', ok: () => A('HCl') >= 1},
     {t: 'اجمعهم وراقب الفوران', ok: () => RX('Baking soda + HCl')},
   ],
   quiz: [
     {q: 'الغاز المتصاعد؟', o: ['O2', 'CO2', 'H2', 'Cl2'], a: 1, why: 'NaHCO3 + HCl → NaCl + H2O + CO2'},
     {q: 'ليش العجين يرتفع مع صودا الخبز؟', o: ['لأن الغاز يتكون داخله فيرفعه', 'لأن الماء يتبخر فقط', 'لأن السكر يحترق', 'لأن الملح يذوب'], a: 0, why: 'فقاعات CO2 تنتفخ داخل العجين'},
     {q: 'الملح الناتج من التفاعل:', o: ['NaCl', 'NaOH', 'Na2O', 'NaH'], a: 0, why: 'كلوريد الصوديوم'},
   ]},
  {id: 'agcl', icon: '⬜', lvl: 'متوسط', title: 'راسب كلوريد الفضة', need: ['goggles', 'gloves'],
   goal: 'تكوّن راسب أبيض من خلط نترات الفضة مع كلوريد الصوديوم، وتشوف إن المادة تنترسب.',
   steps: [
     {t: 'أضف وحدتين AgNO3', ok: () => A('AgNO3') >= 2},
     {t: 'أضف وحدتين NaCl', ok: () => A('NaCl') >= 2},
     {t: 'اجمعهم وشوف الراسب', ok: () => RX('Silver chloride precipitate')},
   ],
   quiz: [
     {q: 'لون راسب AgCl:', o: ['أبيض', 'أسود', 'أصفر', 'أزرق'], a: 0, why: 'كلوريد الفضة أبيض'},
     {q: 'ليش نلبس قفازات مع AgNO3؟', o: ['لأنه يصبغ الجلد ويحرقه', 'لأنه ثقيل', 'لأنه بارد', 'ما فيه سبب'], a: 0, why: 'نترات الفضة تسبب بقع وحروق'},
     {q: 'نوع التفاعل:', o: ['ترسيب', 'احتراق', 'تحلل', 'تعادل'], a: 0, why: 'تكوّن مادة قليلة الذوبان'},
   ]},
];

function stepsOf(e) {
  const st = e.steps.slice();
  if (e.need.length) st.unshift({t: 'البس معدات الوقاية: ' + e.need.map(k => PPE_AR[k]).join('، '), ok: () => e.need.every(k => ppe[k])});
  return st;
}
function openExpPicker() {
  const cards = EXPS.map(e => {
    const best = HISTORY.filter(h => h.id === e.id).reduce((m, h) => Math.max(m, h.score), -1);
    return `<button class="btn expc" onclick="startExp('${e.id}')"><span class="ei">${e.icon}</span><span class="et"><b>${e.title}</b><br><small>${e.lvl} · ${e.goal}</small></span>${best >= 0 ? `<span class="eb">${best}/100</span>` : ''}</button>`;
  }).join('');
  openModal(`<div class="s-title">🎯 اختر تجربة</div><div class="s-text" style="margin-bottom:8px">كل تجربة لها هدف وخطوات وتقييم في النهاية (خطوات + سلامة + اختبار قصير).</div>${cards}
    <button class="btn" onclick="closeModal()">إغلاق</button>`);
}
function startExp(id) {
  const e = EXPS.find(x => x.id === id);
  if (!e) return;
  $('modal').style.display = 'none';
  accident = false; paused = false;
  parts = []; fx = []; flashes = []; drag = null; hazLog = [];
  safety = 100; violations = []; warned.clear();
  expRun = {e, steps: stepsOf(e), t0: performance.now(), rx0: EV.rx.length, ph0: EV.phase.length, add0: Object.assign({}, EV.added), done: [], finished: false, fin: 0};
  expRun.done = expRun.steps.map(() => false);
  logEl.innerHTML = `<div>🎯 بدأت تجربة <b>${e.title}</b>. اتبع الخطوات فوق المختبر.</div>`;
  $('expBar').style.display = 'block'; $('expBar').classList.remove('fold');
  renderExpBar();
}
function renderExpBar() {
  if (!expRun) return;
  const r = expRun, cur = r.done.indexOf(false);
  $('ebTitle').textContent = r.e.icon + ' ' + r.e.title;
  $('ebGoal').innerHTML = '<b>🎯 الهدف:</b> ' + r.e.goal;
  $('ebSteps').innerHTML = r.steps.map((s, i) => `<div class="st ${r.done[i] ? 'done' : i === cur ? 'cur' : ''}">${r.done[i] ? '✅' : i === cur ? '▶' : '○'} ${i + 1}. ${s.t}</div>`).join('');
}
function expTick(now) {
  if (!expRun || expRun.finished) return;
  const r = expRun;
  let changed = false;
  r.steps.forEach((s, i) => { if (!r.done[i] && s.ok()) { r.done[i] = true; changed = true; } });
  const secs = Math.round((performance.now() - r.t0) / 1000);
  $('ebTime').textContent = '⏱ ' + Math.floor(secs / 60) + ':' + String(secs % 60).padStart(2, '0');
  if (changed) renderExpBar();
  if (r.done.every(Boolean)) {
    r.fin += 0.5;
    if (r.fin >= 2) { r.finished = true; r.secs = secs; showQuiz(0, 0); }
  }
}
$('ebFold').onclick = () => $('expBar').classList.toggle('fold');
function quizList() { const q = expRun.e.quiz; return typeof q === 'function' ? q() : q; }
function showQuiz(i, correct) {
  const Q = expRun.qz || (expRun.qz = quizList());
  if (i >= Q.length) { expRun.correct = correct; return showReport(); }
  const q = Q[i];
  const opts = q.o.map((t, k) => ({t, k})).sort(() => Math.random() - 0.5);
  openModal(`<div class="s-title">📝 اختبار قصير (${i + 1}/${Q.length})</div><div class="s-text">${esc(q.q)}</div>` +
    opts.map(o => `<button class="btn opt" onclick="answerQ(${i},${correct},${o.k})">${esc(o.t)}</button>`).join(''));
}
function answerQ(i, correct, k) {
  const q = expRun.qz[i], ok = k === q.a;
  openModal(`<div class="s-title">${ok ? '✅ إجابة صحيحة' : '❌ إجابة غير صحيحة'}</div>
    <div class="s-text">${esc(q.q)}<br><b>الجواب:</b> ${esc(q.o[q.a])}<br>${esc(q.why)}</div>
    <button class="btn on" onclick="showQuiz(${i + 1},${correct + (ok ? 1 : 0)})">التالي ▶</button>`);
}
function showReport() {
  const r = expRun, e = r.e, Q = r.qz;
  const stepsPts = 40, safePts = Math.round(30 * safety / 100), quizPts = Math.round(30 * r.correct / Q.length);
  const score = stepsPts + safePts + quizPts;
  const grade = score >= 90 ? 'ممتاز 🏆' : score >= 75 ? 'جيد جداً 👍' : score >= 60 ? 'جيد 🙂' : 'حاول مرة ثانية 💪';
  const viol = violations.map(v => `${v.msg} (-${v.d})`);
  HISTORY.push({id: e.id, score, title: e.title});
  r.report = `تقرير تجربة: ${e.title}\nالهدف: ${e.goal}\nالدرجة: ${score}/100 (${grade})\nالخطوات: ${stepsPts}/40 · السلامة: ${safePts}/30 (${Math.round(safety)}%) · الاختبار: ${quizPts}/30 (${r.correct}/${Q.length})\nالزمن: ${r.secs} ثانية\n` +
    (viol.length ? 'أخطاء السلامة:\n- ' + viol.join('\n- ') : 'لا توجد أخطاء سلامة.');
  openModal(`<div class="s-title">📄 تقرير التجربة</div>
    <div class="rep"><b>${e.icon} ${e.title}</b><div class="score">${score}<small>/100</small></div><div>${grade}</div></div>
    <table class="tbl"><tr><td>الخطوات المنجزة</td><td>${stepsPts}/40</td></tr><tr><td>السلامة (${Math.round(safety)}%)</td><td>${safePts}/30</td></tr><tr><td>الاختبار (${r.correct}/${Q.length})</td><td>${quizPts}/30</td></tr><tr><td>الزمن</td><td>${r.secs} ثانية</td></tr></table>
    ${viol.length ? '<div class="s-text" style="margin-top:8px"><b>أخطاء السلامة:</b></div><ul class="vlist">' + viol.map(v => '<li>' + v + '</li>').join('') + '</ul>' : '<div class="s-text" style="color:#8fe3b0">🛡 ممتاز: ما سويت أي خطأ سلامة</div>'}
    <button class="btn" onclick="copyReport()">📋 انسخ التقرير</button> <button class="btn" onclick="startExp('${e.id}')">🔁 أعد التجربة</button>
    <button class="btn on" onclick="openExpPicker()">🎯 تجربة ثانية</button>`);
}
function copyReport() {
  const txt = expRun.report;
  const fallback = () => { const ta = document.createElement('textarea'); ta.value = txt; ta.style.cssText = 'width:100%;height:150px;margin-top:8px'; $('modalCard').appendChild(ta); ta.select(); };
  try { navigator.clipboard.writeText(txt).then(() => logEl.insertAdjacentHTML('afterbegin', '<div>📋 نسخت التقرير</div>'), fallback); } catch (err) { fallback(); }
}

// ---------- مصمم المواد والتفاعلات ----------
const CUSTOM = {species: [], rules: []};
function saveCustom() { try { localStorage.setItem('lab19_custom', JSON.stringify(CUSTOM)); } catch (err) { /* ما فيه تخزين */ } }
function refreshDock() {
  $('tabs').querySelectorAll('.tab').forEach(t => t.remove());
  buildTabs(); buildChips();
}
function registerSpecies(o) {
  const s = o.s;
  const ph = Object.assign({}, o.st === 's' ? PH_S : o.st === 'l' ? PH_L : PH_G);
  delete massCache[s];
  if (o.st === 'g') ph.up = molMass(s) < 29 ? 14 : -4;
  PHYS[s] = ph; COLOR[s] = o.color;
  INFO[s] = {ar: o.ar || s, f: s, st: {s: 'صلب', l: 'سائل', g: 'غاز'}[o.st], cat: 'مادة مضافة', warn: o.warn || 'مادة أضفتها أنت. تعامل معها بحذر.', en: null};
  if (o.mp !== undefined && o.bp !== undefined) { REAL.mpbp[s] = [o.mp, o.bp]; delete mpbpCache[s]; }
  for (const h of (o.haz || [])) SETS[h].add(s);
  let g = DOCK.find(x => x.k === 'custom');
  if (!g) { g = {k: 'custom', name: '⭐ مضافة', items: []}; DOCK.push(g); }
  if (!g.items.includes(s)) g.items.push(s);
  if (!DOCK[0].items.includes(s)) DOCK[0].items.push(s);
}
function addRule(o) {
  RULES.push(o);
  PAIRSET.add(o.A + '|' + o.B); PAIRSET.add(o.B + '|' + o.A);
}
function loadCustom() {
  let d = null;
  try { d = JSON.parse(localStorage.getItem('lab19_custom') || 'null'); } catch (err) { d = null; }
  if (!d) return;
  for (const o of d.species || []) { CUSTOM.species.push(o); registerSpecies(o); }
  for (const r of d.rules || []) { CUSTOM.rules.push(r); addRule(r); }
  if (CUSTOM.species.length) refreshDock();
}
const sideMerge = L => { const m = {}; for (const [s, n] of L) m[s] = (m[s] || 0) + n; return m; };
function parseEq(txt) {
  const sides = txt.split(/->|→|⟶|=>|=/);
  if (sides.length !== 2) return {err: 'اكتب المعادلة بهذا الشكل: 2 Na + 2 H2O -> 2 NaOH + H2'};
  const side = t => t.split('+').map(x => x.trim()).filter(Boolean).map(x => { const m = /^(\d*)\s*(\S+)$/.exec(x); return m ? [m[2], m[1] ? +m[1] : 1] : null; });
  const L = side(sides[0]), R = side(sides[1]);
  if (!L.length || !R.length || L.includes(null) || R.includes(null)) return {err: 'ما فهمت الصيغة. افصل بين المواد بعلامة +'};
  return {L: sideMerge(L), R: sideMerge(R)};
}
let eqDraft = null;
function openDesigner(tab) {
  tab = tab || 'rxn';
  const head = `<div class="s-title">🛠 صمّم مختبرك</div><div class="mtabs"><button class="tab ${tab === 'rxn' ? 'on' : ''}" onclick="openDesigner('rxn')">➕ تفاعل جديد</button><button class="tab ${tab === 'sub' ? 'on' : ''}" onclick="openDesigner('sub')">🧪 مادة جديدة</button></div>`;
  if (tab === 'rxn') {
    eqDraft = null;
    openModal(head + `<div class="s-text" style="margin-bottom:8px">اكتب معادلة بين مادتين. المختبر يتأكد أنها موزونة (عدد الذرات متساوي).</div>
      <input id="dEq" class="fld" dir="ltr" placeholder="2 Na + 2 H2O -> 2 NaOH + H2">
      <input id="dName" class="fld" placeholder="اسم التفاعل (اختياري)">
      <label class="chk"><input type="checkbox" id="dBurn"> يحتاج حرارة عشان يصير</label>
      <label class="chk"><input type="checkbox" id="dExo"> طارد للحرارة (يسخّن اللي حوله)</label>
      <div id="dOut"></div>
      <button class="btn" onclick="checkEq()">🔎 تحقق من الموازنة</button> <button class="btn on" id="dAdd" onclick="addEq()" disabled>➕ أضف التفاعل</button>
      <button class="btn" onclick="closeModal()">إغلاق</button>`);
  } else {
    openModal(head + `<div class="s-text" style="margin-bottom:8px">عرّف مادة جديدة بصيغتها وحالتها ولونها، وتظهر في قائمة المواد.</div>
      <input id="sF" class="fld" dir="ltr" placeholder="الصيغة مثل: KMnO4">
      <input id="sAr" class="fld" placeholder="الاسم بالعربي">
      <div class="row"><select id="sSt" class="fld"><option value="s">صلب</option><option value="l">سائل</option><option value="g">غاز</option></select>
      <input id="sC" type="color" value="#7ec8ff" class="fld col"></div>
      <div class="row"><input id="sMp" type="number" class="fld" placeholder="الانصهار °م" value="25"><input id="sBp" type="number" class="fld" placeholder="الغليان °م" value="100"></div>
      <label class="chk"><input type="checkbox" id="hT"> سام</label> <label class="chk"><input type="checkbox" id="hC"> أكّال</label>
      <label class="chk"><input type="checkbox" id="hF"> قابل للاشتعال</label> <label class="chk"><input type="checkbox" id="hW"> يتفاعل مع الماء</label>
      <div id="dOut"></div>
      <button class="btn on" onclick="addSub()">➕ أضف المادة</button> <button class="btn" onclick="closeModal()">إغلاق</button>`);
  }
}
function checkEq() {
  const r = parseEq($('dEq').value), out = $('dOut');
  eqDraft = null; $('dAdd').disabled = true;
  if (r.err) { out.innerHTML = `<div class="bad">${r.err}</div>`; return; }
  const Ls = Object.keys(r.L), Rs = Object.keys(r.R);
  if (Ls.length !== 2) { out.innerHTML = '<div class="bad">لازم يكون فيه مادتان مختلفتان في المتفاعلات (المختبر يتفاعل مادتين مع بعض).</div>'; return; }
  const tally = (m) => { const t = {}; for (const s in m) { const c = parseF(s); if (!c) return null; for (const e in c) t[e] = (t[e] || 0) + c[e] * m[s]; } return t; };
  const tl = tally(r.L), tr = tally(r.R);
  if (!tl || !tr) { out.innerHTML = '<div class="bad">إحدى الصيغ غير صحيحة (استعمل رموز العناصر مثل Na و Cl).</div>'; return; }
  const els = [...new Set([...Object.keys(tl), ...Object.keys(tr)])];
  const bal = els.every(e => (tl[e] || 0) === (tr[e] || 0));
  const rows = els.map(e => `<tr class="${(tl[e] || 0) === (tr[e] || 0) ? '' : 'badr'}"><td>${e}</td><td>${tl[e] || 0}</td><td>${tr[e] || 0}</td><td>${(tl[e] || 0) === (tr[e] || 0) ? '✓' : '✗'}</td></tr>`).join('');
  const unk = [...Ls, ...Rs].filter(s => !PHYS[s]);
  const unkHtml = unk.map((s, i) => `<div class="row unk" data-s="${esc(s)}"><b dir="ltr">${esc(s)}</b> مادة جديدة:
    <select class="fld u-st"><option value="s">صلب</option><option value="l">سائل</option><option value="g">غاز</option></select>
    <input type="color" class="fld col u-c" value="#cfe3ff"><input class="fld u-ar" placeholder="الاسم بالعربي"></div>`).join('');
  out.innerHTML = `<table class="tbl"><tr><th>العنصر</th><th>يسار</th><th>يمين</th><th></th></tr>${rows}</table>` +
    (bal ? '<div class="okm">✅ المعادلة موزونة</div>' : '<div class="bad">❌ المعادلة غير موزونة. عدّل المعاملات لين تتساوى الذرات.</div>') + unkHtml;
  if (bal) { eqDraft = {r, Ls, Rs}; $('dAdd').disabled = false; }
}
function addEq() {
  if (!eqDraft) return;
  const {r, Ls, Rs} = eqDraft;
  document.querySelectorAll('#dOut .unk').forEach(d => {
    const s = d.dataset.s;
    const o = {s, ar: d.querySelector('.u-ar').value.trim(), st: d.querySelector('.u-st').value, color: d.querySelector('.u-c').value, mp: undefined, bp: undefined, haz: []};
    if (o.st === 'g') { o.mp = -200; o.bp = -100; } else if (o.st === 'l') { o.mp = -20; o.bp = 150; } else { o.mp = 1100; o.bp = 2800; }
    CUSTOM.species.push(o); registerSpecies(o);
  });
  const [A1, B1] = Ls;
  const rule = {name: $('dName').value.trim() || $('dEq').value.trim(), A: A1, ca: r.L[A1], B: B1, cb: r.L[B1], prods: Rs.map(s => [s, r.R[s]]),
    burn: $('dBurn').checked, exo: $('dExo').checked};
  CUSTOM.rules.push(rule); addRule(rule); saveCustom(); refreshDock();
  logEl.insertAdjacentHTML('afterbegin', `<div>🛠 أضفت تفاعل جديد: <b>${esc(rule.name)}</b>. جرّبه: اجمع ${esc(A1)} مع ${esc(B1)}</div>`);
  closeModal();
}
function addSub() {
  const s = $('sF').value.trim(), out = $('dOut');
  if (!s || !parseF(s)) { out.innerHTML = '<div class="bad">الصيغة غير صحيحة. استعمل رموز العناصر مثل KMnO4</div>'; return; }
  if (PHYS[s]) { out.innerHTML = '<div class="bad">هذي المادة موجودة أصلاً في القائمة.</div>'; return; }
  const haz = []; if ($('hT').checked) haz.push('tox'); if ($('hC').checked) haz.push('cor'); if ($('hF').checked) haz.push('fla'); if ($('hW').checked) haz.push('wr');
  const o = {s, ar: $('sAr').value.trim(), st: $('sSt').value, color: $('sC').value, mp: parseFloat($('sMp').value), bp: parseFloat($('sBp').value), haz};
  if (isNaN(o.mp) || isNaN(o.bp)) { o.mp = undefined; o.bp = undefined; }
  CUSTOM.species.push(o); registerSpecies(o); saveCustom(); refreshDock(); selectEl(s);
  logEl.insertAdjacentHTML('afterbegin', `<div>🧪 أضفت مادة جديدة: <b>${esc(s)}</b> (${esc(INFO[s].ar)}). اضغط في المختبر لإضافتها</div>`);
  closeModal();
}
$('bExp').onclick = openExpPicker;


// ---------- تحديث الواجهة كل إطار ----------
let qAcc = 0, lastSafe = -1;
function uiTick(now, dt) {
  const s = Math.round(safety);
  if (s !== lastSafe) {
    lastSafe = s; $('safeTxt').textContent = 'السلامة ' + s + '%';
    const f = $('safeFill'); f.style.width = s + '%'; f.style.background = s > 60 ? '#3ad07a' : s > 30 ? '#f2b134' : '#e04b3a';
  }
  qAcc += dt;
  if (qAcc > 0.5) { qAcc = 0; if (!(IS_MOBILE && document.body.classList.contains('handon'))) qtyRender(); expTick(now); hudTick(); }
}
setTc(25);
syncPpe();
addRule({name: 'Magnesium burning (atoms)', A: 'Mg', ca: 2, B: 'O', cb: 2, prods: [['MgO', 2]], burn: true});
addRule({name: 'Water formation (atoms)', A: 'O', ca: 2, B: 'H2', cb: 2, prods: [['H2O', 2]], burn: false});
loadCustom();

// ---------- المعلومات: عمود جانبي بجنب المختبر ----------
(function () {
  const st = document.createElement('div'); st.id = 'stage';
  const room = $('room'); room.parentNode.insertBefore(st, room);
  st.appendChild(room);
  const bk = document.createElement('div'); bk.id = 'iBack'; bk.onclick = () => hideInfo();
  room.appendChild(bk); room.appendChild($('info'));
  $('iName').innerHTML = '<span class="i-ar">المعلومات</span>';
  $('iBody').innerHTML = '<div class="i-empty">اختر مادة من القائمة أو ضع عنصر في المختبر، وتظهر معلوماته هنا.</div>';
  $('iPhoto').innerHTML = ''; $('iWiki').textContent = '';
})();

// ================= v21: التحكم (ماوس/لمس أو كاميرا: يد أو يدين) =================
const HAND = {on: false, lmk: null, page: 0, starting: false, ms: 0, noSince: 0, cMsg: '', cSince: 0, intro: 0};
const mkF = () => ({init: false, x: 0, dx: 0, t: 0});
const HANDS = [0, 1].map(i => ({id: i, col: ['#ffd38a', '#7fe7ff'][i], colOn: ['#4cff8a', '#ff7fd5'][i], dot: ['🟡', '🔵'][i],
  lm: null, has: false, cx: 0, cy: 0, sx: 0, sy: 0, pinch: false, held: null, act: null, btn: null, sl: null,
  t0: 0, moved: 0, seen: 0, infoDone: false, fx: mkF(), fy: mkF(), hist: []}));
const HAND_LINES = [[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[17,18],[18,19],[19,20],[0,17]];
const HELP_GROUPS = [
  ['🤏 القرصة (ضم الإبهام والسبابة)', [
    ['🤏', '<b>على عنصر</b> = تمسكه وتحركه'],
    ['📚', '<b>على عنصر من القائمة</b> = ينزل ويمسكه'],
    ['⏳', '<b>مطولة ثانية</b> = معلوماته'],
    ['🚀', '<b>افتح أصابعك بسرعة وانت تحرك</b> = يطير'],
    ['✕', '<b>على الخلفية أو ✕</b> = تقفل النافذة']]],
  ['✋ إيماءات (يدك مفتوحة، بدون قرصة)', [
    ['✌️', '<b>النصر</b> = تصنع العنصر المختار'],
    ['🤞', '<b>أصابع متقاطعة</b> = تسخين'],
    ['🤟', '<b>إصبع صغير + سبابة + إبهام</b> = تبريد'],
    ['👍', '<b>إبهام فوق</b> = الحرارة عادية'],
    ['🔫', '<b>مسدس</b> (ثبّته نص ثانية) = يقتل العنصر']]],
  ['🙌 أخرى', [
    ['🙌', '<b>يدين</b> = كل يد تمسك عنصر لحالها'],
    ['🛡', '<b>ارفع يدك فوق</b> = توصل الأدوات والوقايات']]]];
const TIPS = ['📏 يدك على بعد 40–60 سم، وتبان كاملة داخل النافذة الصغيرة.',
  '✋ باطن الكف للكاميرا، والأصابع مفتوحة وما يغطي بعضها.',
  '💡 الإضاءة قدامك مو خلفك، وخلفية بسيطة.',
  '🎯 ثبّت المؤشر على العنصر ثانية وبعدين اقرص (الحلقة تصير خضراء).',
  '🐢 حرّك يدك ببطء وبمسافة قصيرة.',
  '🫳 بعد ما تفك القرصة، الإيماءات تتوقف نص ثانية عشان ما تتداخل مع فتح الأصابع.',
  '🔁 لو ضاعت اليد: ابعد شوي أو زد الإضاءة وتأكد إن العدسة نظيفة.'];
const TIPS_HTML = '<details class="tips-d"><summary>💡 نصايح عشان تستجيب أحسن</summary><ul>' + TIPS.map(t => '<li>' + t + '</li>').join('') + '</ul></details>';
function helpHTML() {
  return HELP_GROUPS.map(([t, rows]) => '<div class="hg"><div class="hg-t">' + t + '</div><div class="hg-b">' +
    rows.map(([i, x]) => '<div class="g"><i>' + i + '</i><span>' + x + '</span></div>').join('') + '</div></div>').join('');
}
var CAM = {reach: '0.70', smooth: '1.4', pinch: '0', bones: true, gest: true};
const c01 = v => Math.max(0, Math.min(1, v));
// فلتر One-Euro: ثابت لما اليد بطيئة، وسريع الاستجابة لما تتحرك بسرعة
function oeStep(f, x, t) {
  if (!f.init) { f.init = true; f.x = x; f.dx = 0; f.t = t; return x; }
  const dt = Math.max(1e-3, t - f.t); f.t = t;
  const al = cut => 1 / (1 + 1 / (6.283 * cut) / dt);
  f.dx += al(1.0) * ((x - f.x) / dt - f.dx);
  f.x += al(+CAM.smooth + 7 * Math.abs(f.dx)) * (x - f.x);
  return f.x;
}
(function () {
  const css = document.createElement('style');
  css.textContent = `
  #hcv { position: fixed; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 60; }
  #hvid { position: absolute; bottom: 34px; inset-inline-end: 8px; width: 150px; border-radius: 12px; transform: scaleX(-1);
          opacity: .85; z-index: 4; display: none; border: 2px solid rgba(255,255,255,.35); background: #000; }
  body.mobile #hvid { width: 84px; }
  #hvid:not(.live) { opacity: 0 !important; pointer-events: none; }
  #hstat { position: absolute; top: 8px; left: 50%; transform: translateX(-50%); z-index: 6; display: none; padding: 6px 16px;
           border-radius: 999px; background: rgba(10,16,34,.88); color: #e8ecf7; font-size: 13px; font-weight: 700;
           border: 1px solid rgba(120,150,220,.35); white-space: nowrap; }
  #hstat.err { display: block !important; background: #4a1212; border-color: #ff5a4a; white-space: normal; max-width: 92%; text-align: center; }
  body.handon #hvid, body.handon #hstat { display: block; }
  #modeSw { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
  #modeSw .ml { font-size: 13px; color: #aab3cc; white-space: nowrap; }
  body.handon #hint, body.handon #dock { display: none !important; }
  body.mobile.handon #qty, body.mobile.handon #log, body.mobile.handon #expBar, body.mobile.handon #cams { display: none !important; }
  body.mobile.handon { padding: 2px 4px 6px; }
  body.mobile.handon #badge, body.mobile.handon #count, body.mobile.handon #safeBtn { display: none !important; }
  body.mobile.handon #modeSw .ml { display: none; }
  /* الجوال: كل الأدوات والوقاية والتحكم مع بعض فوق (مثل الكمبيوتر)، أزرار صغيرة */
  body.mobile #mbar { order: 1; display: flex; flex-direction: column; gap: 4px; padding: 5px; margin-bottom: 5px; border-radius: 12px;
                      background: rgba(20,30,60,.92); border: 1px solid rgba(120,150,220,.25); }
  body.mobile #mbody { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 5px; }
  body.mobile #mbar #top, body.mobile #mbar #tools { display: contents !important; }
  body.mobile #mbar .btn { padding: 4px 7px !important; font-size: 11.5px !important; border-radius: 9px; }
  body.mobile #mbar #tools .grp { display: flex; gap: 4px; flex-wrap: nowrap; align-items: center; }
  body.mobile #mbar #tools .lab { display: none; }
  body.mobile #mbar #modeSw { gap: 4px; flex-wrap: nowrap; }
  body.mobile #mbar .slider { font-size: 11.5px; gap: 4px; }
  body.mobile #mbar input[type=range] { width: 80px; }
  body.mobile #mbar #safeBox { min-width: 84px; font-size: 11px; }
  #mrow { display: none; gap: 4px; align-items: stretch; }
  body.mobile.handon #mrow { display: flex; }
  #mrow #hpal { flex: 1 1 auto; min-width: 0; }
  /* صفحة المعلومات والاختصارات بالجوال: تغطي المختبر كامل، مضغوطة، وعنوانها ثابت */
  body.mobile #hhelp { top: 0 !important; left: 0 !important; transform: none !important; width: 100% !important;
                       height: 100% !important; max-height: none !important; border-radius: 14px !important; }
  /* بطاقة المعلومات بالجوال: صغيرة تحت بالمختبر، ما تغطيه ولا تعتّمه */
  body.mobile #info { top: auto !important; bottom: 6px !important; left: 6px !important; right: 6px !important; transform: none !important;
                      width: auto !important; height: auto !important; max-height: 40% !important; border-radius: 14px !important; }
  body.mobile #info .i-top, body.mobile #info #iAdd { display: none !important; }
  body.mobile #iBack { background: transparent; }
  body.mobile #info .i-head { position: sticky; top: 0; z-index: 6; background: #10182e; flex-direction: row; align-items: center; padding: 6px 52px 6px 10px; min-height: 40px; }
  body.mobile #info #iName { flex-direction: row; align-items: center; flex-wrap: wrap; gap: 8px; }
  body.mobile #info .i-ar { font-size: 18px; }
  body.mobile #info .i-top { height: 84px; }
  body.mobile #info #iAvatar { width: 64px; height: 64px; }
  body.mobile #info.has-photo #iAvatar { width: 44px; height: 44px; }
  body.mobile #info #iBody { padding: 6px 10px 2px; font-size: 12.5px; line-height: 1.5; }
  body.mobile #info #iClose { width: 36px !important; height: 36px !important; top: 4px !important; font-size: 16px !important; }
  body.mobile #info .i-grid { gap: 6px; margin-bottom: 8px; }
  body.mobile #info .i-stat { padding: 6px 8px; }
  body.mobile #info #iWiki { padding: 2px 12px 8px; font-size: 12px; line-height: 1.7; }
  body.mobile #info #iAdd { width: calc(100% - 24px); margin: 0 12px 12px; padding: 12px; }
  body.mobile #ebFold { display: none !important; }
  body.mobile #expBar:has(#ebTitle:empty) { display: none !important; }   /* شريط التجارب الفاضي ياخذ مساحة بدون فايدة */
  body.mobile #safeBtn { display: none !important; }   /* السهم ما له فايدة بالجوال: الشريط دايم مفتوح */
  body.mobile #hhelp .hh-f { position: sticky; bottom: -16px; background: #101830; padding: 8px 0 4px; }
  #hhelp { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: min(560px, 94%); max-height: calc(100% - 16px);
           overflow: auto; display: none; z-index: 70; background: rgba(16,24,46,.98); border: 1px solid rgba(120,150,220,.3);
           border-radius: 18px; padding: 16px; box-shadow: 0 24px 70px rgba(0,0,0,.65); }
  #hhelp.show { display: block; }
  #hhelp .hh-t { font-size: 18px; font-weight: 800; color: #fff; margin-bottom: 10px; padding-inline-end: 56px; }
  #hhelp .hg { margin-bottom: 12px; }
  #hhelp .hg-t { font-size: 13px; font-weight: 800; color: #ffd38a; margin-bottom: 6px; }
  #hhelp .hg-b { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 6px; }
  #hhelp .g { display: flex; gap: 10px; align-items: center; padding: 8px 10px; font-size: 13.5px; line-height: 1.5; color: #e8ecf7;
              background: rgba(30,42,78,.7); border: 1px solid rgba(120,150,220,.2); border-radius: 12px; }
  #hhelp .g i { font-style: normal; font-size: 24px; }
  #hhelp .g b { color: #ffd38a; }
  #hhelp .tips-d { margin: 4px 0 10px; color: #d7def2; font-size: 13px; }
  #hhelp .tips-d summary { cursor: pointer; font-weight: 800; color: #ffd38a; padding: 6px 0; }
  #hhelp .tips-d ul { margin: 4px 0 0; padding-inline-start: 20px; line-height: 1.9; }
  #hhelp .hh-f { display: flex; gap: 8px; flex-wrap: wrap; }
  #hhelp .hh-f .btn { flex: 1 1 140px; height: 54px; font-size: 15px; font-weight: 800; }
  #hhelp #hhOk { background: #2f8f5b; color: #fff; border: none; }
  #hhelp #hhClose { position: absolute; top: 10px; inset-inline-end: 10px; width: 46px; height: 46px; border-radius: 50%; padding: 0;
                    font-size: 20px; background: rgba(255,90,60,.92); color: #fff; border: none; }
  #hpal { display: none; flex: 0 0 204px; flex-direction: column; gap: 7px; align-self: stretch; overflow-y: auto; }
  #hpal .hgrid { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; align-content: start; }
  #hpal .hrow { display: flex; gap: 7px; }
  #hpal .hrow .hnav { flex: 1 1 0; height: 54px; min-width: 0; }
  body.handon #hpal { display: flex; }
  #hpal .hchip { height: 60px; border: none; border-radius: 14px; cursor: pointer; font-family: inherit; padding: 4px;
                 box-shadow: 0 3px 8px rgba(0,0,0,.4); transition: transform .1s; }
  #hpal .hchip b { display: block; font-size: 20px; line-height: 1.2; }
  #hpal .hchip small { display: block; font-size: 10.5px; opacity: .9; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
  #hpal .hnav { height: 52px; background: rgba(30,42,78,.95); color: #fff; font-size: 14px; font-weight: 700; border: 1px solid rgba(120,150,220,.3); }
  #hpal .hgrp { height: 60px; background: #2a3b72; font-size: 12.5px; white-space: normal; }
  #hpal .hov { outline: 3px solid #fff; transform: scale(1.06); }
  body.mobile #hpal { flex-direction: row; flex: none; gap: 4px; overflow: visible; }
  body.mobile #hpal .hchip { height: 42px; flex: 1 1 0; min-width: 0; padding: 2px; border-radius: 10px; }
  body.mobile #hpal .hchip b { font-size: 16px; }
  body.mobile #hpal .hchip small { font-size: 9.5px; }
  body.mobile #hpal .hnav, body.mobile #hpal .hgrp { height: 42px; font-size: 10.5px; white-space: normal; padding: 2px; }
  #hmsg { display: none; min-height: 0; }
  body.mobile.handon #hmsg { display: block; }
  body.mobile #hmsg #hstat, body.mobile #hmsg #hcoach { position: static; transform: none; max-width: none; width: 100%; box-sizing: border-box;
       padding: 3px 10px; border-radius: 9px; font-size: 11.5px; line-height: 1.5; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  body.mobile #hmsg #hstat { border: none; background: rgba(10,16,34,.55); }
  body.mobile #hmsg #hcoach.show ~ #hstat { display: none !important; }      /* التنبيه يحل محل الحالة بنفس السطر */
  body.mobile #hmsg #hcoach { margin-bottom: 0; }
  #hcoach { position: absolute; top: 46px; left: 50%; transform: translateX(-50%); z-index: 6; display: none; padding: 7px 14px;
            border-radius: 12px; background: rgba(110,72,0,.94); color: #fff3d6; border: 1px solid #ffd38a; font-size: 13px;
            font-weight: 700; max-width: 92%; text-align: center; line-height: 1.6; }
  body.handon #hcoach.show { display: block; }
  button.hov, .tab.hov { outline: 3px solid #fff; }
  input[type=range].hov { outline: 3px solid #fff; outline-offset: 4px; }
  `;
  document.head.appendChild(css);
  const cvs = document.createElement('canvas'); cvs.id = 'hcv'; document.body.appendChild(cvs);
  const v = document.createElement('video'); v.id = 'hvid'; v.muted = true; v.playsInline = true; $('room').appendChild(v);
  const stt = document.createElement('div'); stt.id = 'hstat'; $('room').appendChild(stt);
  const co = document.createElement('div'); co.id = 'hcoach'; $('room').appendChild(co); HAND.coach = co;
  const pal = document.createElement('div'); pal.id = 'hpal';
  if (IS_MOBILE) {                                                   // الجوال: كل شي بشريط واحد فوق
    const mb = document.createElement('div'); mb.id = 'mbar';
    const mbody = document.createElement('div'); mbody.id = 'mbody';
    const mrow = document.createElement('div'); mrow.id = 'mrow';
    document.body.insertBefore(mb, $('top')); mbody.append($('top'), $('tools')); mrow.append(pal); mb.append(mbody, mrow);
  } else $('stage').insertBefore(pal, $('stage').firstChild);
  // نافذة الاختصارات (بالنص، تنقفل بـ ✕ أو بالضغط على الخلفية)
  const hh = document.createElement('div'); hh.id = 'hhelp';
  hh.innerHTML = '<button class="btn" id="hhClose" aria-label="إغلاق">✕</button><div class="hh-t">🖐️ اختصارات اليد</div>' + helpHTML() + TIPS_HTML +
    '<div class="hh-f"><button class="btn" id="hhOk">✓ فهمت، سكّر</button><button class="btn" id="hhAuto"></button></div>';
  $('room').appendChild(hh);
  const autoOn = () => { try { return localStorage.getItem('labHelpAuto') !== '0'; } catch (e) { return true; } };
  const paintAuto = () => { $('hhAuto').textContent = autoOn() ? '🔕 لا تطلع تلقائياً' : '🔔 اطلع تلقائياً'; };
  $('hhClose').onclick = $('hhOk').onclick = () => hideInfo();
  $('hhAuto').onclick = () => { try { localStorage.setItem('labHelpAuto', autoOn() ? '0' : '1'); } catch (e) { /* التخزين غير متاح */ } paintAuto(); };
  paintAuto(); HAND.autoHelp = autoOn;
  addEventListener('keydown', e => { if (e.key === 'Escape' && hh.classList.contains('show')) hideInfo(); });
  // اختيار طريقة التحكم
  const sw = document.createElement('div'); sw.id = 'modeSw';
  sw.innerHTML = '<span class="ml">🎮 التحكم:</span><button class="btn mb" data-m="mouse">🖱️ ' + (IS_MOBILE ? 'ماوس' : 'ماوس / لمس') + '</button>' +
                 '<button class="btn mb" data-m="cam">🖐️ ' + (IS_MOBILE ? 'يد' : 'كاميرا (يد/يدين)') + '</button><button class="btn" id="hHelp">❓' + (IS_MOBILE ? '' : ' الاختصارات') + '</button>';
  $('top').insertBefore(sw, $('top').firstChild);
  sw.querySelectorAll('.mb').forEach(b => { b.onclick = () => setMode(b.dataset.m); });
  $('hHelp').onclick = () => showHandHelp();
  HAND.vid = v; HAND.cvs = cvs; HAND.stat = stt; HAND.pal = pal;
  if (IS_MOBILE && $('mbar')) {                                       // الجوال: الحالة والتنبيه بسطر رفيع داخل الشريط العلوي (مو فوق المختبر)
    const wrap = document.createElement('div'); wrap.id = 'hmsg'; wrap.append(co, stt); $('mbar').insertBefore(wrap, $('mrow'));
  }
})();
function showHandHelp() { const hh = $('hhelp'); hh.classList.add('show'); hh.scrollTop = 0; $('iBack').classList.add('show'); }
function hStat(t) { HAND.stat.textContent = t; }
function syncMode() {
  const cam = HAND.on || HAND.starting;
  document.querySelectorAll('#modeSw .mb').forEach(b => b.classList.toggle('on', (b.dataset.m === 'cam') === cam));
}
function setMode(m) {
  try { localStorage.setItem('labMode', m); } catch (e) { /* التخزين غير متاح */ }
  if (m === 'cam') handStart(); else handStop();
  syncMode();
}
syncMode();

// ---------- مكتبة العناصر الكبيرة ----------
function hpalRender() {
  const pal = HAND.pal, g = DOCK[activeGroup], per = IS_MOBILE ? 5 : 10, pages = Math.max(1, Math.ceil(g.items.length / per));
  HAND.page = Math.max(0, Math.min(pages - 1, HAND.page));
  pal.innerHTML = '';
  const nav = (parent, cls, txt, fn) => { const x = document.createElement('button'); x.className = 'hchip hnav ' + cls; x.textContent = txt; x.onclick = fn; parent.appendChild(x); };
  const grp = () => nav(pal, 'hgrp', (IS_MOBILE ? '' : '📂 ') + g.name, () => {
    activeGroup = (activeGroup + 1) % DOCK.length; HAND.page = 0;
    [...$('tabs').querySelectorAll('.tab')].forEach((x, j) => x.classList.toggle('on', j === activeGroup));
    buildChips(); hpalRender();
  });
  const chips = parent => g.items.slice(HAND.page * per, HAND.page * per + per).forEach(s => {
    const d = INFO[s] || {ar: s}, col = COLOR[s] || '#dddddd';
    const c = document.createElement('button'); c.className = 'hchip'; c.dataset.s = s;
    c.innerHTML = '<b></b><small></small>'; c.firstChild.textContent = s; c.lastChild.textContent = d.ar || s;
    c.style.background = col; c.style.color = textOn(col); c.onclick = () => selectEl(s);
    parent.appendChild(c);
  });
  if (IS_MOBILE) {                                                   // الجوال: صف واحد مثل قبل
    grp(); chips(pal);
    nav(pal, '', '⏭ ' + (HAND.page + 1) + '/' + pages, () => { HAND.page = (HAND.page + 1) % pages; hpalRender(); });
    return;
  }
  grp();                                                             // الكمبيوتر: عمودين، 10 عناصر بالصفحة، والتنقل تحت
  const grid = document.createElement('div'); grid.className = 'hgrid'; chips(grid); pal.appendChild(grid);
  const row = document.createElement('div'); row.className = 'hrow';
  nav(row, '', '▲ السابق', () => { HAND.page--; hpalRender(); });
  nav(row, '', 'التالي ▼ ' + (HAND.page + 1) + '/' + pages, () => { HAND.page++; hpalRender(); });
  pal.appendChild(row);
}
hpalRender();

// ---------- الكاميرا والمكتبة ----------
async function handStart() {
  if (HAND.on || HAND.starting) return;
  HAND.starting = true; syncMode(); HAND.stat.classList.remove('err');
  document.body.classList.add('handon'); hStat('⏳ جاري تشغيل الكاميرا…');
  try {
    const stream = await navigator.mediaDevices.getUserMedia({video: {width: {ideal: IS_MOBILE ? 480 : 640}, height: {ideal: IS_MOBILE ? 360 : 480}, frameRate: {ideal: 60}, facingMode: 'user'}, audio: false});
    HAND.vid.srcObject = stream; await HAND.vid.play(); HAND.vid.classList.toggle('live', HAND.vid.videoWidth > 0);
    if (!HAND.lmk) {
      hStat('⏳ تحميل مكتبة اليد (أول مرة بس)…');
      const base = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14';
      const mp = await import(base + '/vision_bundle.mjs');
      const fs = await mp.FilesetResolver.forVisionTasks(base + '/wasm');
      const opts = d => ({baseOptions: {modelAssetPath: 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task', delegate: d},
                          runningMode: 'VIDEO', numHands: 2, minHandDetectionConfidence: 0.5, minHandPresenceConfidence: 0.4, minTrackingConfidence: 0.4});
      try { HAND.lmk = await mp.HandLandmarker.createFromOptions(fs, opts('GPU')); }
      catch (e) { HAND.lmk = await mp.HandLandmarker.createFromOptions(fs, opts('CPU')); }
    }
    HAND.on = true; HAND.intro = performance.now() + 7000; hStat('🖐️ ارفع يدك (أو يديك) قدام الكاميرا'); handKick();
    if (HAND.autoHelp && HAND.autoHelp()) showHandHelp();
  } catch (e) {
    const denied = e && (e.name === 'NotAllowedError' || e.name === 'SecurityError');
    document.body.classList.remove('handon'); handCloseCam();
    hStat(denied ? '⚠️ الكاميرا ممنوعة: اسمح لها من القفل جنب الرابط (والصفحة لازم https أو localhost)'
                 : '⚠️ ما اشتغلت: ' + ((e && e.message) || e) + ' — تأكد من الإنترنت والكاميرا');
    HAND.stat.classList.add('err'); setTimeout(() => HAND.stat.classList.remove('err'), 9000);
  }
  HAND.starting = false; syncMode(); setTimeout(fitRoom, 80);
}
function handCloseCam() {
  HAND.vid.classList.remove('live');
  const s = HAND.vid.srcObject; if (s) s.getTracks().forEach(t => t.stop()); HAND.vid.srcObject = null;
}
function handStop() {
  HANDS.forEach(handLost);
  HAND.on = false; handCloseCam();
  document.body.classList.remove('handon'); hideInfo(); syncMode(); setTimeout(fitRoom, 80);
}

// ---------- الإحداثيات: اليد تغطي من شريط الأدوات فوق إلى أسفل المختبر ----------
function handRegion() {
  const s = $('stage').getBoundingClientRect(), t = ($('mbar') || $('top')).getBoundingClientRect();
  return {left: s.left, right: s.right, top: Math.min(t.top, s.top), bottom: s.bottom};
}
function handMap(mx, my) {
  const R = handRegion();
  return {x: R.left + c01((mx - 0.5) / +CAM.reach + 0.5) * (R.right - R.left), y: R.top + c01((my - 0.5) / (+CAM.reach - 0.10) + 0.5) * (R.bottom - R.top)};
}
function handPoint(lm) {
  const mx = 1 - (lm[4].x + lm[8].x) / 2, my = (lm[4].y + lm[8].y) / 2, m = handMap(mx, my);   // مرآة
  return {lm, mx, my, tx: m.x, ty: m.y};
}
function labXY(cx, cy) {
  const r = cv.getBoundingClientRect();
  return {x: (cx - r.left) * (cv.width / r.width), y: (cy - r.top) * (cv.height / r.height),
          inside: cx >= r.left && cx <= r.right && cy >= r.top && cy <= r.bottom};
}
function nearestPart(x, y) {
  let best = null, bd = 1e9;
  for (const p of parts) {
    if (p.dead || p === drag) continue;
    const d = p.kind === 'box' ? Math.max(Math.abs(x - p.x), Math.abs(y - p.y)) - BOX : Math.hypot(x - p.x, y - p.y) - rad(p);
    if (d < 52 && d < bd) { bd = d; best = p; }
  }
  return best;
}
function handGrab(H, p) {
  for (const O of HANDS) if (O !== H && O.held === p) {              // نقل مباشر من اليد الثانية بدون ما ينفك
    O.held = null; O.act = 'none'; O.infoDone = true;
  }
  p.hd = true; p.hc = H.colOn; p.vx = 0; p.vy = 0; p.thr = 0; handleTouch(p); H.held = p; H.trail = []; H.tx = undefined;
}
// سرعة الرمي: من حركة الكف (مو مؤشر الأصابع) قبل لحظة بداية الفتح. تدمج المتوسط مع أسرع قفزة
function velFrom(arr, onset, pos) {
  const hs = arr.filter(h => h.t >= onset - 170 && h.t <= onset + 10);
  if (hs.length < 2) return null;
  const pts = hs.map(h => ({t: h.t, ...pos(h)}));
  const a = pts[0], b = pts[pts.length - 1], dt = (b.t - a.t) / 1000;
  if (dt < 0.03) return null;
  let best = null, bs = 0;
  for (let i = 1; i < pts.length; i++) {
    const d = (pts[i].t - pts[i - 1].t) / 1000; if (d < 0.01) continue;
    const vx = (pts[i].x - pts[i - 1].x) / d, vy = (pts[i].y - pts[i - 1].y) / d, sp = Math.hypot(vx, vy);
    if (sp > bs) { bs = sp; best = {x: vx, y: vy}; }
  }
  const avg = {x: (b.x - a.x) / dt, y: (b.y - a.y) / dt};
  return best ? {x: avg.x * 0.6 + best.x * 0.4, y: avg.y * 0.6 + best.y * 0.4} : avg;
}
function handThrowVel(H, onset) {
  const v1 = velFrom(H.hist, onset, h => labXY(h.px, h.py));                // الكف
  const v2 = velFrom(H.trail || [], onset, h => ({x: h.x, y: h.y}));         // العنصر نفسه
  const m = v => v ? Math.hypot(v.x, v.y) : 0;
  return m(v1) >= m(v2) ? v1 : v2;
}
const THROW_GAIN = 2.4, THROW_MIN = 520, THROW_DEAD = 90;
function handDrop(H, vel) {
  const p = H.held;
  if (p) {
    p.hd = false;
    if (!p.dead) {
      if (vel) { p.vx = vel.x; p.vy = vel.y; p.thr = 1.6; }
      else { p.vx *= 0.3; p.vy *= 0.3; }
    }
  }
  H.held = null;
}
function handSlider(H) {
  const s = H.sl, r = s.getBoundingClientRect(), fx = c01((H.cx - r.left) / r.width);
  const f = getComputedStyle(s).direction === 'rtl' ? 1 - fx : fx;
  const mn = +s.min, mx = +s.max, st = +s.step || 1;
  const v = Math.max(mn, Math.min(mx, Math.round((mn + f * (mx - mn)) / st) * st));
  if (+s.value !== v) { s.value = v; s.dispatchEvent(new Event('input', {bubbles: true})); }
}
function openHandModal() { return ['info', 'hhelp'].map($).find(e => e && e.classList.contains('show')); }

// ---------- القرصة: بداية / حركة / نهاية (لكل يد لحالها) ----------
function handPinchStart(H) {
  const now = performance.now();
  H.pinch = true; H.t0 = now; H.moved = 0;
  H.held = null; H.act = null; H.btn = null; H.sl = null; H.infoDone = false;
  // موضع المؤشر قبل ما تضم أصابعك بلحظة (الضم نفسه يحرك المؤشر شوي)
  const old = H.hist.find(h => now - h.t < 120), px = old ? old.cx : H.cx, py = old ? old.cy : H.cy;
  H.sx = px; H.sy = py;
  const el = document.elementFromPoint(px, py), pt = labXY(px, py), m = openHandModal();
  if (m) {                                                           // نافذة مفتوحة: قرصة برّاها أو على ✕ تقفلها
    if (!el || !el.closest('#' + m.id)) { hideInfo(); H.act = 'none'; return; }
    const ib = el.closest('button'); H.act = ib ? 'btn' : 'none'; H.btn = ib; return;
  }
  let chip = el && el.closest('.hchip');
  if (chip || (el && el.closest('#hpal'))) {                       // نفس الحرف قريب من جاره (H و He): خذ اللي كان تحت المؤشر أطول وقت
    const votes = new Map();
    for (const h of H.hist) {
      if (now - h.t > 350 || now - h.t < 40) continue;
      const e2 = document.elementFromPoint(h.cx, h.cy), c2 = e2 && e2.closest('.hchip');
      if (c2) votes.set(c2, (votes.get(c2) || 0) + 1);
    }
    let bv = 0; votes.forEach((v, c) => { if (v > bv) { bv = v; chip = c; } });
  }
  if (!chip && el && el.closest('#hpal')) {                          // قرصة بفراغ بين الأزرار: خذ أقرب عنصر
    let bd = 60; HAND.pal.querySelectorAll('.hchip[data-s]').forEach(c => { const r = c.getBoundingClientRect(), d = Math.hypot(px - (r.left + r.right) / 2, py - (r.top + r.bottom) / 2); if (d < bd) { bd = d; chip = c; } });
  }
  if (chip && chip.dataset.s) {                                      // أخذ عنصر من المكتبة: ينزل ويمسكه
    const s = chip.dataset.s, before = parts.length;
    selectEl(s);
    if (addUnit(s, clampX(pt.x), clampY(pt.y)) && parts.length > before) handGrab(H, parts[parts.length - 1]);
    H.act = 'take'; return;
  }
  const sl = el && el.closest('input[type=range]');
  if (sl) { H.act = 'slider'; H.sl = sl; handSlider(H); return; }
  const b = el && el.closest('button, .tab');
  if (b) { H.act = 'btn'; H.btn = b; return; }
  const p = pt.inside ? nearestPart(pt.x, pt.y) : null;
  if (p) { handGrab(H, p); H.act = 'grab'; } else H.act = pt.inside ? 'tap' : 'none';
}
function handPinchMove(H) {
  H.moved = Math.max(H.moved, Math.hypot(H.cx - H.sx, H.cy - H.sy));
  if (H.act === 'slider' && H.sl) { handSlider(H); return; }
  if (!H.held && H.act === 'tap' && (H.moved > 10 || performance.now() - H.t0 < 350)) {                  // قرصة وانت تسحب فوق عنصر: يمسكه
    const pt0 = labXY(H.cx, H.cy), q = pt0.inside ? nearestPart(pt0.x, pt0.y) : null;
    if (q) { handGrab(H, q); H.act = 'grab'; }
  }
  const p = H.held;
  if (!p) return;
  if (p.dead || !parts.includes(p)) { p.hd = false; H.held = null; return; }
  const pt = labXY(H.cx, H.cy), r = rad(p);
  const nx = Math.max(r, Math.min(W - r, pt.x)), ny = Math.max(r, Math.min(FLOOR - r, pt.y));
  p.vx = 0; p.vy = 0; H.tx = nx; H.ty = ny;                         // الهدف بس: العنصر يمشي له بسلاسة كل فريم (handSmoothTick)
  (H.trail = H.trail || []).push({t: performance.now(), x: nx, y: ny}); while (H.trail.length && performance.now() - H.trail[0].t > 450) H.trail.shift();
  contactMerge(p);
  if (H.act === 'grab' && H.moved < 18 && !H.infoDone && performance.now() - H.t0 > 1000) {
    H.infoDone = true; const s = p.s; handDrop(H); showInfo(s);          // قرصة مطولة = معلومات
  }
}
function handSmoothTick(dt) {
  const a = 1 - Math.exp(-dt / 0.025);                              // نعومة قصيرة: حركة سلسة بدون تأخير ملحوظ
  for (const H of HANDS) {
    if (!H.has) { H.dx = undefined; continue; }
    if (H.dx === undefined) { H.dx = H.cx; H.dy = H.cy; }
    H.dx += (H.cx - H.dx) * a; H.dy += (H.cy - H.dy) * a;
    const p = H.held;
    if (p && H.pinch && H.tx !== undefined && !p.dead) {
      p.x += (H.tx - p.x) * a; p.y += (H.ty - p.y) * a; p.vx = 0; p.vy = 0;
      contactMerge(p);
    }
  }
}
function handPinchEnd(H, tEnd) {
  H.pinch = false; H.gQuiet = performance.now() + 500;
  const dt = performance.now() - H.t0, p = H.held;
  if (H.act === 'btn' && H.moved < 40 && H.btn) H.btn.click();
  else if (H.act === 'grab' && dt < 500 && H.moved < 18 && p) selectEl(p.s);
  let vel = null;
  if (p && (H.act === 'grab' || H.act === 'take')) {
    // لحظة بداية الفتح = آخر لحظة كانت القرصة ثابتة (أو آخر مرة شفنا اليد لو ضاعت من الكاميرا)
    let onset = tEnd || performance.now() - 80;
    if (!tEnd) { const dh = H.dh || []; for (let i = dh.length - 1; i >= 0; i--) if (dh[i].d < 0.42) { onset = dh[i].t; break; } }
    vel = handThrowVel(H, onset);
    if (vel) {
      const sp = Math.hypot(vel.x, vel.y);
      if (sp < THROW_DEAD) vel = null;                                 // حركة صغيرة = نزول عادي
      else { const k = Math.max(THROW_GAIN, THROW_MIN / sp), sp2 = Math.min(MAX_V * 0.9, sp * k); vel = {x: vel.x / sp * sp2, y: vel.y / sp * sp2}; }
    }
  }
  if (p) HAND.note = {msg: vel && CAM.throw ? '🚀 رمي ' + Math.round(Math.hypot(vel.x, vel.y)) : '⬇ نزل (حركة بطيئة)', until: performance.now() + 1600};
  handDrop(H, CAM.throw ? vel : null);
}
function handLost(H) {
  if (H.pinch) handPinchEnd(H, H.seen); H.dh = []; H.g = null;
  H.lm = null; H.has = false; H.fx = mkF(); H.fy = mkF(); H.hist = [];
}

// ---------- قراءة الأيدي كل فريم ----------
function handStep(H, q) {
  const now = performance.now();
  H.seen = now; H.lm = q.lm;
  const m = handMap(oeStep(H.fx, q.mx, now / 1000), oeStep(H.fy, q.my, now / 1000));
  H.cx = m.x; H.cy = m.y; H.has = true;
  const pm = handMap(1 - (q.lm[0].x + q.lm[5].x + q.lm[9].x + q.lm[13].x + q.lm[17].x) / 5, (q.lm[0].y + q.lm[5].y + q.lm[9].y + q.lm[13].y + q.lm[17].y) / 5);
  H.hist.push({t: now, cx: H.cx, cy: H.cy, px: pm.x, py: pm.y}); while (H.hist.length && now - H.hist[0].t > 400) H.hist.shift();
  const lm = q.lm, ar = (HAND.vid.videoWidth / HAND.vid.videoHeight) || 1.33;
  const dist = (a, b) => Math.hypot((lm[a].x - lm[b].x) * ar, lm[a].y - lm[b].y);
  const hs = (dist(0, 9) + 1.25 * dist(5, 17)) / 2 || 1, d = dist(4, 8) / hs;   // حجم اليد يضبط القرصة بأي مسافة
  H.d = d; H.size = dist(0, 9); H.edge = lm.filter(l => l.x < 0.02 || l.x > 0.98 || l.y < 0.02 || l.y > 0.98).length > 2;
  H.dh = H.dh || []; H.dh.push({t: now, d}); while (H.dh.length && now - H.dh[0].t > 400) H.dh.shift();
  // سرعة فتح الأصابع (وحدة/ثانية) خلال آخر ~90 مللي ثانية: تفك بسرعة بدون ما تنتظر العتبة الكاملة
  const old = H.dh.find(h => now - h.t <= 90), open = old && now - old.t > 20 ? (d - old.d) / ((now - old.t) / 1000) : 0;
  const fastOpen = H.pinch && d > 0.48 && open > 1.6;
  const k = +CAM.pinch, opening = H.pinch && (d > 0.62 + k || fastOpen);
  H.openT = opening ? (H.openT || now) : 0;
  if (!H.pinch && !H.g && (d < 0.45 + k || (d < 0.56 + k && open < -1.6))) handPinchStart(H);
  else if (opening && (fastOpen || now - H.openT > 70)) handPinchEnd(H);
  if (H.pinch) handPinchMove(H);
  handGesture(H, lm, ar, now);
}

// ---------- الإيماءات: كل حركة يد تسوي شي ----------
const GEST = {
  gun: {e: '🔫', n: 'قتل العنصر'}, cross: {e: '🤞', n: 'تسخين'}, love: {e: '🤟', n: 'تبريد'}, peace: {e: '✌️', n: 'ينزل عنصر'}, thumb: {e: '👍', n: 'الحرارة عادية'},
};
// ثلاثي الأبعاد + بدون ارتباط باتجاه اليد: كل إصبع له درجة "ممدود" من 0 إلى 1
function fingerScores(lm, ar) {
  const D = (a, b) => Math.hypot((lm[a].x - lm[b].x) * ar, lm[a].y - lm[b].y, ((lm[a].z || 0) - (lm[b].z || 0)) * ar);
  const hs = D(0, 9) || 1;
  const chain = (a, b, c, d) => D(a, d) / ((D(a, b) + D(b, c) + D(c, d)) || 1);   // 1 = مستقيم تماماً
  const ex = (r, lo, hi) => c01((r - lo) / (hi - lo));
  const th = (ex(chain(1, 2, 3, 4), 0.80, 0.93) + ex(D(4, 5) / hs, 0.55, 0.85)) / 2;
  const fs = [th, ex(chain(5, 6, 7, 8), 0.62, 0.88), ex(chain(9, 10, 11, 12), 0.62, 0.88), ex(chain(13, 14, 15, 16), 0.62, 0.88), ex(chain(17, 18, 19, 20), 0.62, 0.88)];
  const vx = (a, b) => [(lm[b].x - lm[a].x) * ar, lm[b].y - lm[a].y], t1 = vx(2, 4), i1 = vx(5, 8);
  const cosTI = (t1[0] * i1[0] + t1[1] * i1[1]) / ((Math.hypot(t1[0], t1[1]) * Math.hypot(i1[0], i1[1])) || 1);
  return {fs, hs, cosTI, midGap: D(4, 10) / hs, gap: D(8, 12) / hs, crossed: (lm[8].x - lm[12].x) * (lm[5].x - lm[9].x) < 0, up: (lm[0].y - lm[4].y) / hs};
}
// شكل كل إيماءة: 1 = لازم ممدود، 0 = لازم مثني، null = ما يهم
const GPAT = {
  gun:   [1, 1, 0, 0, 0],
  love:  [1, 1, 0, 0, 1],
  peace: [null, 1, 1, 0, 0],
  cross: [null, 1, 1, 0, 0],
  thumb: [1, 0, 0, 0, 0],
};
function classifyHand(lm, ar) {
  const f = fingerScores(lm, ar), fs = f.fs;
  let best = null, bs = 0.58;                                         // أقل درجة تطابق مقبولة
  for (const g in GPAT) {
    if (g === 'peace' && (f.gap < 0.28 || f.crossed)) continue;       // منطقة عازلة: بين 0.20 و0.28 ما يُحسب لا ✌️ ولا 🤞
    if (g === 'cross' && !(f.gap < 0.20 || f.crossed)) continue;
    if (g === 'thumb' && f.up < 0.8) continue;                        // الإبهام لازم لفوق
    if (g === 'gun') {                                                // المسدس الحقيقي: يد طبيعية مرتاحة ما تحسب
      const curl = Math.min(1 - fs[2], 1 - fs[3], 1 - fs[4]);
      if (curl < 0.7 || fs[1] < 0.7 || fs[0] < 0.5 || f.cosTI > 0.85 || f.midGap < 0.45) continue;
    }
    let sum = 0, n = 0, mn = 1;
    GPAT[g].forEach((w, i) => { if (w === null) return; const v = w ? fs[i] : 1 - fs[i]; sum += v; n++; mn = Math.min(mn, v); });
    const sc = 0.5 * sum / n + 0.5 * mn;
    if (sc > bs) { bs = sc; best = g; }
  }
  return {g: best, fs};
}
// القرار بالتصويت على آخر 0.3 ثانية: ما يتأثر بفريم خايس، ويستجيب بسرعة، ويثبت لما تتأكد منه
function handGesture(H, lm, ar, now) {
  if (!CAM.gest || H.pinch || H.held) { H.g = null; H.gv = []; H.gShow = null; H.fs = null; return; }
  const c = classifyHand(lm, ar); H.fs = c.fs;
  if (now < (H.gQuiet || 0)) { H.g = null; H.gv = []; H.gShow = null; H.gP = 0; return; }   // بعد فك القرصة: فتح الأصابع يشبه 🔫/🤟، لا تحسبه
  if (H.d < 0.5) c.g = null;                                          // الإبهام والسبابة قريبين = قرصة، مو إيماءة
  H.gv = H.gv || []; H.gv.push({t: now, g: c.g}); while (H.gv.length && now - H.gv[0].t > (IS_MOBILE ? 380 : 240)) H.gv.shift();
  const cnt = {}; let best = null, bn = 0;
  for (const v of H.gv) if (v.g) { cnt[v.g] = (cnt[v.g] || 0) + 1; if (cnt[v.g] > bn) { bn = cnt[v.g]; best = v.g; } }
  const n = H.gv.length, need = best === 'gun' ? Math.max(2, Math.ceil(n * 0.5)) : Math.max(2, Math.ceil(n * 0.55));
  let g = (best && bn >= need) ? best : null;
  if (!g && H.g && (cnt[H.g] || 0) >= (H.g === 'gun' ? 1 : Math.max(1, Math.ceil(n * 0.35)))) g = H.g;   // نثبّت الإيماءة الحالية لو تذبذبت شوي
  if (g === 'gun') { if (!H.gunT0 || now - (H.gunLast || 0) > 400) H.gunT0 = now; H.gunLast = now; }
  if (g !== H.g) { H.g = g; H.gT = (g === 'gun' && H.gunT0) ? H.gunT0 : now; H.gAt = 0; }
  H.gShow = g || best; H.gP = g ? (g === 'gun' ? c01((now - H.gT) / 450) : 1) : (best ? c01(bn / need) : 0);
  if (H.gShow === 'peace' || H.g === 'peace') {                       // مكان الصنع: بين رأسي السبابة والوسطى
    const sm = handMap(1 - (lm[8].x + lm[12].x) / 2, (lm[8].y + lm[12].y) / 2);
    H.px2 = H.px2 === undefined || !H.g ? sm.x : H.px2 + (sm.x - H.px2) * 0.6; H.py2 = H.py2 === undefined || !H.g ? sm.y : H.py2 + (sm.y - H.py2) * 0.6;
  }
  if (H.g === 'gun') {                                               // التصويب: رأس السبابة
    const am = handMap(1 - lm[8].x, lm[8].y);
    H.ax = (H.ax === undefined || now - H.gT < 60) ? am.x : H.ax + (am.x - H.ax) * 0.6;
    H.ay = (H.ay === undefined || now - H.gT < 60) ? am.y : H.ay + (am.y - H.ay) * 0.6;
  }
  if (!g || openHandModal()) return;
  const tsl = $('temp');
  const setT = v => { v = Math.max(+tsl.min, Math.min(+tsl.max, v)); if (+tsl.value !== v) { tsl.value = v; tsl.dispatchEvent(new Event('input', {bubbles: true})); } };
  if (g === 'cross' || g === 'love') {                               // مستمر: يشتغل فوراً ويكمل كل ربع ثانية
    if (now - H.gAt > 250) { H.gAt = now; setT(+tsl.value + (g === 'cross' ? 10 : -10)); }
  } else if (g === 'peace') {                                         // ينزل العنصر المختار تحت اليد
    if (now - H.gAt > 700) {                                          // أول عنصر فوراً، وإذا ثبّت يدك يكمل كل 0.7 ثانية
      const pt = labXY(H.px2, H.py2);
      if (pt.inside) { H.gAt = now; addUnit(current, clampX(pt.x), clampY(pt.y)); maybeInfo(current); HAND.note = {msg: '✨ صنعت ' + current, until: now + 1200}; }
    }
  } else if (g === 'thumb') {
    if (!H.gAt) { H.gAt = now; setT(25); }
  } else if (g === 'gun') {                                           // يقتل أقرب عنصر لنقطة التصويب ويختفي كلياً
    if (now - H.gT > 450 && now - H.gAt > 500) {                      // لازم تثبّت المسدس نص ثانية قبل ما يطلق
      const pt = labXY(H.ax, H.ay);
      if (!pt.inside) { H.gAt = now; HAND.note = {msg: '🎯 وجّه المسدس داخل المختبر', until: now + 900}; }
      else {
        let tgt = null, bd = 1e9;
        for (const q of parts) {
          if (q.dead) continue;
          const d = q.kind === 'box' ? Math.max(Math.abs(pt.x - q.x), Math.abs(pt.y - q.y)) - BOX : Math.hypot(pt.x - q.x, pt.y - q.y) - rad(q);
          if (d < (IS_MOBILE ? 170 : 110) && d < bd) { bd = d; tgt = q; }   // المدى أوسع بالجوال لأن المختبر صغير والتصويب بالهواء مو دقيق
        }
        if (!tgt) { H.gAt = now; HAND.note = {msg: parts.length ? '🎯 قرّب رأس السبابة من عنصر' : '🎯 ما فيه عناصر تنقتل', until: now + 900}; }
        if (tgt) {
          H.gAt = now; tgt.dead = true; tgt.hd = false;
          for (const O of HANDS) if (O.held === tgt) O.held = null;
          spawnRing(tgt.x, tgt.y, '#ff4d3d'); spawnSparks(tgt.x, tgt.y, 12);
          parts = parts.filter(q => !q.dead);
          HAND.note = {msg: '💥 انقتل ' + tgt.s, until: now + 1500};
        }
      }
    }
  }
}
function handsUpdate(list) {
  const now = performance.now(), pts = list.map(handPoint), used = pts.map(() => false), asg = [null, null];
  const live = H => H.has && now - H.seen <= (H.pinch ? 380 : 400);
  [0, 1].sort((a, b) => (HANDS[b].pinch - HANDS[a].pinch)).forEach(i => {        // اليد الماسكة أولاً: تاخذ أقرب قراءة
    const H = HANDS[i]; if (!live(H)) return;
    let bj = -1, bd = 1e9;
    pts.forEach((q, j) => { if (used[j]) return; const d = Math.hypot(q.tx - H.cx, q.ty - H.cy); if (d < bd) { bd = d; bj = j; } });
    if (bj >= 0) { used[bj] = true; asg[i] = pts[bj]; }
  });
  pts.forEach((q, j) => {
    if (used[j]) return;
    const i = [0, 1].find(k => !asg[k] && !live(HANDS[k])) ?? [0, 1].find(k => !asg[k]);
    if (i !== undefined) { used[j] = true; asg[i] = q; }
  });
  HANDS.forEach((H, i) => { if (asg[i]) handStep(H, asg[i]); else if (H.has && !live(H)) handLost(H); });
  const hot = new Set();
  for (const H of HANDS) if (H.has && H.lm) {
    const el = document.elementFromPoint(H.cx, H.cy), t = el && el.closest('button, .tab, input[type=range]');
    if (t) hot.add(t);
  }
  document.querySelectorAll('.hov').forEach(e => { if (!hot.has(e)) e.classList.remove('hov'); });
  hot.forEach(e => e.classList.add('hov'));
  const act = HANDS.filter(H => H.has && H.lm);
  hStat(!act.length ? '🖐️ ما أشوف يدك، ارفعها قدام الكاميرا'
        : act.map(H => H.dot + ' ' + (H.pinch ? (H.held ? 'ماسك ' + H.held.s : '🤏 قرصة') : (H.g ? GEST[H.g].e + ' ' + GEST[H.g].n : 'جاهز'))).join('     ') + (HAND.note && now < HAND.note.until ? '     ' + HAND.note.msg : ''));
  handCoach(act, now);
}
// مدرّب مباشر: يقول لك وش المشكلة لحظتها
function handCoach(act, now) {
  let msg = '';
  if (!act.length) {
    if (!HAND.noSince) HAND.noSince = now;
    if (now - HAND.noSince > 2500) msg = '💡 ما أشوف يدك: ارفعها قدام الكاميرا';
  } else {
    HAND.noSince = 0;
    for (const H of act) {
      if (H.size < 0.09) { msg = '📏 قرّب يدك شوي'; break; }
      if (H.size > 0.34) { msg = '📏 ابعد يدك شوي'; break; }
      if (H.edge) { msg = '↔️ رجّع يدك للنص'; break; }
      if (H.pinch && !H.held && (H.act === 'tap' || H.act === 'none') && now - H.t0 > 450 && !openHandModal()) { msg = '🎯 حرّك يدك فوق عنصر وانت قارص'; break; }
    }
    if (!msg && !(ppe.goggles && ppe.gloves && ppe.coat)) {          // تنبيه الوقاية: يختفي لما تلبسهم كلهم
      const miss = [!ppe.goggles && '🥽', !ppe.gloves && '🧤', !ppe.coat && '🥼'].filter(Boolean).join(' ');
      msg = '🛡 البس الوقاية: ' + miss;
    }
    if (!msg && now < HAND.intro) msg = '💡 خلّ يدك كاملة بالنافذة الصغيرة';
  }
  if (msg !== HAND.cMsg) { HAND.cMsg = msg; HAND.cSince = now; }
  HAND.coach.textContent = msg;
  HAND.coach.classList.toggle('show', !!msg && now - HAND.cSince > (now < HAND.intro && act.length ? 0 : 500));
}
function handDraw() {
  const c = HAND.cvs;
  if (c.width !== innerWidth || c.height !== innerHeight) { c.width = innerWidth; c.height = innerHeight; }
  if (!HAND.on) { if (HAND.cleared) return; HAND.cleared = true; }
  else HAND.cleared = false;
  const g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height);
  if (!HAND.on) return;
  for (const H of HANDS) {
    if (!H.lm || !H.has) continue;
    const HX = H.dx === undefined ? H.cx : H.dx, HY = H.dy === undefined ? H.cy : H.dy;
    const lm = H.lm, mx = (lm[4].x + lm[8].x) / 2, my = (lm[4].y + lm[8].y) / 2, K = IS_MOBILE ? 380 : 560;
    const P = l => [HX - (l.x - mx) * K, HY + (l.y - my) * K], tip = H.pinch ? H.colOn : H.col;
    g.lineCap = 'round'; g.lineWidth = 5; g.strokeStyle = 'rgba(255,255,255,.75)';
    if (CAM.bones) for (const [a, b] of HAND_LINES) { const A = P(lm[a]), B = P(lm[b]); g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.stroke(); }
    if (CAM.bones) lm.forEach((l, i) => {
      const p = P(l); g.beginPath(); g.arc(p[0], p[1], [4, 8, 12, 16, 20].includes(i) ? 7 : 4.5, 0, 6.283);
      g.fillStyle = (i === 4 || i === 8) ? tip : '#7fb0ff'; g.fill();
    });
    if (H.gShow === 'peace' && H.px2 !== undefined) {                       // مكان الصنع
      g.strokeStyle = H.g ? '#4cff8a' : 'rgba(255,255,255,.7)'; g.lineWidth = 3; g.setLineDash([6, 5]);
      g.beginPath(); g.arc(H.px2, H.py2, 22, 0, 6.283); g.stroke(); g.setLineDash([]);
      g.font = 'bold 15px sans-serif'; g.textAlign = 'center'; g.fillStyle = '#fff'; g.fillText('+' + current, H.px2, H.py2 + 5);
    }
    if (H.g === 'gun' && H.ax !== undefined) {                              // علامة التصويب
      g.strokeStyle = H.gP >= 1 ? '#ff4d3d' : 'rgba(255,255,255,.8)'; g.lineWidth = 3;
      g.beginPath(); g.arc(H.ax, H.ay, 20, 0, 6.283); g.moveTo(H.ax - 30, H.ay); g.lineTo(H.ax - 8, H.ay); g.moveTo(H.ax + 8, H.ay); g.lineTo(H.ax + 30, H.ay);
      g.moveTo(H.ax, H.ay - 30); g.lineTo(H.ax, H.ay - 8); g.moveTo(H.ax, H.ay + 8); g.lineTo(H.ax, H.ay + 30); g.stroke();
    }
    if (H.gShow && !H.pinch) {                                                  // إيموجي الإيماءة وفوقه حلقة تعبّي
      g.font = '34px sans-serif'; g.textAlign = 'center'; g.globalAlpha = 0.5 + 0.5 * H.gP; g.fillText(GEST[H.gShow].e, HX, HY - 44); g.globalAlpha = 1;
      g.lineWidth = 4; g.strokeStyle = H.gP >= 1 ? '#4cff8a' : '#ffffff'; g.beginPath(); g.arc(HX, HY - 54, 26, -1.57, -1.57 + 6.283 * H.gP); g.stroke();
    }
    if (H.fs && !H.pinch) {                                                 // خمس نقاط: ✔ الإصبع ممدود، فارغة = مثني (يساعدك تشوف وش تشوف الكاميرا)
      for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(HX - 40 + i * 20, HY + 48, 6, 0, 6.283); g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,.8)'; g.stroke(); g.fillStyle = 'rgba(76,255,138,' + (H.fs[i] > 0.5 ? 0.95 : 0.1) + ')'; g.fill(); }
    }
    g.lineWidth = 4; g.strokeStyle = tip; g.beginPath(); g.arc(HX, HY, H.pinch ? 12 : 12 + 26 * c01(((H.d || 0.8) - 0.3) / 0.5), 0, 6.283); g.stroke();
    if (H.pinch && H.act === 'grab' && H.held && H.moved < 18) {              // شريط القرصة المطولة
      const f = Math.min(1, (performance.now() - H.t0 - 300) / 700);
      if (f > 0) { g.strokeStyle = '#ffffff'; g.lineWidth = 5; g.beginPath(); g.arc(HX, HY, 28, -1.57, -1.57 + 6.283 * f); g.stroke(); }
    }
  }
}
// القراءة مرتبطة بفريم الكاميرا نفسه (أقل تأخير)، وإذا المتصفح ما يدعمها نقرأ مع كل رسمة
function handDetect() {
  const t0 = performance.now();
  try { const res = HAND.lmk.detectForVideo(HAND.vid, t0); handsUpdate(res.landmarks || []); } catch (e) { /* فريم تالف */ }
  HAND.ms = lerp(HAND.ms, performance.now() - t0, 0.1);
  HAND.nDet = (HAND.nDet || 0) + 1;
  if (IS_MOBILE && !HAND.one && HAND.nDet > 60 && HAND.ms > 34 && HAND.lmk.setOptions) {   // بطيء: يد وحدة بدل يدين
    HAND.one = true;
    try { HAND.lmk.setOptions({numHands: 1}); } catch (e) { /* ما يدعمها */ }
    HAND.note = {msg: '⚡ جهازك بطيء: خففت التتبع ليد وحدة', until: performance.now() + 3500};
  }
}
function handKick() {
  const v = HAND.vid;
  if (!v.requestVideoFrameCallback) return;
  v.requestVideoFrameCallback(function cb() { if (!HAND.on) return; handDetect(); v.requestVideoFrameCallback(cb); });
}
function handLoop() {
  requestAnimationFrame(handLoop);
  if (HAND.on && !HAND.vid.requestVideoFrameCallback && HAND.vid.readyState >= 2 && HAND.vid.currentTime !== HAND.lastT) {
    HAND.lastT = HAND.vid.currentTime; handDetect();
  }
  handDraw();
}
requestAnimationFrame(handLoop);
try { if (localStorage.getItem('labMode') === 'cam') setTimeout(() => setMode('cam'), 300); } catch (e) { /* ما فيه تخزين */ }


// ================= لوحة الإعدادات =================
(function () {
  const DEF = {hint: false, log: true, qty: false, info: false, tox: true, safe: true, size: '960', reach: '0.70', smooth: '1.4', pinch: '0', bones: true, gest: true, throw: false};
  let S = Object.assign({}, DEF);
  try { Object.assign(S, JSON.parse(localStorage.getItem('labSettings') || '{}')); } catch (e) { /* بدون تخزين */ }
  const save = () => { try { localStorage.setItem('labSettings', JSON.stringify(S)); } catch (e) { /* بدون تخزين */ } };
  const P = document.createElement('div'); P.id = 'setPanel'; P.className = 'panel';
  const chk = (k, t) => `<label class="line">${t}<input type="checkbox" data-k="${k}"></label>`;
  P.innerHTML = '<div class="line"><b>⚙️ الإعدادات</b><button class="btn" id="setX">✕</button></div>' +
    '<h3>التحكم</h3><div class="line" id="sCtl"></div>' +
    '<h3>المختبر</h3><div class="line" id="sLab"></div>' +
    '<h3>الكاميرا</h3>' +
    '<label class="line">حساسية الحركة<select data-s="reach"><option value="0.85">هادئة</option><option value="0.70">متوسطة</option><option value="0.52">سريعة</option></select></label>' +
    '<label class="line">ثبات المؤشر<select data-s="smooth"><option value="2.4">أقل (أسرع)</option><option value="1.4">متوسط</option><option value="0.7">ثابت جداً</option></select></label>' +
    '<label class="line">القرصة<select data-s="pinch"><option value="-0.07">لازم تضم أكثر</option><option value="0">عادية</option><option value="0.08">سهلة</option></select></label>' +
    chk('bones', 'رسم هيكل اليد') + chk('throw', 'رمي العنصر عند فك القرصة') + chk('gest', 'إيماءات اليد (✌️ 🔫 وغيرها)') +
    '<h3>العرض والتنبيهات</h3>' + chk('hint', 'شرح الاستخدام') + chk('log', 'سجل التفاعلات') + chk('qty', 'جدول الكميات') +
    chk('info', 'معلومات المادة عند أول إضافة') + chk('tox', 'نافذة تحذير المواد السامة') + chk('safe', 'تنبيه السلامة عند الفتح') +
    '<h3>إضافات</h3><div class="line" id="sMore"><button class="btn" id="sDes">🛠 صمّم مادة أو تفاعل</button></div>' +
    '<div class="line"><button class="btn" id="sReset">↺ رجّع الإعدادات الأصلية</button></div>';
  document.body.appendChild(P);
  $('sCtl').appendChild($('modeSw'));
  $('sLab').append($('cntLab'), $('gLab'), $('bMode'));
  $('sMore').appendChild($('safeBtn'));
  const open = document.createElement('button'); open.className = 'btn'; open.textContent = '⚙️ الإعدادات';
  open.onclick = () => P.classList.toggle('show');
  $('top').append(open);
  $('top').insertBefore($('bExp'), $('clear').nextSibling);
  $('setX').onclick = () => P.classList.remove('show');
  $('sDes').onclick = () => { P.classList.remove('show'); openDesigner(); };
  $('safeBtn').addEventListener('click', () => P.classList.remove('show'));
  $('hHelp').addEventListener('click', () => P.classList.remove('show'));
  const info0 = maybeInfo, tox0 = toxAlert;
  maybeInfo = s => { if (S.info) info0(s); };
  toxAlert = s => { if (S.tox) tox0(s); };
  function apply() {
    for (const k of ['hint', 'log', 'qty']) document.body.classList.toggle('no-' + k, !S[k]);
    P.querySelectorAll('[data-k]').forEach(c => { c.checked = !!S[c.dataset.k]; });
    P.querySelectorAll('[data-s]').forEach(c => { c.value = S[c.dataset.s]; });
    CAM = S;
    size();
  }
  function size() {
    if (IS_MOBILE) return;
    const st = $('stage'), w = st.clientWidth - (HAND.on || HAND.starting ? 215 : 0), h = st.clientHeight;
    if (w < 100 || h < 100) return;
    $('room').style.width = w + 'px'; $('room').style.height = h + 'px';
    const nw = Math.round(H * w / h);
    if (nw !== W) { W = nw; cv.width = liqCv.width = W; }
  }
  if (!IS_MOBILE) {
    const sd = document.createElement('div'); sd.id = 'side'; document.body.appendChild(sd);
    sd.append($('expBar'), $('log'), $('qty'));
  }
  addEventListener('resize', size);
  new MutationObserver(() => setTimeout(size, 120)).observe(document.body, {attributes: true, attributeFilter: ['class']});
  P.addEventListener('change', e => {
    const k = e.target.dataset.k;
    if (e.target.dataset.s) S[e.target.dataset.s] = e.target.value; else if (k) S[k] = e.target.checked; else if (e.target.id === 'sSize') S.size = e.target.value; else return;
    save(); apply();
  });
  $('sReset').onclick = () => { S = Object.assign({}, DEF); save(); apply(); };
  apply();
  if (!S.safe) $('safe').classList.add('hidden');
})();

// ================= شريط القوائم =================
(function () {
  const nav = document.createElement('nav'); nav.id = 'nav';
  nav.innerHTML = '<b class="brand">🧪 مختبر التفاعلات</b>' +
    '<button data-a="exp">التجارب</button>' +
    '<div class="dd"><button>المختبر ▾</button><div><button data-a="des">مادة أو تفاعل جديد</button><button data-a="clr">امسح الكل</button></div></div>' +
    '<div class="dd"><button>المساعدة ▾</button><div><button data-a="safe">احتياطات السلامة</button><button data-a="hand">اختصارات اليد</button></div></div>' +
    '<button data-a="set">الإعدادات</button><button data-a="call">الدعم الفني</button>';
  document.body.prepend(nav);
  for (const id of ['chips', 'tabs']) $(id).addEventListener('wheel', e => { if (!IS_MOBILE && Math.abs(e.deltaY) > Math.abs(e.deltaX)) { e.preventDefault(); $(id).scrollLeft -= e.deltaY; } }, {passive: false});
  $('bExp').style.display = 'none';
  [...$('top').querySelectorAll('button')].filter(b => b.textContent.includes('الإعدادات')).forEach(b => b.style.display = 'none');
  const contact = () => openModal('<div class="s-title">💬 الدعم الفني</div><div class="s-text">إذا واجهتك أي مشكلة راسلنا واتساب على الرقم:<br><b dir="ltr" style="font-size:28px">0577691959</b></div>' +
    '<a class="btn on" href="https://wa.me/966577691959" target="_blank" rel="noopener">راسلنا على واتساب</a> <button class="btn" onclick="closeModal()">إغلاق</button>');
  const act = {exp: openExpPicker, des: () => openDesigner(), clr: () => $('clear').click(), safe: () => $('safe').classList.remove('hidden'),
    hand: showHandHelp, call: contact, set: () => $('setPanel').classList.toggle('show')};
  nav.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    const dd = b.parentNode.classList.contains('dd') ? b.parentNode : null;
    nav.querySelectorAll('.dd').forEach(d => { if (d !== dd) d.classList.remove('open'); });
    if (dd) { dd.classList.toggle('open'); return; }
    nav.querySelectorAll('.dd').forEach(d => d.classList.remove('open'));
    if (act[b.dataset.a]) act[b.dataset.a]();
  });
  dispatchEvent(new Event('resize'));
})();

// ---------- لوحة الحرارة والخطورة والغازات والرواسب (تتحدث مرتين بالثانية فقط) ----------
const hud = document.createElement('div'); hud.id = 'hud'; if ($('side')) $('side').prepend(hud); else $('room').appendChild(hud);
let hudLast = '';
const ICON_GAS = '<svg width="18" height="12" viewBox="0 0 18 12"><g fill="#74a9c9"><circle cx="5" cy="7" r="4"/><circle cx="10" cy="5" r="5"/><circle cx="14" cy="8" r="3.5"/></g></svg>';
const ICON_PPT = '<svg width="18" height="12" viewBox="0 0 18 12"><path d="M1 11Q9 3 17 11Z" fill="#c9a227"/><circle cx="6" cy="3" r="1.3" fill="#c9a227"/><circle cx="12" cy="2" r="1.3" fill="#c9a227"/></svg>';
function hudTick() {
  const esc = t => String(t).replace(/[&<>"]/g, c => '&#' + c.charCodeAt(0) + ';');
  const ppt = new Set(RULES.filter(r => /precipitate/i.test(r.name)).map(r => r.prods[0][0]));
  const gas = {}, solid = {}; let haz = 0, flam = false;
  for (const p of parts) {
    if (p.dead || p.kind === 'fire') continue;
    if (p.kind === 'gas') gas[p.s] = (gas[p.s] || 0) + 1;
    if (ppt.has(p.s)) solid[p.s] = (solid[p.s] || 0) + 1;
    if (SETS.tox.has(p.s) || SETS.cor.has(p.s) || SETS.fla.has(p.s)) haz++;
    if (SETS.fla.has(p.s)) flam = true;
  }
  const lv = safety < 30 || (flam && temp >= HOT_T) ? ['خطر', '#c92a2a'] : haz || temp >= HOT_T || safety < 60 ? ['انتبه', '#b35c00'] : ['آمن', '#2b8a3e'];
  const list = (o, icon, label) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, 3)
    .map(([k, n]) => '<div class="row">' + icon + label + ' <b dir="ltr">' + esc(k) + '</b> × ' + n + '</div>').join('');
  const h = '🌡 <b dir="ltr">' + Math.round(Tc) + '°C</b> <span class="lv" style="background:' + lv[1] + '">' + lv[0] + '</span>' +
    '<div class="bar"><i style="right:' + Math.max(0, Math.min(100, (1 - temp) * 50)) + '%"></i></div>' +
    'مواد خطرة: ' + haz + list(gas, ICON_GAS, 'غاز') + list(solid, ICON_PPT, 'راسب');
  if (h !== hudLast) hud.innerHTML = hudLast = h;
}

// ---------- الحلقة ----------
let last = performance.now();
function frame(now) {
  let dt = (now - last) / 1000;
  if (!(dt > 0)) dt = 0;
  frameEma = frameEma * 0.95 + Math.min(200, dt * 1000) * 0.05;
  if (IS_MOBILE && SUB > 1 && frameEma > 42) SUB = 1;              // الجهاز بطيء: خفّف الفيزياء تلقائياً
  dt = Math.min(dt, 0.033);
  last = now;
  handSmoothTick(dt);
  if (!paused) for (let s = 0; s < SUB; s++) physics(dt / SUB);
  updateWobble();
  for (const f of flashes) f.t += dt * 2;
  for (const p of parts) if (p.redT > 0) p.redT -= dt;
  flashes = flashes.filter(f => f.t < 1);
  if (!paused) { fxTick(dt); hazardTick(dt); expTick(now); }
  if (realMode) drawRealScene(now); else draw(now);
  uiTick(now, dt);
  const ct = 'الوحدات: ' + parts.length; if (ct !== lastCount) { lastCount = ct; countEl.textContent = ct; }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
</script>
</body></html>
'''

LAB_HTML = (LAB_TEMPLATE
            .replace("__DOCK__", json.dumps(DOCK, ensure_ascii=False))
            .replace("__RULES__", RULES_JSON)
            .replace("__COLORS__", json.dumps(COLOR))
            .replace("__PHYS__", json.dumps(PHYS2))
            .replace("__STATES__", json.dumps(STATE_AR, ensure_ascii=False))
            .replace("__REAL__", REAL_JSON)
            .replace("__INFO__", json.dumps(INFO, ensure_ascii=False)))

# ---------- عرض المواد في تبويب الاستكشاف ----------
def bubbles(items):
    """يرسم كل جزيء كدائرة ملونة: السائل بشكل مرن، والغاز بحدود متقطعة"""
    units = [key for key, n in items for _ in range(n)]
    if not units:
        return '<span class="empty">لا يوجد شيء</span>'
    out = []
    for k in units:
        state = PHYS2[k]["st"]
        c = COLOR[k]
        if state == "l":
            style = f"background:linear-gradient(180deg,#e6f5ff 0%,{c} 45%,{c} 100%);color:{text_on(c)}"
            cls = "mol liq"
        elif state == "g":
            style = f"border-color:{c};color:#e8ecf7"
            cls = "mol gas"
        else:
            style = (f"background:radial-gradient(circle at 35% 30%,#ffffff 0%,{c} 45%,"
                     f"{shade(c, -0.5)} 130%);color:{text_on(c)}")
            cls = "mol"
        out.append(f'<div class="{cls}" style="{style}" title="{STATE_AR[state]}">{k}</div>')
    return "".join(out)

def show_bubbles(items):
    st.markdown('<div class="beaker">' + bubbles(items) + '</div>', unsafe_allow_html=True)

# ---------- مخطط التفاعل: الكتلة والنوع وتمثيل الجزيئات ----------
def atoms_of(f):
    """يعدّ ذرات كل عنصر في الصيغة، مع دعم الأقواس وعلامة الطور"""
    stack = [{}]
    for el, n, op, cl, m in re.findall(r"([A-Z][a-z]?)(\d*)|(\()|(\))(\d*)", re.sub(r"\((s|g|l)\)$", "", f)):
        if el:
            stack[-1][el] = stack[-1].get(el, 0) + int(n or 1)
        elif op:
            stack.append({})
        else:
            for k, v in stack.pop().items():
                stack[-1][k] = stack[-1].get(k, 0) + v * int(m or 1)
    return stack[0]

def reaction_type(r):
    name, a, _, b, _, prods = r
    out = [p for p, _ in prods]
    one = lambda f: len(atoms_of(f)) == 1
    low = name.lower()
    if "precipit" in low:
        return "ترسيب"
    if "combustion" in low or "burn" in low or ("O2" in (a, b) and "CO2" in out and "H2O" in out):
        return "احتراق"
    if len(out) == 1:
        return "اتحاد (تكوين مركّب واحد)"
    if "H2O" in out and any("OH" in x for x in (a, b)) and {a, b} & {"HCl", "HBr", "HI", "HF", "H2SO4", "HNO3", "CH3COOH"}:
        return "تعادل حمض وقاعدة"
    if one(a) != one(b) and any(one(p) for p in out):
        return "إحلال أحادي"
    if not one(a) and not one(b) and len(out) == 2:
        return "تبادل مزدوج أو تفاعل مركّبين"
    return "تفاعل آخر"

def reaction_diagram(r, before, after):
    mass = lambda f: sum(ATOMIC_MASS.get(e, 0) * n for e, n in atoms_of(f).items())
    def mol(f):
        els = [e for e, n in atoms_of(f).items() for _ in range(n)]
        dots = "".join(
            f'<circle cx="{9 + (i % 4) * 13}" cy="{9 + (i // 4) * 13}" r="8" fill="{COLOR.get(e, "#bbb")}" stroke="#456"><title>{e}</title></circle>'
            for i, e in enumerate(els))
        w, h = 5 + 13 * min(4, len(els)), 5 + 13 * ((len(els) + 3) // 4)
        return f'<figure><svg width="{w}" height="{h}">{dots}</svg><figcaption dir="ltr">{f}</figcaption></figure>'
    def side(items):
        total = sum(mass(f) * n for f, n in items)
        seg = "".join(
            f'<i style="flex:{mass(f) * n};background:{COLOR[f]}" title="{f} × {n}: {mass(f) * n:.2f} g/mol"></i>'
            for f, n in items if n)
        return total, seg, "".join(mol(f) * n for f, n in items)
    m1, s1, g1 = side(before)
    m2, s2, g2 = side(after)
    count = {}
    for f, n in before:
        for e, k in atoms_of(f).items():
            count[e] = count.get(e, 0) + k * n
    chips = "".join(f'<span><b style="background:{COLOR.get(e, "#bbb")}"></b><bdi>{e}</bdi>: {n}</span>' for e, n in count.items() if n)
    return f"""<div dir="rtl" class="w">
<style>body{{margin:0;font-family:Tahoma,sans-serif;color:#12202b}}.w{{border:1px solid #d8e1e5;border-radius:14px;padding:14px}}
.t{{display:inline-block;background:#0b7285;color:#fff;border-radius:8px;padding:4px 12px;font-weight:700}}
.row{{display:flex;gap:10px;align-items:center;margin:10px 0}}.row>b{{width:52px}}.bar{{flex:1;display:flex;height:20px;direction:ltr;border-radius:6px;overflow:hidden;background:#eef2f4}}
.bar i{{border-left:1px solid #fff}}.row small{{width:110px}}
.box{{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;align-items:center;min-height:150px;background:#f1f5f6;border-radius:12px;padding:10px;direction:ltr;transition:opacity .2s}}
figure{{margin:0;text-align:center;font-size:11px}}.chips span{{margin-left:12px;font-size:13px;white-space:nowrap}}.chips b{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-left:4px}}
input{{width:100%;accent-color:#0b7285;direction:rtl}}</style>
<span class="t">{reaction_type(r)}</span> <small>تصنيف تقريبي</small>
<div class="row"><b>قبل</b><div class="bar">{s1}</div><small>{m1:.2f} g/mol</small></div>
<div class="row"><b>بعد</b><div class="bar">{s2}</div><small>{m2:.2f} g/mol</small></div>
<div>اسحب لترى إعادة ترتيب الذرات: <b id="l">قبل التفاعل</b><input type="range" min="0" max="100" value="0" aria-label="تقدم التفاعل"></div>
<div class="box" id="a">{g1}</div><div class="box" id="z" hidden>{g2}</div>
<p class="chips">الذرات محفوظة: {chips}</p></div>
<script>const q=i=>document.getElementById(i);document.querySelector('input').oninput=e=>{{const v=+e.target.value,late=v>50;
q('a').hidden=late;q('z').hidden=!late;(late?q('z'):q('a')).style.opacity=Math.max(.15,Math.abs(v-50)/50);
q('l').textContent=late?'بعد التفاعل':'قبل التفاعل';}};</script>"""

# ---------- الواجهة ----------
st.markdown("""
<style>
.block-container { padding-top: 2rem; max-width: 1200px; }
.hero { background: linear-gradient(135deg,#1b2544,#0c1224); border: 1px solid #232d4a;
        border-radius: 18px; padding: 18px 22px; margin-bottom: 14px; color: #e8ecf7; }
.hero h1 { margin: 0; font-size: 1.6rem; }
.hero p { margin: 6px 0 0; color: #9aa6c7; }
.beaker { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; align-items: flex-end;
          padding: 16px; border-radius: 16px; min-height: 130px;
          background: linear-gradient(#0f1830, #0b1224); border: 1px solid #232d4a; }
.mol { width: 58px; height: 58px; display: flex; align-items: center; justify-content: center;
       font-size: 12px; font-weight: 700; border-radius: 50%;
       box-shadow: 0 2px 6px rgba(0,0,0,.4); }
.mol.gas { background: rgba(255,255,255,.04); border: 2px dashed; opacity: .85; }
.mol.liq { border-radius: 40% 40% 50% 50% / 45% 45% 55% 55%; }
.empty { color: #7e8aab; }
.block-container { direction: rtl; padding: .4rem .8rem 0 !important; max-width: 100% !important; }
header[data-testid="stHeader"] { display: none; }
.stApp { background: #fff; }
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp li, .stApp summary { color: #111318; }
.stTabs [aria-selected="true"] p { color: #0b7285 !important; }
.stTabs [data-baseweb="tab-highlight"] { background: #0b7285; }
</style>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["🧫 المختبر التفاعلي", "📚 استكشف التفاعلات"])

# ===== التبويب الأول: مختبر تفاعلي =====
with tab1:
    try:
        _ua = st.context.headers.get("User-Agent", "")
    except Exception:
        _ua = ""
    _is_phone = any(k in _ua for k in ["Mobi", "Android", "iPhone", "iPad"])
    # الارتفاع هنا احتياطي بس: الصفحة داخل المختبر تضبط ارتفاع الإطار حسب محتواها، ولو ما قدرت يصير فيه تمرير داخلي بدل ما ينقص شي
    components.html(LAB_HTML, height=1500 if _is_phone else 640, scrolling=True)

# ===== التبويب الثاني: استكشاف التفاعلات =====
with tab2:
    category = st.radio("الفئة", list(CATEGORIES), horizontal=True)
    rxns = CATEGORIES[category]
    idx = st.selectbox("اختر التفاعل", range(len(rxns)), format_func=lambda i: rxns[i][0])
    r = rxns[idx]
    _, a, ca, b, cb, prods = r

    st.subheader(equation(r))
    d1, d2 = st.columns(2)
    a_count = d1.number_input(f"عدد وحدات {a}", min_value=0, max_value=10,
                              value=ca, key=f"{r[0]}-a")
    b_count = d2.number_input(f"عدد وحدات {b}", min_value=0, max_value=10,
                              value=cb, key=f"{r[0]}-b")

    times, after = run(r, a_count, b_count)
    if times == 0:
        st.warning(f"الكمية ما تكفي. لازم على الأقل {ca} من {a} و{cb} من {b}.")
    else:
        st.success(f"صار التفاعل {times} مرة ✅")

    e1, e2 = st.columns(2)
    e1.markdown("**قبل التفاعل**")
    with e1:
        show_bubbles([(a, a_count), (b, b_count)])
    e2.markdown("**بعد التفاعل**")
    with e2:
        show_bubbles(after)

    st.markdown("### مخطط التفاعل")
    if a_count or b_count:
        components.html(reaction_diagram(r, [(a, a_count), (b, b_count)], after), height=560, scrolling=True)

    st.markdown("### خطوات الحساب")
    st.write(f"- عدد مرات التفاعل = أقل قيمة بين "
             f"({a_count} ÷ {ca}) و ({b_count} ÷ {cb}) = **{times}**")
    if times:
        st.write(f"- المستهلك: {term(times * ca, a)} و {term(times * cb, b)}")
        st.write("- الناتج: " + " + ".join(term(n, p) for p, n in prods))

    with st.expander(f"عرض كل التفاعلات ({len(ALL_RXN)})"):
        st.dataframe([
            {"الفئة": c, "التفاعل": rr[0], "المعادلة": equation(rr)}
            for c, rs in CATEGORIES.items() for rr in rs
        ])

    st.info("الدعم الفني (واتساب): 0577691959")
