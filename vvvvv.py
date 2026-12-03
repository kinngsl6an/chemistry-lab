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


CAT_COLOR = {
    "alkali": "#ff8a80", "alkaline": "#ffb74d", "transition": "#90caf9", "post": "#b0bec5",
    "metalloid": "#a5d6a7", "nonmetal": "#80deea", "halogen": "#dce775", "noble": "#ce93d8",
    "lanthanide": "#f48fb1", "actinide": "#ff8a65",
}
CAT_NAME = {
    "alkali": "قلويات", "alkaline": "قلويات ترابية", "transition": "فلزات انتقالية",
    "post": "فلزات أخرى", "metalloid": "أشباه فلزات", "nonmetal": "لا فلزات",
    "halogen": "هالوجينات", "noble": "غازات نبيلة", "lanthanide": "لانثانيدات",
    "actinide": "أكتينيدات",
}

TABLE_DATA = [{"s": s, "z": z + 1, "r": POS[s][0], "c": POS[s][1], "k": _cat(s)}
              for z, s in enumerate(ELEMENT_SYMBOLS)]

# العناصر اللي تدخل في أي تفاعل (الباقي باهت في الجدول)
USED_ELEMENTS = sorted({e for r in ALL_RXN for s in [r[1], r[3]] + [p for p, _ in r[5]]
                         for e in re.findall(r"[A-Z][a-z]?", s) if e in ELEMENT_SYMBOLS})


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
DOCK = ([{"k": "all", "name": "الكل", "items": [e["s"] for e in TABLE_DATA] + COMPOUNDS}]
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

LAB_TEMPLATE = r'''
<!DOCTYPE html>
<html dir="rtl" lang="ar"><head><meta charset="utf-8">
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
  #chips { display: flex; flex-wrap: wrap; gap: 6px; max-height: 240px; overflow: auto; padding: 4px; }
  .chip { min-width: 42px; padding: 7px 9px; border-radius: 10px; border: none; font-size: 13px; font-weight: 800;
          cursor: pointer; text-align: center;
          box-shadow: 0 2px 6px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.35);
          transition: transform .12s ease, box-shadow .2s ease; }
  .chip:hover { transform: translateY(-2px); box-shadow: 0 6px 14px rgba(0,0,0,.45); }
  .chip.on { outline: 2px solid #fff; outline-offset: 2px; box-shadow: 0 0 16px rgba(255,255,255,.35); }
  #log { height: 140px; overflow: auto; font-size: 13px; padding: 10px 14px; margin-top: 12px; }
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
  body.mobile { padding: 6px 6px 84px; }
  body.mobile .head, body.mobile #hint, body.mobile #cams, body.mobile #log,
  body.mobile #gLab, body.mobile #cntLab { display: none; }
  body.mobile #top { gap: 8px; padding: 8px; margin-bottom: 8px; }
  body.mobile .btn { padding: 8px 10px; font-size: 13px; }
  body.mobile #room { max-width: none; border-radius: 14px; }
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
</style>
</head>
<body>
<div class="head"><div class="title">🧪 المختبر ثلاثي الأبعاد</div></div>
<div id="top" class="panel">
  <button class="btn" id="pause">⏸ إيقاف</button>
  <button class="btn" id="safeBtn">📘 احتياطات السلامة</button>
  <button class="btn" id="clear">🗑 امسح الكل</button>
  <label class="slider">🌡 الحرارة <input type="range" id="temp" min="-100" max="100" step="10" value="0"> <span id="tval">0</span></label>
  <label class="slider" id="cntLab">عدد الوحدات <input type="number" id="cnt" min="1" max="160" value="1"></label>
  <label class="slider" id="gLab">⬇ الجاذبية <input type="range" id="g" min="0" max="2" step="0.05" value="1"></label>
  <span id="badge"></span>
  <span id="count"></span>
</div>
<div id="room"><canvas id="cv"></canvas></div>
<div id="hint">👆 اضغط في المختبر لإضافة العنصر · 👁 كليك يمين (أو ضغطة مطولة على الجوال) للمعلومات · ✋ اسحب قطرة لتحريكها · 🔗 اسحب مادة فوق أخرى لدمجهما · 💧 الماء يتمطط ويهتز لما يتحرك · 🌡 الموجب يسخّن ويسرّع التفاعلات، والسالب يبرّد ويبطّئها</div>

<button class="btn on" id="mobBtn">➕ اختر مادة</button>
<div id="dock" class="panel">
  <div id="tabs"><input id="search" placeholder="ابحث بالاسم العربي أو الرمز…"></div>
  <div id="chips"></div>
</div>

<div id="log" class="panel"></div>

<div id="info" class="panel">
  <div class="i-head"><span id="iName"></span><button class="btn" id="iClose">✕</button></div>
  <div class="i-top"><canvas id="iAvatar" width="120" height="120"></canvas><div id="iPhoto"></div></div>
  <div id="iBody"></div>
  <div id="iWiki"></div>
  <button class="btn on" id="iAdd">➕ ضيفه للمختبر</button>
</div>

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
if (IS_MOBILE) document.body.classList.add('mobile');
const RULES = __RULES__;
const COLOR = __COLORS__;
const PHYS = __PHYS__;
const STATE_AR = __STATES__;
const USED = new Set(__USED__);

// ---------- الثوابت (وحدات: بكسل، ثانية) ----------
const H = 560, FLOOR_H = 26;
const FLOOR = H - FLOOR_H;
const GRAV = 900;
const BOX = 14;                   // نصف ضلع المكعب
const LR = 10;                     // نصف قطر جزيء الماء
const GR = 14;                     // نصف قطر جزيء الغاز
const SPH_H = 22, SPH_REST = 6, SPH_K = 900, SPH_VISC = 3;
const MAX_UNITS = 160, MAX_V = 1200;
const MIN_SPEED_GAS = 55;         // حد التصادم القوي للغازات
const HOT_T = 0.3;                // من هذي الحرارة فصاعداً تشتغل التفاعلات اللي تحتاج حرارة
const MIN_SPEED = 90;             // أقل سرعة تصادم يصير فيها التفاعل
const NEAR = 80;
const SUB = 4;
const GAS_MAX = 80;
const GAS_REACH = 40;             // مسافة امتزاج الغازات: الغازات القريبة تقدر تتفاعل
const LQS = 4;                    // دقة رسم الماء (كل خلية 4 بكسل)

let W = 800, G = 1, paused = false, parts = [], current = "H";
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
const inv = p => (p === drag || p.dead) ? 0 : 1 / p.ph.m;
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
  if (n < dropN) logEl.insertAdjacentHTML('afterbegin', '<div style="color:#ffb74d">⚠ نزلت ' + n + ' بس، المختبر ما يكفي للباقي</div>');
  const kind = PHYS[s].kind;
  const sp = kind === 'box' ? 2 * BOX + 4 : 13;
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
    if (p.dead || p === drag || p.kind === 'fire') continue;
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
    const k = Math.pow(ph.d, dt * 60);
    p.vx *= k; p.vy *= k;
    const sp = Math.hypot(p.vx, p.vy);
    if (sp > MAX_V) { p.vx *= MAX_V / sp; p.vy *= MAX_V / sp; }
    if (p.kind === 'gas' && sp > GAS_MAX) { p.vx *= GAS_MAX / sp; p.vy *= GAS_MAX / sp; }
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
    if (p === drag) continue;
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
    p.vx *= Math.pow(ph.fr, dt * 60);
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
  if (a.kind === 'gas' && b.kind === 'gas') return Math.hypot(b.x - a.x, b.y - a.y) <= GAS_REACH;
  if (a.kind === 'box' && b.kind === 'box') return Math.abs(b.x - a.x) <= 2 * BOX + m && Math.abs(b.y - a.y) <= 2 * BOX + m;
  if (a.kind === 'box') return boxDist(a, b) <= rad(b) + m;
  if (b.kind === 'box') return boxDist(b, a) <= rad(a) + m;
  return Math.hypot(b.x - a.x, b.y - a.y) <= rad(a) + rad(b) + m;
}

function scanContacts(list) {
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
function phaseChanges(dt) {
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
    const near = parts.filter(q => !q.dead && Math.hypot(q.x - mx, q.y - my) < NEAR)
                      .sort((p, q) => Math.hypot(p.x - mx, p.y - my) - Math.hypot(q.x - mx, q.y - my));
    const chosen = [];
    let ok = true;
    for (const s in need) {
      const picks = near.filter(q => q.s === s && !chosen.includes(q)).slice(0, need[s]);
      if (picks.length < need[s]) { ok = false; break; }
      chosen.push(...picks);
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
    logEl.insertAdjacentHTML('afterbegin', `<div>${r.burn ? '🔥 ' : '✅ '}<b>${r.name}</b>: ${lhs} ⟶ ${rhs}</div>`);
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
const DR = 12;                             // نصف قطر رسم قطرة الماء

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

// الرسم الكرتوني: جسم ناعم، عيون تنظر باتجاه الحركة، وحدود سوداء عريضة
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
  ctx.font = `bold ${isBox ? (p.s.length > 3 ? 8 : 10) : Math.max(7, Math.round(size * 0.6))}px "Segoe UI", Arial`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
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
  g.setTransform(2, 0, 0, 2, 0, 0);
  drawCartoon({ s, kind: PHYS[s].kind, x: 30, y: 30, vx: 0, vy: 0, wob: 0, redT: 0 }, 0);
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
  const {x, y} = cvXY(e);
  const p = pick(x, y);
  pressed = {x: e.clientX, y: e.clientY, p};
  if (p) {
    drag = p; p.vx = 0; p.vy = 0;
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
    if (pressed.p) { if (!pressed.p.dead) selectEl(pressed.p.s); }
    else {
      const {x, y} = cvXY(e);
      addUnit(current, clampX(x), clampY(y));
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
  $('iName').textContent = d.ar + '  (' + d.f + ')';
  $('iBody').innerHTML =
    '<div>🧪 <b>الحالة في الطبيعة:</b> ' + d.st + '</div>' +
    '<div>📂 <b>التصنيف:</b> ' + d.cat + '</div>' +
    '<div class="warn">⚠️ ' + d.warn + '</div>';
  $('iAdd').onclick = () => { selectEl(s); hideInfo(); };
  $('iPhoto').innerHTML = '<div class="ph-load">⏳ جاري تحميل الصورة…</div>';
  $('iWiki').textContent = '';
  drawAvatar(s);
  $('info').style.display = 'block';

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
  $('iPhoto').innerHTML = photo
    ? `<img src="${photo}" alt="${d.ar}">`
    : '<div class="ph-load">ما لقينا صورة حقيقية لهذي المادة، والرسم الكرتوني يمثلها</div>';
  $('iWiki').textContent = text.slice(0, 320);
}
function hideInfo() { $('info').style.display = 'none'; }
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
    c.textContent = s;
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

function resize() {
  cv.width = W; cv.height = H;
}
window.addEventListener('resize', resize);
if (window.ResizeObserver) new ResizeObserver(resize).observe(roomEl);
resize();

selectEl(current);
logEl.innerHTML = '<div style="color:#7e8aab">اختر عنصر من القائمة السفلية، واضغط في أي مكان لإضافته تحت المؤشر. شريط الحرارة فوق: الموجب يسخّن ويشغّل التفاعلات اللي تحتاج حرارة، والسالب يبرّد ويبطّئ التفاعلات.</div>';

// ---------- الحلقة ----------
let last = performance.now();
function frame(now) {
  let dt = (now - last) / 1000;
  if (!(dt > 0)) dt = 0;
  dt = Math.min(dt, 0.033);
  last = now;
  if (!paused) for (let s = 0; s < SUB; s++) physics(dt / SUB);
  updateWobble();
  for (const f of flashes) f.t += dt * 2;
  for (const p of parts) if (p.redT > 0) p.redT -= dt;
  flashes = flashes.filter(f => f.t < 1);
  draw(now);
  countEl.textContent = 'الوحدات: ' + parts.length;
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
            .replace("__USED__", json.dumps(USED_ELEMENTS))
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
.stTabs [data-baseweb="tab-list"] { gap: 10px; }
.stTabs [data-baseweb="tab"] { font-size: 16px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

st.title("🧪 مختبر التفاعلات الكيميائية")
tab1, tab2 = st.tabs(["🧫 المختبر التفاعلي", "📚 استكشف التفاعلات"])

# ===== التبويب الأول: مختبر تفاعلي =====
with tab1:
    st.caption("اضغط في أي مكان لإضافة العنصر تحت المؤشر. الماء يسيل ويتجمع، والمكعبات تقع وتصطدم، "
               "والحرارة من الشريط تسخّن أو تبرّد المواد. اسحب مادة فوق أخرى لدمجهما.")
    try:
        _ua = st.context.headers.get("User-Agent", "")
    except Exception:
        _ua = ""
    _is_phone = any(k in _ua for k in ["Mobi", "Android", "iPhone", "iPad"])
    components.html(LAB_HTML, height=660 if _is_phone else 1000, scrolling=True)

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
