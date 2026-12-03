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

SPECIES = sorted(set(ELEMENT_SYMBOLS) | {s for r in ALL_RXN for s in [r[1], r[3]] + [p for p, _ in r[5]]})
PALETTE = ["#9ccbff", "#ff9a9a", "#a9b8ff", "#c8c8d0", "#8fe6a8", "#d4b8ff",
           "#ffc68a", "#fff08a", "#ffb8e0", "#a0f0f0", "#e0ffb0", "#ffd8b0"]
import colorsys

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

STATE_AR = {"l": "سائل", "g": "غاز", "s": "صلب"}

# ---------- الفيزياء لكل مادة حسب حالتها ----------
# g: الجاذبية (موجب = للأسفل، سالب = يرتفع مثل الهيدروجين)
# m: الكتلة (تأثر على قوة الاصطدام)   e: المرونة (كم يرتد)
# d: مقاومة الهواء   fr: احتكاك الأرض
LIQUIDS = {"H2O", "C2H5OH", "CH3COOH", "Br2", "CS2", "H2SO4", "HNO3", "C2H4Br2", "Hg"}
LIGHT_GASES = {"H2", "H", "OH", "CH4", "NH3", "HF", "CO", "C2H4", "N2"}
HEAVY_GASES = {"Cl2", "F2", "Cl", "F", "HCl", "HBr", "HI", "CO2", "SO2", "NO2", "H2S", "CH3Cl", "C3H8"}
OTHER_GASES = {"O2", "O", "N", "NO", "C2H6"}


def phys(s):
    if s in LIQUIDS:
        return dict(st="l", g=1400, m=1.5, e=0.05, d=0.998, fr=0.97)
    if s in LIGHT_GASES:
        return dict(st="g", g=-30, m=0.4, e=0.5, d=0.996, fr=0.99)
    if s in HEAVY_GASES:
        return dict(st="g", g=14, m=0.9, e=0.5, d=0.996, fr=0.99)
    if s in OTHER_GASES:
        return dict(st="g", g=0, m=0.6, e=0.5, d=0.996, fr=0.99)
    return dict(st="s", g=1400, m=3.0, e=0.3, d=0.9995, fr=0.9)


# ---------- فيزياء العناصر والمركبات الجديدة ----------
LIGHT_GASES |= {"He", "Ne", "C2H2"}
HEAVY_GASES |= {"Ar", "Kr", "Xe", "Rn", "BrCl"}
LIQUIDS |= {"Br", "CH3OH", "C2H4Cl2", "PCl3"}


PHYS = {s: phys(s) for s in SPECIES}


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
ELEMENTS = [s for s in SPECIES if SIMPLE.fullmatch(s)]
COMPOUNDS = [s for s in SPECIES if not SIMPLE.fullmatch(s)]

RULES_JSON = json.dumps([
    {"name": r[0], "A": r[1], "ca": r[2], "B": r[3], "cb": r[4],
     "prods": [[p, n] for p, n in r[5]]}
    for r in ALL_RXN
], ensure_ascii=False)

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
    """الفيزياء لكل مادة: kind = نوع الجسم، up = تسارع للأعلى (للغازات)، e = مرونة، mu = احتكاك، fr = احتكاك الأرض، m = كتلة"""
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
DOCK = ([{"k": "all", "name": "الكل", "items": [e["s"] for e in TABLE_DATA]}]
        + [{"k": k, "name": CAT_NAME[k], "items": [e["s"] for e in TABLE_DATA if e["k"] == k]} for k in CAT_NAME]
        + [{"k": "compound", "name": "مركبات", "items": COMPOUNDS, "display": True}])

LAB_TEMPLATE = r'''
<!DOCTYPE html>
<html dir="rtl"><head><meta charset="utf-8">
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 8px; font-family: "Segoe UI", Tahoma, Arial, sans-serif;
         background: #0b1020; color: #e8ecf7; }
  #top { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-bottom: 8px; }
  .btn { padding: 7px 12px; border-radius: 10px; border: 1px solid #2c3550; background: #1a2238;
         color: #e8ecf7; font-size: 14px; cursor: pointer; }
  .btn:hover { background: #243054; }
  .btn.on { background: #7a2e12; border-color: #ff8a3d; }
  .slider { display: flex; align-items: center; gap: 6px; font-size: 13px; color: #aab3cc; }
  input[type=range] { width: 120px; accent-color: #3aa0ff; }
  #badge { padding: 5px 12px; border-radius: 999px; background: #1c2640; font-weight: 700; color: #fff; }
  #count { margin-inline-start: auto; font-size: 13px; color: #8c97b5; }
  #room { position: relative; border-radius: 16px; overflow: hidden; border: 1px solid #232d4a; }
  #cv { display: block; width: 100%; height: 560px; cursor: crosshair; touch-action: none; }
  #hint { font-size: 12px; color: #7e8aab; margin: 6px 2px 0; }
  #dock { margin-top: 10px; border: 1px solid #232d4a; border-radius: 14px; background: #121a30; padding: 10px; }
  #tabs { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 8px; }
  .tab { padding: 5px 10px; border-radius: 999px; border: 1px solid #2c3550; background: #1a2238;
         color: #c7d0ea; font-size: 12px; cursor: pointer; }
  .tab.on { background: #2b4a8a; border-color: #5b8de0; color: #fff; }
  #search { padding: 5px 10px; border-radius: 999px; border: 1px solid #2c3550; background: #0e1427;
            color: #e8ecf7; font-size: 12px; width: 120px; margin-inline-start: auto; }
  #chips { display: flex; flex-wrap: wrap; gap: 5px; max-height: 150px; overflow: auto; }
  .chip { min-width: 38px; padding: 6px 8px; border-radius: 9px; border: none; font-size: 13px; font-weight: 700;
          color: #0b1020; cursor: pointer; box-shadow: 0 1px 3px rgba(0,0,0,.35); text-align: center; }
  .chip.dim { opacity: .4; }
  .chip.on { outline: 2px solid #fff; outline-offset: 1px; }
  .chip.static { cursor: default; background: #1c2640 !important; color: #b9c4e0; font-weight: 600; }
  #log { height: 120px; overflow: auto; font-size: 13px; padding: 8px 10px; margin-top: 8px;
         border: 1px solid #232d4a; border-radius: 12px; background: #121a30; }
  #log div { padding: 3px 0; border-bottom: 1px dashed #1f2944; }
</style></head>
<body>
<div id="top">
  <button class="btn" id="pause">⏸ إيقاف</button>
  <button class="btn" id="clear">🗑 امسح الكل</button>
  <label class="slider">🌡 الحرارة <input type="range" id="temp" min="-100" max="100" step="10" value="0"> <span id="tval">0</span></label>
  <label class="slider">عدد الوحدات <input type="number" id="cnt" min="1" max="160" value="1" style="width:64px;background:#0e1427;color:#e8ecf7;border:1px solid #2c3550;border-radius:8px;padding:3px 6px"></label>
  <label class="slider">⬇ الجاذبية <input type="range" id="g" min="0" max="2" step="0.05" value="1"></label>
  <span id="badge"></span>
  <span id="count"></span>
</div>
<div id="room"><canvas id="cv"></canvas></div>
<div id="hint">اضغط في أي مكان لإضافة العنصر المختار تحت مؤشر الماوس (عدد الوحدات من خانة العدد) · اسحب أي مادة لتحريكها · لدمج مادتين اسحب إحداهما فوق الأخرى · 🌡 الحرارة: موجبة تسخّن (المختبر يصير أحمر وتشتغل التفاعلات اللي تحتاج حرارة)، وسالبة تبرّد (المختبر يصير أزرق والتفاعلات تتباطأ)</div>

<div id="dock">
  <div id="tabs"><input id="search" placeholder="ابحث عن رمز…"></div>
  <div id="chips"></div>
</div>

<div id="log"></div>

<script>
const DOCK = __DOCK__;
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
const LR = 6;                     // نصف قطر جزيء الماء
const GR = 9;                     // نصف قطر جزيء الغاز
const SPH_H = 16, SPH_REST = 6, SPH_K = 900, SPH_VISC = 3;
const MAX_UNITS = 160, MAX_V = 1200;
const MIN_SPEED_GAS = 55;         // حد التصادم القوي للغازات
const HOT_T = 0.3;                // من هذي الحرارة فصاعداً تشتغل التفاعلات اللي تحتاج حرارة
const MIN_SPEED = 90;             // أقل سرعة تصادم يصير فيها التفاعل
const NEAR = 80;
const SUB = 4;
const GAS_MAX = 80;
const GAS_REACH = 40;             // مسافة امتزاج الغازات: الغازات القريبة من بعض تقدر تتفاعل               // أقصى سرعة للغاز (يفر ببطء)                // مدى تأثير النار
const LQS = 4;                    // دقة رسم الماء (كل خلية 4 بكسل)

let W = 800, G = 1, paused = false, parts = [], current = "H";
let drag = null, pressed = null, flashes = [], temp = 0, heatOn = false, dropN = 1;
const PAIRSET = new Set();
for (const r of RULES) { PAIRSET.add(r.A + '|' + r.B); PAIRSET.add(r.B + '|' + r.A); }

const $ = id => document.getElementById(id);
const room = $('room'), cv = $('cv'), ctx = cv.getContext('2d');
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
    if (p.dead || p === drag) continue;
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
  const pairs = scanContacts(parts.filter(p => !p.dead));
  for (const [a, b] of pairs) {
    if (a.dead || b.dead) continue;
    const sp = Math.hypot(b.vx - a.vx, b.vy - a.vy);
    const bothGas = a.kind === 'gas' && b.kind === 'gas';
    // احتمال التفاعل عند كل تلامس: التصادم القوي يتفاعل فوراً، والباقي يعتمد على الحرارة
    const base = sp >= (bothGas ? MIN_SPEED_GAS : MIN_SPEED) ? 1 : (bothGas ? 0.05 : 0.008);
    const chance = Math.min(1, base * tempRate());
    if (heatOn) { a.redT = 0.35; b.redT = 0.35; }   // المتفاعلين يصيرون أحمر عند التسخين
    if (Math.random() < chance) tryReact(a, b, temp >= HOT_T);
  }
  parts = parts.filter(p => !p.dead);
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

// ---------- الرسم ----------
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

// الماء: حقل كثافة يتحول لسطح سائل واحد (مو دوائر)
const lqCv = document.createElement('canvas');
const lqCtx = lqCv.getContext('2d');
function drawLiquid() {
  const liq = parts.filter(p => !p.dead && p.kind === 'liq');
  if (!liq.length) return;
  const redLiq = heatOn && liq.some(p => p.redT > 0);
  const sw = Math.ceil(W / LQS), sh = Math.ceil(H / LQS);
  if (lqCv.width !== sw || lqCv.height !== sh) { lqCv.width = sw; lqCv.height = sh; }
  lqCtx.clearRect(0, 0, sw, sh);
  lqCtx.fillStyle = 'rgba(255,255,255,0.6)';
  for (const p of liq) { lqCtx.beginPath(); lqCtx.arc(p.x / LQS, p.y / LQS, 4.5, 0, Math.PI * 2); lqCtx.fill(); }
  const img = lqCtx.getImageData(0, 0, sw, sh), d = img.data;
  for (let i = 0; i < d.length; i += 4) {
    if (d[i + 3] > 110) {
      const t = Math.floor(i / 4 / sw) / sh;
      if (redLiq) { d[i] = lerp(255, 170, t); d[i + 1] = lerp(90, 30, t); d[i + 2] = lerp(60, 30, t); }
      else { d[i] = lerp(130, 25, t); d[i + 1] = lerp(215, 95, t); d[i + 2] = lerp(255, 205, t); }
      d[i + 3] = 235;
    } else d[i + 3] = 0;
  }
  lqCtx.putImageData(img, 0, 0);
  ctx.save();
  ctx.beginPath(); ctx.rect(0, 0, W, FLOOR); ctx.clip();
  ctx.imageSmoothingEnabled = true;
  ctx.drawImage(lqCv, 0, 0, sw * LQS, sh * LQS);
  ctx.restore();
}

function drawGas(p, now) {
  const c = (heatOn && p.redT > 0) ? '#ff3b2a' : (COLOR[p.s] || '#cccccc');
  const x = p.x, y = p.y + Math.sin(now / 400 + p.x * 0.05) * 1.5, R2 = 10;
  const g = ctx.createRadialGradient(x - 3, y - 3, 1, x, y, R2);
  g.addColorStop(0, hexA(c, 0.6)); g.addColorStop(1, hexA(c, 0.2));
  ctx.beginPath(); ctx.arc(x, y, R2, 0, Math.PI * 2);
  ctx.fillStyle = g; ctx.fill();
  ctx.lineWidth = 1; ctx.strokeStyle = hexA(c, 0.85); ctx.stroke();
  ctx.fillStyle = mix(c, '#ffffff', 0.6);
  ctx.font = `bold ${p.s.length > 3 ? 7 : 9}px "Segoe UI", Arial`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(p.s, x, y + 0.5);
}

function drawBox(p) {
  const redHot = heatOn && p.redT > 0;
  const c = redHot ? '#e8301c' : (COLOR[p.s] || '#cccccc');
  const x = p.x - BOX, y = p.y - BOX, s = 2 * BOX;
  ctx.fillStyle = 'rgba(0,0,0,0.35)';
  ctx.beginPath(); ctx.ellipse(p.x, FLOOR + 2, BOX * 1.05, 3, 0, 0, Math.PI * 2); ctx.fill();
  if (redHot) { ctx.shadowColor = '#ff2a1a'; ctx.shadowBlur = 18; }
  const g = ctx.createLinearGradient(x, y, x, y + s);
  g.addColorStop(0, mix(c, '#ffffff', 0.45));
  g.addColorStop(0.55, c);
  g.addColorStop(1, mix(c, '#000000', 0.35));
  rr(x, y, s, s, 4); ctx.fillStyle = g; ctx.fill();
  ctx.shadowBlur = 0; ctx.shadowColor = 'transparent';
  rr(x + 1.5, y + 1.5, s - 3, s - 3, 3); ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 1; ctx.stroke();
  rr(x, y, s, s, 4); ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.stroke();
  ctx.fillStyle = textOn(c);
  ctx.font = `bold ${p.s.length > 3 ? 9 : 13}px "Segoe UI", Arial`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(p.s, p.x, p.y + 1);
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
  drawLiquid();
  for (const p of parts) if (p.kind === 'gas') drawGas(p, now);
  for (const p of parts) if (p.kind === 'box') drawBox(p);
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
  return {x: e.clientX - r.left, y: e.clientY - r.top};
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

cv.addEventListener('pointerdown', e => {
  const {x, y} = cvXY(e);
  const p = pick(x, y);
  pressed = {x: e.clientX, y: e.clientY, p};
  if (p) { drag = p; p.vx = 0; p.vy = 0; }
});
window.addEventListener('pointermove', e => {
  if (!drag || drag.dead) return;
  const {x, y} = cvXY(e);
  const r = rad(drag);
  const nx = Math.max(r, Math.min(W - r, x)), ny = Math.max(r, Math.min(FLOOR - r, y));
  drag.vx = (nx - drag.x) * 60; drag.vy = (ny - drag.y) * 60;
  drag.x = nx; drag.y = ny;
  contactMerge(drag);
});
window.addEventListener('pointerup', e => {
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
window.addEventListener('pointercancel', () => { drag = null; pressed = null; });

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
  const g = DOCK[activeGroup];
  for (const s of g.items) {
    if (q && !s.toLowerCase().includes(q)) continue;
    const c = document.createElement('button');
    c.className = 'chip' + (g.display ? ' static' : '') + (USED.has(s) ? '' : ' dim');
    c.textContent = s;
    c.dataset.s = g.display ? '' : s;
    c.title = g.display ? STATE_AR[PHYS[s].st] : s;
    if (!g.display) {
      c.style.background = COLOR[s] || '#ddd';
      c.onclick = () => selectEl(s);
      if (s === current) c.classList.add('on');
    }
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
  W = Math.max(320, room.clientWidth || 800);
  cv.width = W; cv.height = H;
}
window.addEventListener('resize', resize);
if (window.ResizeObserver) new ResizeObserver(resize).observe(room);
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
            .replace("__USED__", json.dumps(USED_ELEMENTS)))


# ---------- عرض المواد في تبويب الاستكشاف ----------
def bubbles(items):
    units = [key for key, n in items for _ in range(n)]
    if not units:
        return '<span class="empty">لا يوجد شيء</span>'
    out = []
    for k in units:
        st = PHYS[k]["st"]
        c = COLOR[k]
        if st == "l":
            style = f"background:linear-gradient(180deg,#e6f5ff 0%,{c} 45%,{c} 100%);color:{text_on(c)}"
            cls = "mol liq"
        elif st == "g":
            style = f"border-color:{c};color:#e8ecf7"
            cls = "mol gas"
        else:
            style = (f"background:radial-gradient(circle at 35% 30%,#ffffff 0%,{c} 45%,"
                     f"{shade(c, -0.5)} 130%);color:{text_on(c)}")
            cls = "mol"
        out.append(f'<div class="{cls}" style="{style}" title="{STATE_AR[st]}">{k}</div>')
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
</style>
""", unsafe_allow_html=True)

st.title("🧪 مختبر التفاعلات الكيميائية")
tab1, tab2 = st.tabs(["🧫 المختبر التفاعلي", "📚 استكشف التفاعلات"])

# ===== التبويب الأول: مختبر تفاعلي =====
with tab1:
    st.caption("اضغط في أي مكان لإضافة العنصر تحت المؤشر. الماء يسيل ويتجمع، والمكعبات تقع وتصطدم، "
               "والحرارة من الشريط تسخّن أو تبرّد المواد. اسحب مادة فوق أخرى لدمجهما.")
    components.html(LAB_HTML, height=1020)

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