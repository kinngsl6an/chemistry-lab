from PIL import Image, ImageDraw, ImageFont
import colorsys
import json
import re
import streamlit as st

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


# =================== الواجهة (Streamlit فقط) ===================
RULE_LIST = json.loads(RULES_JSON)
HOT_C = 78
ss = st.session_state
for k, v in {"beaker": {}, "safety": 100, "log": []}.items():
    ss.setdefault(k, v)

def add(sym, n, ppe):
    ss.beaker[sym] = ss.beaker.get(sym, 0) + n
    if sym in _HAZ and not ppe:
        ss.safety = max(0, ss.safety - 15)
        ss.log.insert(0, f"⚠️ أضفت {INFO[sym]['ar']} بدون وقاية كاملة")

def can_react(r):
    a, b = r["A"], r["B"]
    if a == b:
        return ss.beaker.get(a, 0) >= r["ca"] + r["cb"]
    return ss.beaker.get(a, 0) >= r["ca"] and ss.beaker.get(b, 0) >= r["cb"]

def react(temp, quiet=False):
    """تفاعل واحد في كل مرة: تفاعل التجربة المختارة أولاً، ثم الأقرب لنسب الدورق"""
    ready = [r for r in RULE_LIST if can_react(r) and (not r["burn"] or temp >= HOT_C)]
    if not ready:
        if not quiet:
            ss.log.insert(0, "لا يوجد تفاعل جاهز، انظر التلميحات تحت الدورق")
        return
    def score(r):
        exact = ss.beaker[r["A"]] * r["cb"] == ss.beaker[r["B"]] * r["ca"]
        return (r["name"] == ss.get("prefer"), exact, r["ca"] + r["cb"])
    r = max(ready, key=score)
    a, b, ca, cb = r["A"], r["B"], r["ca"], r["cb"]
    times = ss.beaker[a] // (ca + cb) if a == b else min(ss.beaker[a] // ca, ss.beaker[b] // cb)
    ss.beaker[a] -= ca * times
    ss.beaker[b] -= cb * times
    for p, n in r["prods"]:
        ss.beaker[p] = ss.beaker.get(p, 0) + n * times
    ss.beaker = {k: v for k, v in ss.beaker.items() if v > 0}
    ss.prefer = None
    ss.log.insert(0, f"✅ {r['name']} × {times}")

def hints(temp):
    out = []
    for r in RULE_LIST:
        a, b = r["A"], r["B"]
        if a in ss.beaker or b in ss.beaker:
            need = f"{r['ca']} {a} + {r['cb']} {b}"
            heat = f"، وحرارة {HOT_C} أو أكثر" if r["burn"] and temp < HOT_C else ""
            out.append((not (a in ss.beaker and b in ss.beaker), f"{r['name']}: يحتاج {need}{heat}"))
    return [t for _, t in sorted(out)][:5]

def phase(s, t):
    if s in REAL_DATA["mpbp"]:
        mp, bp = REAL_DATA["mpbp"][s]
        return "صلب" if t < mp else "سائل" if t < bp else "غاز"
    return INFO[s]["st"]

def beaker_image(t):
    """يرسم الدورق بمكتبة Pillow: الصلب بالأسفل والسائل فوقه والغاز بالأعلى"""
    img = Image.new("RGB", (640, 440), "#f6f8f9")
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=13)
    d.rounded_rectangle((90, 20, 550, 420), radius=22, fill="#eef3f5", outline="#456", width=4)
    for y in range(80, 400, 40):
        d.line((94, y, 112, y), fill="#789", width=2)
    d.rounded_rectangle((590, 40, 604, 390), radius=7, outline="#789", width=2)
    level = 390 - int((t + 100) / 300 * 350)
    d.rectangle((593, level, 601, 392), fill="#d9480f")
    d.ellipse((583, 378, 611, 406), fill="#d9480f")
    d.text((597, 24), f"{t} C", fill="#12202b", font=font, anchor="mm")
    units = [s for s, n in ss.beaker.items() for _ in range(n)][:96]
    seen = {"صلب": 0, "سائل": 0, "غاز": 0}
    base = {"صلب": 392, "سائل": 290, "غاز": 55}
    for sym in units:
        p = phase(sym, t)
        p = p if p in seen else "صلب"
        i = seen[p]
        seen[p] += 1
        x = 135 + (i % 8) * 52
        y = base[p] + (i // 8) * (36 if p == "غاز" else -36)
        color = REAL_DATA["ppt"].get(sym, [COLOR.get(sym, "#bbbbbb")])[0]
        box = (x - 22, y - 17, x + 22, y + 17)
        if p == "صلب":
            d.rounded_rectangle(box, radius=6, fill=color, outline="#345")
        else:
            d.ellipse(box, fill=color, outline="#345" if p == "سائل" else "#9ab")
        d.text((x, y), sym, fill=text_on(color) if color.startswith("#") else "#000000", font=font, anchor="mm")
    return img

def load_experiment(r):
    _, a, ca, b, cb, _ = r
    ss.beaker = {a: ca}
    ss.beaker[b] = ss.beaker.get(b, 0) + cb
    ss.prefer = r[0]
    ss.log.insert(0, f"🎯 جُهّزت تجربة: {r[0]}")

st.title("🧪 مختبر التفاعلات")
lab, explore = st.tabs(["المختبر", "استكشف التفاعلات"])

with lab:
    with st.expander("🎯 التجارب الجاهزة"):
        exp = st.selectbox("اختر تجربة", ALL_RXN, format_func=lambda x: f"{x[0]}: {equation(x)}")
        if st.button("جهّز التجربة"):
            load_experiment(exp)
    side, main, info = st.columns([1, 3, 1.3])
    with side:
        ppe = all([st.checkbox(x) for x in ("🥽 نظارات", "🧤 قفازات", "🥼 معطف", "🌬 شفاط")])
        qty = st.number_input("عدد الوحدات", 1, 20, 1)
        temp = st.slider("🌡 الحرارة °C", -100, 200, 25)
        if st.button("🚿 غسيل طوارئ"):
            ss.safety = 100
        if st.button("🗑 امسح الكل"):
            ss.beaker, ss.log = {}, []
    with info:
        pick = st.selectbox("العنصر أو المركب", SPECIES, format_func=lambda s: f"{s} - {INFO[s]['ar']}")
        if st.button("➕ أضف", type="primary"):
            add(pick, qty, ppe)
        st.caption(INFO[pick]["warn"])
    with st.expander("🧬 الجدول الدوري (اضغط عنصراً لإضافته)"):
        for row in sorted({p[0] for p in POS.values()}):
            cols = st.columns(18)
            for s, (r_, c) in POS.items():
                if r_ == row and cols[c - 1].button(s, key=f"el_{s}", help=INFO[s]["ar"]):
                    add(s, qty, ppe)
    with main:
        auto = st.toggle("تفاعل تلقائي", value=True)
        pressed = st.button("⚗️ فاعل المواد")
        if pressed or auto:
            react(temp, quiet=not pressed)
        st.image(beaker_image(temp))
        for tip in hints(temp):
            st.caption("💡 " + tip)
    with info:
        st.progress(ss.safety / 100, text=f"السلامة {ss.safety}%")
        if temp >= HOT_C and any(s in REAL_DATA["fla"] for s in ss.beaker):
            st.error("خطر: مادة قابلة للاشتعال مع حرارة عالية")
        for s, n in ss.beaker.items():
            st.write(f"**{s}** × {n} ({phase(s, temp)})")
        if ss.beaker:
            gone = st.selectbox("إزالة مادة", list(ss.beaker))
            if st.button("➖ أزل"):
                ss.beaker.pop(gone, None)
                st.rerun()
        for line in ss.log[:6]:
            st.caption(line)

with explore:
    cat = st.radio("الفئة", list(CATEGORIES), horizontal=True)
    r = st.selectbox("التفاعل", CATEGORIES[cat], format_func=lambda x: x[0])
    _, a, ca, b, cb, prods = r
    c1, c2 = st.columns(2)
    na = c1.number_input(f"وحدات {a}", 0, 100, ca)
    nb = c2.number_input(f"وحدات {b}", 0, 100, cb)
    times, after = run(r, na, nb)
    st.subheader(equation(r))
    st.write(f"النوع (تصنيف تقريبي): **{reaction_type(r)}** | عدد مرات التفاعل: **{times}**")
    stage = st.radio("الحالة", ["قبل", "بعد"], horizontal=True)
    items = [(a, na), (b, nb)] if stage == "قبل" else after
    mass = {s: round(n * sum(ATOMIC_MASS.get(e, 0) * k for e, k in atoms_of(s).items()), 2) for s, n in items}
    st.bar_chart(mass)
    st.metric("مجموع الكتلة (g/mol)", f"{sum(mass.values()):.2f}")

st.info("الدعم الفني (واتساب): 0577691959")
