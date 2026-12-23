import colorsys
import json
import re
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
from fractions import Fraction as _Fr
from math import gcd as _gcd, lcm as _lcm
import itertools as _it
def _num_at(f, i):
    j = i
    while j < len(f) and f[j].isdigit():
        j += 1
    return (int(f[i:j]) if j > i else 1), j
def _counts(f):
    stack, i = [{}], 0
    while i < len(f):
        c = f[i]
        if c == "(":
            stack.append({}); i += 1
        elif c == ")":
            n, i = _num_at(f, i + 1)
            top = stack.pop()
            for k, v in top.items():
                stack[-1][k] = stack[-1].get(k, 0) + v * n
        else:
            m = re.match(r"[A-Z][a-z]?", f[i:])
            if m:
                e = m.group()
                n, i = _num_at(f, i + len(e))
                stack[-1][e] = stack[-1].get(e, 0) + n
            else:
                i += 1
    return stack[0]
def _balance(reacts, prods):
    spp = list(reacts) + list(prods)
    cs = [_counts(x) for x in spp]
    els = sorted(set().union(*[set(c) for c in cs]))
    n = len(spp)
    rows = [[_Fr(cs[j].get(e, 0) * (1 if j < len(reacts) else -1)) for j in range(n)] for e in els]
    piv, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                f_ = rows[i][c]
                rows[i] = [a - f_ * b for a, b in zip(rows[i], rows[r])]
        piv.append(c); r += 1
        if r == len(rows):
            break
    free = [c for c in range(n) if c not in piv]
    if len(free) != 1:
        return None
    vec = [_Fr(0)] * n
    vec[free[0]] = _Fr(1)
    for i, pc in enumerate(piv):
        vec[pc] = -rows[i][free[0]]
    if any(v <= 0 for v in vec):
        return None
    L = 1
    for v in vec:
        L = _lcm(L, v.denominator)
    ints = [int(v * L) for v in vec]
    g = 0
    for x in ints:
        g = _gcd(g, x)
    return [x // g for x in ints]
def _sub(sym, n):
    if n == 1:
        return sym
    return f"({sym}){n}" if len(re.findall(r"[A-Z]", sym)) > 1 else f"{sym}{n}"
def _salt(cat, cq, an, aq):
    g = _gcd(cq, aq)
    return _sub(cat, aq // g) + _sub(an, cq // g)
def _insoluble(c, a):
    if c in ("Na", "K", "Li", "NH4"):
        return False
    if a in ("NO3", "CH3COO"):
        return False
    if a in ("Cl", "Br", "I"):
        return c in ("Ag", "Pb")
    if a == "F":
        return c in ("Ca", "Mg", "Ba", "Pb")
    if a == "SO4":
        return c in ("Ba", "Pb", "Ca", "Ag")
    return True
_gen = {}
_seen = {(frozenset([r[1], r[3]]), frozenset(p for p, _ in r[5]))
         for rs in CATEGORIES.values() for r in rs}
_need = max(0, 560 - sum(len(v) for v in CATEGORIES.values()))
_count = [0]
def _store(cat, A, ca, B, cb, prods, name):
    key = (frozenset([A, B]), frozenset(p for p, _ in prods))
    if _count[0] >= _need or A == B or key in _seen or ({p for p, _ in prods} & {A, B}):
        return False
    _seen.add(key)
    _gen.setdefault(cat, []).append((name, A, ca, B, cb, prods))
    _count[0] += 1
    return True
def _add(cat, A, B, prods, name=None):
    if _count[0] >= _need or A == B:
        return
    pf = [p for p, _ in prods]
    key = (frozenset([A, B]), frozenset(pf))
    if key in _seen or (set(pf) & {A, B}):
        return
    bal = _balance([A, B], pf)
    if bal is None:
        return
    nm = name or f"{A} + {B} → " + " + ".join(pf)
    _store(cat, A, bal[0], B, bal[1], [(p, n) for p, n in zip(pf, bal[2:])], nm)
_METALS = {"Li": [1], "Na": [1], "K": [1], "Rb": [1], "Cs": [1], "Mg": [2], "Ca": [2], "Sr": [2], "Ba": [2],
           "Al": [3], "Zn": [2], "Fe": [2, 3], "Cu": [1, 2], "Ag": [1], "Pb": [2], "Sn": [2, 4], "Ni": [2],
           "Co": [2], "Mn": [2], "Cr": [3]}
_NONMETAL = [("Cl2", "Cl", 1), ("Br2", "Br", 1), ("I2", "I", 1), ("F2", "F", 1), ("O2", "O", 2)]
_ACIDS = [("HCl", "Cl", 1), ("H2SO4", "SO4", 2), ("HNO3", "NO3", 1), ("CH3COOH", "CH3COO", 1),
          ("HBr", "Br", 1), ("HI", "I", 1)]
_BASES = [("Na", 1), ("K", 1), ("Li", 1), ("Ca", 2), ("Mg", 2), ("Ba", 2), ("Al", 3), ("Fe", 3), ("Cu", 2), ("Zn", 2)]
_OXCAT = [("Na", 1), ("K", 1), ("Li", 1), ("Ca", 2), ("Mg", 2), ("Ba", 2), ("Zn", 2), ("Cu", 2), ("Al", 3), ("Fe", 3), ("Pb", 2)]
_CATI = [("Na", 1), ("K", 1), ("Li", 1), ("Ag", 1), ("NH4", 1), ("Ca", 2), ("Mg", 2), ("Ba", 2), ("Cu", 2),
         ("Zn", 2), ("Pb", 2), ("Fe", 3), ("Al", 3)]
_ANI = [("Cl", 1), ("Br", 1), ("I", 1), ("F", 1), ("NO3", 1), ("SO4", 2), ("CO3", 2), ("OH", 1), ("PO4", 3),
        ("CH3COO", 1), ("S", 2)]
for M, vs in _METALS.items():
    for v in vs:
        for X2, an, aq in _NONMETAL:
            pr = _salt(M, v, an, aq)
            if X2 == "O2":
                nm = f"{M} combustion → {pr}"
            else:
                nm = f"{M} burning with {X2} → {pr}"
            _add("فلز مع لافلز", M, X2, [(pr, 1)], name=nm)
for M, vs in _METALS.items():
    if M in ("Ag", "Cu"):
        continue
    for v in vs:
        for ac, an, aq in _ACIDS:
            _add("فلز مع حمض", M, ac, [(_salt(M, v, an, aq), 1), ("H2", 1)])
for bc, bq in _BASES:
    base = _salt(bc, bq, "OH", 1)
    for ac, an, aq in _ACIDS:
        _add("حمض مع قاعدة", ac, base, [(_salt(bc, bq, an, aq), 1), ("H2O", 1)])
for oc, oq in _OXCAT:
    oxide = _salt(oc, oq, "O", 2)
    for ac, an, aq in _ACIDS:
        _add("أكسيد مع حمض", oxide, ac, [(_salt(oc, oq, an, aq), 1), ("H2O", 1)])
for (c1, q1), (c2, q2) in _it.combinations(_CATI, 2):
    for (a1, r1), (a2, t2) in _it.permutations(_ANI, 2):
        if not (_insoluble(c1, a2) or _insoluble(c2, a1)):
            continue
        R1 = _salt(c1, q1, a1, r1)
        R2 = _salt(c2, q2, a2, t2)
        P1 = _salt(c1, q1, a2, t2)
        P2 = _salt(c2, q2, a1, r1)
        _add("تبادل أيونات (راسب)", R1, R2, [(P1, 1), (P2, 1)])
def _add_fixed(cat, A, ca, B, cb, prods, name):
    key = (frozenset([A, B]), frozenset(p for p, _ in prods))
    if key in _seen:
        return
    _store(cat, A, ca, B, cb, prods, name)
for n in range(1, 11):
    A = f"C{n}H{2 * n + 2}"
    _add_fixed("احتراق هيدروكربونات", A, 2, "O2", 3 * n + 1, [("CO2", 2 * n), ("H2O", 2 * n + 2)], f"{A} combustion")
for n in range(2, 9):
    A = f"C{n}H{2 * n}"
    _add_fixed("احتراق هيدروكربونات", A, 2, "O2", 3 * n, [("CO2", 2 * n), ("H2O", 2 * n)], f"{A} combustion")
for _name, _rxns in _gen.items():
    CATEGORIES[_name] = _rxns
ALL_RXN = [r for rs in CATEGORIES.values() for r in rs]
SPECIES = sorted(set(ELEMENT_SYMBOLS) | {s for r in ALL_RXN for s in [r[1], r[3]] + [p for p, _ in r[5]]})
PALETTE = ["#9ccbff", "#ff9a9a", "#a9b8ff", "#c8c8d0", "#8fe6a8", "#d4b8ff",
           "#ffc68a", "#fff08a", "#ffb8e0", "#a0f0f0", "#e0ffb0", "#ffd8b0"]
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
COLOR["H2O"] = "#2a9df4"
COLOR["Br2"] = "#b5452c"
COLOR["Hg"] = "#c9d1d9"
COLOR["H2SO4"] = "#ffd27a"
COLOR["C2H5OH"] = "#f5e6a8"
COLOR["CH3COOH"] = "#eef6ff"
COLOR["HNO3"] = "#f4f48a"
COLOR["CS2"] = "#cfe9b8"
STATE_AR = {"l": "سائل", "g": "غاز", "s": "صلب"}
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
SIMPLE = re.compile(r"[A-Z][a-z]?2?")
ELEMENTS = [s for s in SPECIES if SIMPLE.fullmatch(s)]
COMPOUNDS = [s for s in SPECIES if not SIMPLE.fullmatch(s)]
RULES_JSON = json.dumps([
    {"name": r[0], "A": r[1], "ca": r[2], "B": r[3], "cb": r[4],
     "prods": [[p, n] for p, n in r[5]]}
    for r in ALL_RXN
], ensure_ascii=False)
LANTHANIDES = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
ACTINIDES = ["Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es", "Fm", "Md", "No", "Lr"]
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
USED_ELEMENTS = sorted({e for r in ALL_RXN for s in [r[1], r[3]] + [p for p, _ in r[5]]
                         for e in re.findall(r"[A-Z][a-z]?", s) if e in ELEMENT_SYMBOLS})
def state_props(s, st):
    """الفيزياء حسب الحالة: s = صلب (مكعب)، l = سائل (قطرات)، g = غاز. up = تسارع للأعلى، m = كتلة"""
    if st == "s":
        return dict(st="s", kind="box", up=0.0, d=0.9995, e=0.25, mu=0.5, fr=0.9, m=3.0)
    if st == "l":
        return dict(st="l", kind="liq", up=0.0, d=0.999, e=0.1, mu=0.1, fr=0.97, m=1.0)
    if s in LIGHT_GASES or s == "H2O":
        return dict(st="g", kind="gas", up=14.0, d=0.98, e=0.5, mu=0.0, fr=1.0, m=0.4)
    if s in HEAVY_GASES:
        return dict(st="g", kind="gas", up=-4.0, d=0.98, e=0.5, mu=0.0, fr=1.0, m=0.9)
    return dict(st="g", kind="gas", up=0.0, d=0.98, e=0.5, mu=0.0, fr=1.0, m=0.6)
PHASE_DATA = {
    "H": (-259, -253), "H2": (-259, -253), "He": (-272, -269), "Li": (181, 1342), "Be": (1287, 2470),
    "B": (2076, 3927), "C": (3550, 4827), "N": (-210, -196), "N2": (-210, -196), "O": (-218, -183),
    "O2": (-218, -183), "F": (-220, -188), "F2": (-220, -188), "Ne": (-248, -246), "Na": (98, 883),
    "Mg": (650, 1090), "Al": (660, 2470), "Si": (1414, 3265), "P": (44, 280), "S": (115, 445),
    "Cl": (-101, -34), "Cl2": (-101, -34), "Ar": (-189, -186), "K": (64, 759), "Ca": (842, 1484),
    "Sc": (1541, 2836), "Ti": (1668, 3287), "Cr": (1907, 2671), "Mn": (1246, 2061), "Fe": (1538, 2862),
    "Co": (1495, 2927), "Ni": (1455, 2913), "Cu": (1085, 2562), "Zn": (420, 907), "Ga": (30, 2204),
    "Ge": (938, 2833), "As": (614, 614), "Se": (221, 685), "Br": (-7, 59), "Br2": (-7, 59),
    "Kr": (-157, -153), "Rb": (39, 688), "Sr": (777, 1382), "Y": (1526, 3345), "Zr": (1855, 4409),
    "Mo": (2623, 4639), "Ag": (962, 2162), "Cd": (321, 767), "In": (157, 2072), "Sn": (232, 2602),
    "Sb": (631, 1587), "Te": (450, 988), "I": (114, 184), "I2": (114, 184), "Xe": (-112, -108),
    "Cs": (28, 671), "Ba": (727, 1897), "W": (3422, 5555), "Pt": (1768, 3825), "Au": (1064, 2856),
    "Hg": (-39, 357), "Pb": (327, 1749), "Bi": (271, 1564), "Rn": (-71, -62), "Ra": (700, 1737),
    "Th": (1750, 4788), "U": (1135, 4131),
    "H2O": (0, 100), "CO2": (-78, -78), "CO": (-205, -191), "SO2": (-72, -10), "SO3": (17, 45),
    "NO2": (-11, 21), "NO": (-164, -152), "NH3": (-78, -33), "HCl": (-114, -85), "HBr": (-87, -67),
    "HI": (-51, -35), "HF": (-83, 20), "H2S": (-86, -60), "CH4": (-182, -162), "C2H6": (-183, -89),
    "C3H8": (-188, -42), "C2H4": (-169, -104), "C2H2": (-81, -81), "C2H5OH": (-114, 78),
    "CH3OH": (-98, 65), "CH3COOH": (17, 118), "H2SO4": (10, 337), "HNO3": (-42, 83),
    "CS2": (-112, 46), "C2H4Br2": (9, 131), "PCl3": (-93, 76), "CH3Cl": (-98, -24),
    "BrCl": (-66, 5), "ICl": (27, 97), "BCl3": (-107, 13), "SiCl4": (-70, 57), "SnCl4": (-33, 114),
    "TiCl4": (-24, 136), "PCl5": (166, 167), "AlCl3": (192, 180), "NaOH": (318, 1388),
    "KOH": (406, 1327), "NaCl": (801, 1465), "KCl": (770, 1420), "NaNO3": (307, 380),
    "NH4Cl": (338, 338), "XeF4": (117, 118),
}
NONMETAL_SYM = {"H", "He", "B", "C", "N", "O", "F", "Ne", "Si", "P", "S", "Cl", "Ar", "Ge", "As",
                "Se", "Br", "Kr", "Te", "I", "Xe"}
def default_phase(s):
    if SIMPLE.fullmatch(s):
        return (800, 1500)
    syms = re.findall(r"[A-Z][a-z]?", s)
    if all(e in NONMETAL_SYM for e in syms):
        return (-50, 100)
    return (800, 1500)
PHASE = {s: PHASE_DATA.get(s) or default_phase(s) for s in SPECIES}
PSTATE = {s: {st: state_props(s, st) for st in "slg"} for s in SPECIES}
ELEM_AR = {
    "H": "هيدروجين", "He": "هيليوم", "Li": "ليثيوم", "B": "بورون", "C": "كربون", "N": "نيتروجين",
    "O": "أكسجين", "F": "فلور", "Ne": "نيون", "Na": "صوديوم", "Mg": "ماغنيسيوم", "Al": "ألومنيوم",
    "Si": "سيليكون", "P": "فوسفور", "S": "كبريت", "Cl": "كلور", "Ar": "أرغون", "K": "بوتاسيوم",
    "Ca": "كالسيوم", "Cr": "كروم", "Mn": "منغنيز", "Fe": "حديد", "Co": "كوبالت", "Ni": "نيكل",
    "Cu": "نحاس", "Zn": "خارصين", "Ga": "غاليوم", "Ge": "جرمانيوم", "As": "زرنيخ", "Se": "سيلينيوم",
    "Br": "بروم", "Kr": "كريبتون", "Rb": "روبيديوم", "Sr": "سترونشيوم", "Mo": "موليبدينوم",
    "Ag": "فضة", "Cd": "كادميوم", "Sn": "قصدير", "Sb": "أنتيمون", "I": "يود", "Xe": "زينون",
    "Cs": "سيزيوم", "Ba": "باريوم", "W": "تنغستن", "Pt": "بلاتين", "Au": "ذهب", "Hg": "زئبق",
    "Pb": "رصاص", "Bi": "بزموت", "Ti": "تيتانيوم", "Rn": "رادون", "Ra": "راديوم", "U": "يورانيوم",
}
FACTS = {
    "H": "أخف عنصر، وأكثر عنصر موجود في الكون.",
    "He": "غاز خامل، يُستخدم لملء البالونات.",
    "O": "ضروري للتنفس، وتقريباً 21% من الهواء.",
    "N": "تقريباً 78% من الهواء الجوي.",
    "C": "أساس كل المركبات العضوية، وله أشكال مثل الماس والجرافيت.",
    "Na": "فلز ناعم يتفاعل بعنف مع الماء.",
    "Cl": "غاز أخضر مصفر وسام، ومكون من ملح الطعام.",
    "Fe": "أكثر الفلزات استخداماً، والصدأ هو أكسيده.",
    "Cu": "موصل ممتاز للكهرباء، ويدخل في صناعة الأسلاك.",
    "Au": "لا يتأكسد بسهولة، ولهذا يبقى لامعاً.",
    "Hg": "الفلز الوحيد السائل في درجة حرارة الغرفة.",
    "I": "صلب بنفسجي يتصعد إلى بخار عند تسخينه.",
    "Mg": "يحترق بلهب أبيض ساطع.",
    "Al": "خفيف وقوي، ومقاوم للتآكل بفضل طبقة أكسيد تحميه.",
    "Si": "أساس الرقائق الإلكترونية.",
    "S": "مركباته مثل H2S لها رائحة مميزة.",
    "K": "فلز ناعم يتفاعل بعنف مع الماء.",
    "Ca": "مهم لبناء العظام والأسنان.",
    "Ag": "أفضل موصل للكهرباء بين العناصر.",
    "Pb": "كثافته عالية، وكان يُستخدم في الأنابيب قديماً.",
    "H2O": "مادة الحياة الأساسية، ويتمدد عند تجمده.",
    "CO2": "يتحول من الصلب إلى غاز مباشرة عند -78°C.",
    "CO": "غاز سام عديم اللون والرائحة.",
    "SO2": "غاز له رائحة نفاذة، ويسبب الأمطار الحمضية.",
    "NH3": "غاز له رائحة نفاذة، ويُستخدم في صناعة الأسمدة.",
    "CH4": "الغاز الطبيعي، وأبسط المركبات العضوية.",
    "C2H5OH": "الكحول الإيثيلي الموجود في المشروبات والوقود.",
    "CH3COOH": "حمض الخليك، وهو الذي يعطي الخل طعمه.",
    "H2SO4": "حمض قوي يُستخدم في البطاريات والصناعة.",
    "HCl": "حمض الهيدروكلوريك، ويوجد في المعدة بتركيز ضعيف.",
    "HF": "حمض يذيب الزجاج.",
    "NaOH": "قاعدة قوية تُسمى الصودا الكاوية.",
    "NaCl": "ملح الطعام.",
    "Fe2O3": "الصدأ.",
    "C6H12O6": "السكر الأساسي الذي تستخدمه الخلايا للحصول على الطاقة.",
}
USES = {
    "H": ["وقود الصواريخ وخلايا الوقود", "يُستخدم في تصنيع الأمونيا"],
    "He": ["ملء البالونات والمناطيد لخفته", "تبريد المغناطيسات الفائقة التوصيل"],
    "O": ["ضروري لتنفس الكائنات الحية", "يُستخدم في المستشفيات ولحام المعادن"],
    "N": ["تبريد العينات الطبية (بصورة سائلة)", "يدخل في صناعة الأسمدة"],
    "C": ["أساس الوقود الأحفوري والبلاستيك", "الماس للمجوهرات والقطع الصناعية"],
    "Na": ["يدخل في صناعة الملح والصابون", "مصابيح الصوديوم للإنارة"],
    "Mg": ["سبائك خفيفة للطائرات والسيارات", "يدخل في الألعاب النارية لضوئه الساطع"],
    "Al": ["عبوات التغليف وأواني الطبخ", "هياكل الطائرات لخفته وقوته"],
    "Si": ["الرقائق الإلكترونية وأشباه الموصلات", "صناعة الزجاج"],
    "P": ["صناعة الأسمدة وأعواد الثقاب", "يدخل في تركيب الحمض النووي"],
    "S": ["صناعة حمض الكبريتيك والمطاط", "المبيدات الزراعية"],
    "Cl": ["تعقيم مياه الشرب وحمامات السباحة", "يدخل في صناعة المبيضات والبلاستيك"],
    "K": ["الأسمدة الزراعية", "ضروري لعمل الأعصاب والعضلات"],
    "Ca": ["بناء العظام والأسنان", "يدخل في صناعة الإسمنت"],
    "Fe": ["صناعة الفولاذ والإنشاءات", "يدخل في تركيب الهيموغلوبين بالدم"],
    "Cu": ["الأسلاك الكهربائية لموصليته العالية", "أواني الطبخ والعملات"],
    "Zn": ["طلاء الحديد لمنع الصدأ (الجلفنة)", "يدخل في البطاريات والمراهم"],
    "Ag": ["المجوهرات والأواني الفاخرة", "أفضل موصل كهربائي، يُستخدم بالدوائر الدقيقة"],
    "Au": ["المجوهرات لعدم تأكسده", "دوائر إلكترونية دقيقة ومكونات الفضاء"],
    "Hg": ["موازين الحرارة القديمة والمفاتيح الكهربائية", "مصابيح الفلورسنت"],
    "Pb": ["بطاريات السيارات", "الدروع الواقية من الإشعاع"],
    "I": ["تطهير الجروح (صبغة اليود)", "ضروري لعمل الغدة الدرقية"],
    "Sn": ["طلاء العلب المعدنية", "سبائك اللحام"],
    "W": ["خيوط المصابيح المتوهجة", "أدوات القطع فائقة الصلابة"],
    "Pt": ["المحولات الحفازة بالسيارات", "المجوهرات الفاخرة"],
    "Ni": ["البطاريات القابلة للشحن", "سبائك مقاومة للصدأ"],
    "Cr": ["طلاء الكروم اللامع", "صناعة الفولاذ المقاوم للصدأ"],
    "H2O": ["ضروري لكل أشكال الحياة", "مذيب عام في الصناعة والمختبرات"],
    "CO2": ["إطفاء الحرائق", "الثلج الجاف للتبريد وغاز المشروبات الغازية"],
    "NH3": ["صناعة الأسمدة الزراعية", "يدخل في مواد التنظيف"],
    "CH4": ["الغاز الطبيعي للتدفئة والطهي", "وقود لتوليد الكهرباء"],
    "C2H5OH": ["المشروبات الكحولية", "مطهر ووقود حيوي"],
    "CH3COOH": ["الخل للطبخ والتخليل", "صناعة البلاستيك"],
    "H2SO4": ["بطاريات السيارات", "صناعة الأسمدة والمنظفات"],
    "HCl": ["تنظيف المعادن", "يساعد على هضم الطعام في المعدة"],
    "NaOH": ["صناعة الصابون والورق", "تنظيف المجاري"],
    "NaCl": ["تمليح وحفظ الطعام", "إذابة الثلج على الطرق"],
    "O2": ["التنفس الصناعي بالمستشفيات", "اللحام بالأكسجين"],
    "N2": ["تعبئة أكياس رقائق البطاطس لمنع الفساد", "تبريد الأنسجة الحيوية"],
}
HAZARDS = {
    "H": ["غاز قابل للاشتعال بشدة وقد ينفجر"],
    "He": ["استنشاقه بكميات كبيرة يسبب الاختناق (قلة أكسجين)"],
    "O": ["بتركيز عالٍ جداً يزيد خطر الحرائق"],
    "F": ["غاز شديد السمية والتآكل، خطر حتى بكميات صغيرة"],
    "Cl": ["غاز سام يهيّج الجهاز التنفسي والعينين"],
    "Na": ["يتفاعل بعنف مع الماء وقد يشتعل أو ينفجر"],
    "K": ["يتفاعل بعنف شديد مع الماء وينتج حرارة ولهب"],
    "Hg": ["سام عصبي، يتراكم في الجسم عند التعرض المتكرر"],
    "Pb": ["سام تراكمي يضر الجهاز العصبي خصوصاً عند الأطفال"],
    "As": ["سام شديد حتى بكميات قليلة"],
    "Cd": ["سام ويضر الكلى عند التعرض الطويل"],
    "Rn": ["غاز مشع، يسبب سرطان الرئة عند التعرض الطويل"],
    "Ra": ["عنصر مشع خطير، يسبب أضراراً إشعاعية بالجسم"],
    "U": ["مشع وسام كيميائياً، يضر الكلى"],
    "Br": ["سائل سام وشديد التآكل، يهيّج الجلد والعين"],
    "H2SO4": ["حمض شديد التآكل، يسبب حروقاً خطيرة بالجلد"],
    "HCl": ["حمض قوي يسبب حروقاً وتهيّج الجهاز التنفسي"],
    "HF": ["شديد الخطورة، يخترق الجلد ويضر العظام رغم أنه حمض ضعيف"],
    "NaOH": ["قاعدة قوية تسبب حروقاً كيميائية شديدة"],
    "NH3": ["غاز نفاذ يهيّج العين والجهاز التنفسي بالتركيز العالي"],
    "CO": ["غاز سام قاتل، يمنع الدم من حمل الأكسجين"],
    "SO2": ["يهيّج الجهاز التنفسي ويسبب الأمطار الحمضية"],
    "CH3OH": ["سام، قد يسبب العمى أو الوفاة عند شربه"],
    "C6H6": ["مادة مسرطنة معروفة"],
    "CS2": ["سام وقابل للاشتعال بسهولة شديدة"],
    "Cl2": ["غاز سام يهيّج الجهاز التنفسي والعينين"],
    "O3": ["يهيّج الرئتين عند استنشاقه رغم فائدته بطبقة الجو العليا"],
}
SAFE_NOTE = "لا توجد مخاطر معروفة مهمة بالاستخدام العادي، لكن يُفضّل الحذر مع أي مادة كيميائية."
WIKI_TITLE = {
    "H2O": "ماء", "CO2": "ثنائي أكسيد الكربون", "NH3": "أمونيا", "CH4": "ميثان",
    "C2H5OH": "إيثانول", "CH3COOH": "حمض الخليك", "H2SO4": "حمض الكبريتيك",
    "HCl": "حمض الهيدروكلوريك", "NaOH": "هيدروكسيد الصوديوم", "NaCl": "كلوريد الصوديوم",
    "CO": "أول أكسيد الكربون", "SO2": "ثاني أكسيد الكبريت", "O2": "أكسجين", "N2": "نيتروجين",
    "H2": "هيدروجين", "Cl2": "كلور", "CH3OH": "ميثانول", "C6H12O6": "غلوكوز",
    "Fe2O3": "أكسيد الحديد الثلاثي", "HF": "فلوريد الهيدروجين", "HNO3": "حمض النيتريك",
    "KOH": "هيدروكسيد البوتاسيوم", "NH4Cl": "كلوريد الأمونيوم",
}
INFO = {}
for _e in TABLE_DATA:
    INFO[_e["s"]] = {"z": _e["z"], "row": _e["r"], "col": _e["c"], "cat": CAT_NAME[_e["k"]]}
for _s in SPECIES:
    INFO.setdefault(_s, {"cat": "جزيء عنصر" if SIMPLE.fullmatch(_s) else "مركب"})
for _s, _ar in ELEM_AR.items():
    INFO[_s]["ar"] = _ar
for _s, _f in FACTS.items():
    INFO[_s]["fact"] = _f
for _s, _u in USES.items():
    INFO.setdefault(_s, {})["uses"] = _u
for _s, _h in HAZARDS.items():
    INFO.setdefault(_s, {})["hazards"] = _h
for _s in SPECIES:
    wiki = WIKI_TITLE.get(_s) or INFO[_s].get("ar") or (_s if SIMPLE.fullmatch(_s) else None)
    if wiki:
        INFO[_s]["wiki"] = wiki
    if not INFO[_s].get("ar") and _s in WIKI_TITLE:
        INFO[_s]["ar"] = WIKI_TITLE[_s]
BURN_RE = re.compile(r"combustion|burn|oxidation|thermite|blast furnace|ostwald|reforming|contact process", re.I)
RULES_JSON = json.dumps([
    {"name": r[0], "A": r[1], "ca": r[2], "B": r[3], "cb": r[4],
     "prods": [[p, n] for p, n in r[5]], "burn": bool(BURN_RE.search(r[0]))}
    for r in ALL_RXN
], ensure_ascii=False)
DOCK = ([{"k": "all", "name": "الكل", "items": [e["s"] for e in TABLE_DATA]}]
        + [{"k": k, "name": CAT_NAME[k], "items": [e["s"] for e in TABLE_DATA if e["k"] == k]} for k in CAT_NAME]
        + [{"k": "compound", "name": "المركبات", "items": COMPOUNDS}])
MASS_NUM = [1, 4, 7, 9, 11, 12, 14, 16, 19, 20, 23, 24, 27, 28, 31, 32, 35, 40, 39, 40,
    45, 48, 51, 52, 55, 56, 59, 59, 64, 65, 70, 73, 75, 79, 80, 84, 85, 88, 89, 91,
    93, 96, 98, 101, 103, 106, 108, 112, 115, 119, 122, 128, 127, 131, 133, 137, 139, 140, 141, 144,
    145, 150, 152, 157, 159, 163, 165, 167, 169, 173, 175, 178, 181, 184, 186, 190, 192, 195, 197, 201,
    204, 207, 209, 209, 210, 222, 223, 226, 227, 232, 231, 238, 237, 244, 243, 247, 247, 251, 252, 257,
    258, 259, 262, 267, 268, 269, 270, 269, 278, 281, 282, 285, 286, 289, 290, 293, 294, 294]
assert len(MASS_NUM) == len(ELEMENT_SYMBOLS), "mass table size"
AMAS = dict(zip(ELEMENT_SYMBOLS, MASS_NUM))
ZMAP = {e["s"]: e["z"] for e in TABLE_DATA}
ELEM_AR_FULL = dict(ELEM_AR)
ELEM_AR_FULL.update({
    "H": "هيدروجين", "He": "هيليوم", "Li": "ليثيوم", "Be": "بريليوم", "B": "بورون", "C": "كربون",
    "N": "نيتروجين", "O": "أكسجين", "F": "فلور", "Ne": "نيون", "Na": "صوديوم", "Mg": "ماغنيسيوم",
    "Al": "ألومنيوم", "Si": "سيليكون", "P": "فوسفور", "S": "كبريت", "Cl": "كلور", "Ar": "أرغون",
    "K": "بوتاسيوم", "Ca": "كالسيوم", "Ti": "تيتانيوم", "V": "فاناديوم", "Cr": "كروم", "Mn": "منغنيز",
    "Fe": "حديد", "Co": "كوبالت", "Ni": "نيكل", "Cu": "نحاس", "Zn": "خارصين", "Ga": "غاليوم",
    "Ge": "جرمانيوم", "As": "زرنيخ", "Se": "سيلينيوم", "Br": "بروم", "Kr": "كريبتون", "Rb": "روبيديوم",
    "Sr": "سترونشيوم", "Y": "إيتريوم", "Zr": "زركونيوم", "Mo": "موليبدينوم", "Ag": "فضة", "Cd": "كادميوم",
    "In": "إنديوم", "Sn": "قصدير", "Sb": "أنتيمون", "Te": "تيلوريوم", "I": "يود", "Xe": "زينون",
    "Cs": "سيزيوم", "Ba": "باريوم", "La": "لانثانوم", "W": "تنغستن", "Pt": "بلاتين", "Au": "ذهب",
    "Hg": "زئبق", "Pb": "رصاص", "Bi": "بزموت", "Ra": "راديوم", "U": "يورانيوم", "NH4": "أمونيوم",
})
MOL_AR = {
    "H2": "هيدروجين", "O2": "أكسجين", "N2": "نيتروجين", "Cl2": "كلور", "Br2": "بروم", "I2": "يود",
    "F2": "فلور", "H2O": "ماء", "CO2": "ثاني أكسيد الكربون", "CO": "أول أكسيد الكربون",
    "SO2": "ثاني أكسيد الكبريت", "SO3": "ثالث أكسيد الكبريت", "NO": "أكسيد النيتريك",
    "NO2": "ثاني أكسيد النيتروجين", "NH3": "أمونيا", "CH4": "ميثان", "C2H6": "إيثان", "C3H8": "بروبان",
    "C2H4": "إيثين", "C2H2": "إيثاين", "C2H5OH": "إيثانول", "CH3OH": "ميثانول", "CH3COOH": "حمض الخليك",
    "H2SO4": "حمض الكبريتيك", "HCl": "حمض الهيدروكلوريك", "HNO3": "حمض النيتريك",
    "HBr": "حمض الهيدروبروميك", "HI": "حمض الهيدرويوديك", "HF": "حمض الهيدروفلوريك",
    "H2S": "كبريتيد الهيدروجين", "H2CO3": "حمض الكربونيك", "H2SO3": "حمض الكبريتوز",
    "NaOH": "هيدروكسيد الصوديوم", "KOH": "هيدروكسيد البوتاسيوم", "CH3COONa": "أسيتات الصوديوم",
    "CH3COOC2H5": "أسيتات الإيثيل", "C2H5ONa": "إيثوكسيد الصوديوم", "C6H12O6": "غلوكوز",
    "CS2": "ثاني كبريتيد الكربون", "NaH": "هيدريد الصوديوم", "LiH": "هيدريد الليثيوم", "CaH2": "هيدريد الكالسيوم", "OH": "هيدروكسيل", "NaHCO3": "بيكربونات الصوديوم", "NH4Cl": "كلوريد الأمونيوم",
    "Fe2O3": "أكسيد الحديد (III)", "CH3Cl": "كلورو ميثان", "C2H4Br2": "ثنائي بروميد الإيثيلين",
    "C2H4Cl2": "ثنائي كلورو الإيثيلين", "C2H4Cl2": "ثنائي كلورو الإيثيلين",
}
ANIONS_AR = {"N": "نيتريد", "Cl": "كلوريد", "Br": "بروميد", "I": "يوديد", "F": "فلوريد", "O": "أكسيد", "S": "كبريتيد",
             "NO3": "نترات", "SO4": "كبريتات", "CO3": "كربونات", "OH": "هيدروكسيد", "PO4": "فوسفات",
             "CH3COO": "أسيتات", "HCO3": "بيكربونات"}
ANION_CHG = {"N": 3, "Cl": 1, "Br": 1, "I": 1, "F": 1, "O": 2, "S": 2, "NO3": 1, "SO4": 2, "CO3": 2, "OH": 1,
             "PO4": 3, "CH3COO": 1}
MULTI_VAL = {"Fe", "Cu", "Sn", "Pb", "Cr", "Mn", "Co", "Ni", "Hg", "Au"}
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI"}

def ar_species(s):
    if s in MOL_AR:
        return MOL_AR[s]
    if s in ELEM_AR_FULL:
        return ELEM_AR_FULL[s]
    for an in sorted(ANIONS_AR, key=len, reverse=True):
        m = re.fullmatch(r"([A-Z][a-z]?)(\d*)\(?" + re.escape(an) + r"\)?(\d*)", s)
        if m and m.group(1) in ELEM_AR_FULL:
            cat, cn, an_n = m.group(1), int(m.group(2) or 1), int(m.group(3) or 1)
            name = ANIONS_AR[an] + " ال" + ELEM_AR_FULL[cat]
            if cat in MULTI_VAL:
                v = ANION_CHG[an] * an_n // cn
                if v in ROMAN:
                    name += f" ({ROMAN[v]})"
            return name
    if s.startswith("NH4") and s[3:] in ANIONS_AR:
        return ANIONS_AR[s[3:]] + " الأمونيوم"
    return s

def ar_rxn(r):
    _, A, _, B, _, prods = r
    return f"تفاعل {ar_species(A)} مع {ar_species(B)} ينتج " + " و".join(ar_species(p) for p, _ in prods)

GUIDE = [{"cat": cat, "ar": ar_rxn(r), "eq": equation(r), "A": r[1], "ca": r[2], "B": r[3], "cb": r[4],
          "ra": ar_species(r[1]), "rb": ar_species(r[3]), "hot": bool(BURN_RE.search(r[0]))}
         for cat, rs in CATEGORIES.items() for r in rs]
GUIDE_JSON = json.dumps(GUIDE, ensure_ascii=False)


# ================= الواجهة (PySide6) =================
import sys, math, random, time, threading, urllib.request, urllib.parse
from html import escape
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF, QObject, Signal, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QRadialGradient, QPolygonF, QPixmap, QShortcut, QKeySequence
from PySide6.QtWidgets import *

MAX_UNITS, MAX_VOL = 300, 1000
PAIRS = {}
for r in ALL_RXN:
    PAIRS.setdefault(frozenset((r[1], r[3])), []).append(r)

def phase_of(s, t):
    mp, bp = PHASE[s]
    return "s" if t < mp else ("l" if t < bp else "g")

class P:
    def __init__(self, s, x, y, vx=0, vy=0, vol=1):
        self.s, self.x, self.y, self.vx, self.vy, self.vol = s, x, y, vx, vy, vol
        self.dead, self.seed, self.st = False, random.random() * 6, "s"
    @property
    def r(self):
        base = {"s": 20, "l": 9, "g": 13}[self.st]
        return min(100, base * self.vol ** (1 / 3))

def label(q, rect, text, color, size):
    q.setPen(QColor(color))
    q.setFont(QFont("Segoe UI", max(6, int(size)), QFont.Bold))
    q.drawText(rect, Qt.AlignCenter, text)

def molecule(formula):
    """مواقع الذرات والروابط (شكل توضيحي مو دقيق علمياً)"""
    n = _counts(formula)
    atoms = [e for e, k in n.items() for _ in range(k)][:30]
    if "C" in n:
        hubs = [i for i, e in enumerate(atoms) if e == "C"]
    else:
        e0 = min((e for e in n if e != "H"), key=lambda e: n[e], default=atoms[0])
        hubs = [i for i, e in enumerate(atoms) if e == e0]
    pos, bonds = [(0, 0, 0)] * len(atoms), []
    for k, i in enumerate(hubs):
        pos[i] = ((k - (len(hubs) - 1) / 2) * 1.1, .25 * (-1) ** k if len(hubs) > 1 else 0, 0)
        if k:
            bonds.append((hubs[k - 1], i))
    rest = sorted((i for i in range(len(atoms)) if i not in hubs), key=lambda i: atoms[i] == "H")
    oxygens = []
    for k, i in enumerate(rest):
        host = hubs[k % len(hubs)]
        if atoms[i] == "H" and oxygens:  # مثل الأحماض: الهيدروجين يرتبط بالأكسجين
            host = oxygens.pop(0)
        elif atoms[i] == "O" and atoms[hubs[0]] != "O":
            oxygens.append(i)
        a = k * 2.39996
        y = 1 - 2 * (k + .5) / len(rest)
        h = math.sqrt(max(0, 1 - y * y))
        pos[i] = tuple(c + d for c, d in zip(pos[host], (math.cos(a) * h, y, math.sin(a) * h)))
        bonds.append((host, i))
    mid = [sum(c) / len(atoms) for c in zip(*pos)]
    return atoms, [tuple(c - m for c, m in zip(v, mid)) for v in pos], bonds

def draw_mol(q, formula, cx, cy, size, angle, tilt, flat=False):
    atoms, pos, bonds = molecule(formula)
    if flat:
        angle = tilt = 0
    span = max([math.hypot(*v) for v in pos] + [.5]) + .5
    unit = size / span
    pts = []
    for x, y, z in pos:
        x, z = x * math.cos(angle) + z * math.sin(angle), z * math.cos(angle) - x * math.sin(angle)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        f = 1 if flat else 5 / (5 - z / span)
        pts.append((cx + x * unit * f, cy + y * unit * f, z, f))
    q.setPen(QPen(QColor("#c9d3ea"), max(2, unit * .13)))
    for a, b in bonds:
        q.drawLine(QPointF(*pts[a][:2]), QPointF(*pts[b][:2]))
    for (x, y, z, f), e in sorted(zip(pts, atoms), key=lambda t: t[0][2]):
        r = unit * f * (.28 if e == "H" else .4)
        c = QColor({"H": "#f5f7fa", "O": "#ff5a5a", "C": "#5b6575", "N": "#4f7dff"}.get(e, COLOR.get(e, "#b0bec5")))
        if flat:
            q.setBrush(c)
        else:
            g = QRadialGradient(x - r * .3, y - r * .3, r * 1.5)
            g.setColorAt(0, c.lighter(160))
            g.setColorAt(1, c.darker(170))
            q.setBrush(QBrush(g))
        q.setPen(Qt.NoPen)
        q.drawEllipse(QPointF(x, y), r, r)
        if r > 7:
            label(q, QRectF(x - r, y - r, 2 * r, 2 * r), e, text_on(c.name()), r * .7)

# شروط تقريبية: (أقل حرارة، إضافات، هل اللهب يكفي)
CONDITIONS = {
    "Haber": (400, ("catalyst", "pressure"), False), "Contact": (450, ("catalyst",), False),
    "Ostwald": (850, ("catalyst",), False), "Hydrogenation": (150, ("catalyst",), False),
    "Steam reforming": (800, ("catalyst",), False), "Water-gas": (350, ("catalyst",), False),
    "Hydration of ethylene": (300, ("catalyst", "pressure"), False),
    "Methane chlorination": (-273, ("light",), False), "Hydrogen chloride": (-273, ("light",), False),
    "Blast furnace": (900, (), False), "Thermite": (1300, (), True), "thermite": (1300, (), True),
    "Water formation": (500, (), True), "Methane combustion": (580, (), True),
    "Carbon combustion": (700, (), True), "Sulfur burning": (250, (), True), "Magnesium burning": (470, (), True),
    "Rusting": (20, (), False), "Ester": (60, ("catalyst",), False),
}
NEEDS_AR = {"catalyst": "عامل حفاز", "pressure": "ضغط عالي", "light": "ضوء UV"}

def condition(name):
    if "(atoms)" in name:  # الذرات المفردة نشطة وتتفاعل مباشرة
        return (-273, (), False)
    for key, value in CONDITIONS.items():
        if key in name:
            return value
    return (300, (), True) if BURN_RE.search(name) else (-273, (), False)

def need_text(name):
    t, extra, flame = condition(name)
    parts = [f"{t}°C أو أكثر" + (" (أو لهب)" if flame else "")] if t > -273 else []
    return " + ".join(parts + [NEEDS_AR[e] for e in extra]) or "يصير بحرارة الغرفة"

def danger(s):
    if s in ("F2", "F", "Cl2", "Cl", "Na", "K", "Rb", "Cs", "HF", "CO", "H2SO4", "Hg", "Rn", "U", "Ra", "As"):
        return 92
    return 65 if s in HAZARDS else 20

class SmoothScroll(QScrollArea):
    def __init__(self):
        super().__init__()
        self.anim = QPropertyAnimation(self.verticalScrollBar(), b"value", self)
        self.anim.setDuration(450)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.goal = 0

    def wheelEvent(self, e):
        bar = self.verticalScrollBar()
        if self.anim.state() != QPropertyAnimation.Running:
            self.goal = bar.value()
        self.goal = max(0, min(bar.maximum(), self.goal - e.angleDelta().y()))
        self.anim.stop()
        self.anim.setStartValue(bar.value())
        self.anim.setEndValue(self.goal)
        self.anim.start()
        e.accept()

class Loader(QObject):
    """يجيب صورة ونبذة المادة من ويكيبيديا العربية بالخلفية"""
    done = Signal(str, bytes, str)

    def fetch(self, s, title):
        def work():
            img, text = b"", ""
            try:
                head = {"User-Agent": "ChemLab/1.0 (educational app)"}
                def get(url):
                    with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=8) as f:
                        return f.read()
                j = json.loads(get("https://ar.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title)))
                text = j.get("extract", "")
                if "thumbnail" in j:
                    img = get(j["thumbnail"]["source"])
            except (OSError, ValueError):
                pass
            self.done.emit(s, img, text)
        threading.Thread(target=work, daemon=True).start()

class Room(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.parts, self.flashes = win, [], []
        self.drag, self.press = None, None
        self.view3d, self.toast, self.toast_time = True, "", 0
        self.setMinimumSize(420, 750)
        self.setCursor(Qt.CrossCursor)

    def add(self, s, x, y, n):
        n = min(n, MAX_UNITS - len(self.parts))
        cols = max(1, math.ceil(math.sqrt(max(n, 1))))
        for k in range(n):
            p = P(s, x + (k % cols - cols / 2) * 22 + random.random(), y - (k // cols) * 22)
            p.st = phase_of(s, self.win.temp.value())
            self.parts.append(p)
        if n <= 0:
            self.win.say("المختبر مليان، امسح شي عشان تكمل.")

    def step(self, dt):
        w, floor = self.width(), self.height() - 26
        t, g = self.win.temp.value(), self.win.grav.value() / 100
        heat = (t - 25) / 100
        for p in self.parts:
            p.st = phase_of(p.s, t)
            if p is not self.drag:
                if p.st == "g":
                    lift = -14 if p.s in LIGHT_GASES else (4 if p.s in HEAVY_GASES else 0)
                    kick = 600 * max(0.15, 1 + heat) * dt
                    p.vx = (p.vx + random.uniform(-.5, .5) * kick) * 0.98
                    p.vy = (p.vy + random.uniform(-.5, .5) * kick + lift * g * dt) * 0.98
                    v = math.hypot(p.vx, p.vy)
                    if v > 80:
                        p.vx, p.vy = p.vx * 80 / v, p.vy * 80 / v
                else:
                    p.vy += 900 * g * dt
                    p.vx *= 0.99
                p.x += p.vx * dt
                p.y += p.vy * dt
            r = p.r
            if self.win.funnel.isChecked() and p.st != "g" and p is not self.drag:
                for x1, y1, x2, y2 in self.glass():
                    dx, dy = x2 - x1, y2 - y1
                    k = max(0, min(1, ((p.x - x1) * dx + (p.y - y1) * dy) / (dx * dx + dy * dy)))
                    ox, oy = p.x - x1 - k * dx, p.y - y1 - k * dy
                    d, lim = math.hypot(ox, oy), min(r, 22)
                    if 0 < d < lim:
                        nx, ny = ox / d, oy / d
                        p.x, p.y = p.x + nx * (lim - d), p.y + ny * (lim - d)
                        vn = min(0, p.vx * nx + p.vy * ny)
                        p.vx, p.vy = p.vx - vn * nx, p.vy - vn * ny
            if p.x < r or p.x > w - r:
                p.vx *= -0.4
            if p.y < r:
                p.vy *= -0.4
            if p.y > floor - r:
                p.vy, p.vx = -p.vy * 0.2, p.vx * 0.9
            p.x = max(r, min(w - r, p.x))
            p.y = max(r, min(floor - r, p.y))
        self.interact(heat)
        if self.win.elec.isChecked():
            self.electrolysis(dt)
        self.parts = [p for p in self.parts if not p.dead]

    def glass(self):
        c, f = self.width() / 2, self.height() - 26
        return [(c - 130, f - 450, c - 30, f - 340), (c + 130, f - 450, c + 30, f - 340),
                (c - 30, f - 340, c - 30, f - 290), (c + 30, f - 340, c + 30, f - 290),
                (c - 45, f - 230, c - 45, f - 180), (c + 45, f - 230, c + 45, f - 180),
                (c - 45, f - 180, c - 140, f), (c + 45, f - 180, c + 140, f), (c - 140, f, c + 140, f)]

    def interact(self, heat):
        grid = {}
        big = max([p.r for p in self.parts], default=20)
        cell = max(64, 2 * big + 12)
        for p in self.parts:
            gx, gy = int(p.x // cell), int(p.y // cell)
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for q in grid.get((gx + i, gy + j), []):
                        self.pair(q, p, heat)
            grid.setdefault((gx, gy), []).append(p)

    def pair(self, a, b, heat):
        if a.dead or b.dead:
            return
        dx, dy = b.x - a.x, b.y - a.y
        d, R = math.hypot(dx, dy) or 0.01, a.r + b.r
        if d > R + 4:
            return
        if a.s == b.s and a.st == b.st == "l" and a.vol + b.vol <= MAX_VOL:
            total = a.vol + b.vol
            a.x, a.y = (a.x * a.vol + b.x * b.vol) / total, (a.y * a.vol + b.y * b.vol) / total
            a.vol, b.dead = total, True
            if self.drag is b:
                self.drag = a
            return
        if frozenset((a.s, b.s)) in PAIRS:
            fast = math.hypot(b.vx - a.vx, b.vy - a.vy) > 70 or self.drag in (a, b)
            rate = 1 + 8 * heat if heat >= 0 else max(0.02, 1 + heat)
            if random.random() < (1 if fast else 0.02) * rate and self.react(a, b):
                return
        if d < R and not (a.st == "g" or b.st == "g"):
            push, nx, ny = (R - d) / 2, dx / d, dy / d
            for p, sign in ((a, -1), (b, 1)):
                if p is not self.drag:
                    p.x += sign * nx * push
                    p.y += sign * ny * push
                    p.vx *= 0.9
                    p.vy *= 0.9

    def react(self, a, b):
        mx, my = (a.x + b.x) / 2, (a.y + b.y) / 2
        near = sorted((q for q in self.parts if not q.dead and math.hypot(q.x - mx, q.y - my) < 100 + a.r + b.r),
                      key=lambda q: math.hypot(q.x - mx, q.y - my))
        for name, A, ca, B, cb, prods in PAIRS[frozenset((a.s, b.s))]:
            burn = bool(BURN_RE.search(name))
            tmin, extra, flame = condition(name)
            on = {k: btn.isChecked() for k, btn in self.win.extras.items()}
            hot = self.win.temp.value() >= tmin or (flame and on["flame"])
            if not hot or not all(on[e] for e in extra):
                self.win.hint_need(name)
                continue
            need = {A: ca}
            need[B] = need.get(B, 0) + cb
            if any(sum(q.vol for q in near if q.s == s) < n for s, n in need.items()):
                continue
            for s, n in need.items():
                for q in near:
                    if q.s == s and n > 0:
                        used = min(q.vol, n)
                        q.vol, n = q.vol - used, n - used
                        q.dead = q.vol <= 0
            for s, n in prods:
                for _ in range(n):
                    p = P(s, mx + random.uniform(-25, 25), my + random.uniform(-25, 25))
                    p.st = phase_of(s, self.win.temp.value())
                    self.parts.append(p)
                self.win.discover(s)
            self.flashes.append([mx, my, 0.0])
            self.win.say(("🔥 " if burn else "• ") + f"{name}: {equation((name, A, ca, B, cb, prods))}")
            return True
        return False

    def electrolysis(self, dt):
        for p in list(self.parts):
            near_edge = p.x < 80 or p.x > self.width() - 80
            if p.s == "H2O" and p.st == "l" and p.vol >= 2 and near_edge and not p.dead:
                if random.random() < self.win.cur.value() / 100 * 1.2 * dt:
                    p.vol -= 2
                    p.dead = p.vol <= 0
                    for s, off in (("H2", -14), ("H2", 14), ("O2", 0)):
                        q = P(s, p.x + off, p.y - p.r - 14, off * 2, -50)
                        q.st = phase_of(s, self.win.temp.value())
                        self.parts.append(q)

    def paintEvent(self, _):
        q = QPainter(self)
        q.setRenderHint(QPainter.Antialiasing)
        w, h, t = self.width(), self.height(), self.win.temp.value()
        q.fillRect(self.rect(), QColor("#11141d"))
        q.setPen(QColor(120, 150, 220, 25))
        for x in range(0, w, 40):
            q.drawLine(x, 0, x, h)
        for y in range(0, h, 40):
            q.drawLine(0, y, w, y)
        if self.view3d:
            def poly(color, *pts):
                q.setBrush(QColor(color))
                q.setPen(QPen(QColor("#33487e"), 1))
                q.drawPolygon(QPolygonF([QPointF(*a) for a in pts]))
            L, R, T, B = w * .1, w * .9, h * .08, h - 110
            poly("#141824", (0, 0), (L, T), (L, B), (0, h))
            poly("#141824", (w, 0), (R, T), (R, B), (w, h))
            poly("#1b2130", (L, T), (R, T), (R, B), (L, B))
            poly("#232a3d", (L, B), (R, B), (w, h), (0, h))
            q.setPen(QColor(120, 160, 255, 45))
            for i in range(11):
                q.drawLine(QPointF(L + (R - L) * i / 10, B), QPointF(w * i / 10, h))
                q.drawLine(QPointF(L + (R - L) * i / 10, T), QPointF(L + (R - L) * i / 10, B))
        if t != 25:
            k = int(min(1, abs(t - 25) / 100) * 70)
            q.fillRect(self.rect(), QColor(255, 40, 20, k) if t > 25 else QColor(40, 120, 255, k))
        if not self.view3d:
            q.fillRect(0, h - 26, w, 26, QColor("#2a3553"))
        if self.win.elec.isChecked():
            for x, c, sign in ((6, "#3d8bff", "−"), (w - 18, "#ff5a4a", "+")):
                q.fillRect(x, h - 276, 12, 250, QColor(c))
                label(q, QRectF(x - 6, h - 302, 24, 24), sign, "white", 16)
        for p in self.parts:
            r, c = p.r, QColor("#32a8ff" if p.s == "H2O" and p.st == "l" else
                               "#bfe9ff" if p.s == "H2O" and p.st == "s" else COLOR[p.s])
            grad = QRadialGradient(p.x - r * .3, p.y - r * .3, r * 1.4)
            grad.setColorAt(0, c.lighter(160))
            grad.setColorAt(1, c.darker(150))
            if self.view3d and p.st != "g":
                k = max(.35, 1 - (h - 26 - p.y - r) / h)
                q.setPen(Qt.NoPen)
                q.setBrush(QColor(0, 0, 0, int(110 * k)))
                q.drawEllipse(QPointF(p.x, h - 24), r * k * 1.2, r * k * .3)
                if p.st == "s" and self.shape_is_cube():
                    d, x0, y0 = r * .55, p.x - r, p.y - r
                    for color, pts in ((c.lighter(130), ((0, 0), (d, -d), (2 * r + d, -d), (2 * r, 0))),
                                       (c.darker(170), ((2 * r, 0), (2 * r + d, -d), (2 * r + d, 2 * r - d), (2 * r, 2 * r)))):
                        q.setBrush(color)
                        q.drawPolygon(QPolygonF([QPointF(x0 + a, y0 + b) for a, b in pts]))
            if p.st == "g":
                fill = QColor(c)
                fill.setAlpha(70)
                q.setBrush(fill)
                q.setPen(QPen(c, 1.5))
            else:
                q.setBrush(QBrush(grad))
                q.setPen(Qt.NoPen)
            if self.view3d and len(molecule(p.s)[0]) > 1:
                if p.st != "s":  # قطرة أو فقاعة شفافة والجزيء داخلها
                    fill = QColor(c)
                    fill.setAlpha(60)
                    q.setBrush(fill)
                    q.setPen(QPen(c, 1))
                    q.drawEllipse(QPointF(p.x, p.y), r * 1.3, r * 1.3)
                draw_mol(q, p.s, p.x, p.y, r * 1.2, self.win.mol.angle + p.seed, .4)
                label(q, QRectF(p.x - 50, p.y + r, 100, 20), p.s if p.vol == 1 else f"{p.s} ×{p.vol}", "white", 10)
                continue
            if p.st != "s":
                q.drawEllipse(QPointF(p.x, p.y), r, r)
            elif self.win.shape.currentIndex() == 1:
                q.drawRoundedRect(QRectF(p.x - r, p.y - r, 2 * r, 2 * r), 6, 6)
            else:
                pts = []
                for i in range(11):
                    k = r * (0.9 + 0.15 * math.sin(i * 2.7 + p.seed))
                    pts.append(QPointF(p.x + k * math.cos(i * math.tau / 11), p.y + k * math.sin(i * math.tau / 11)))
                q.drawPolygon(QPolygonF(pts))
            if self.view3d:
                q.setPen(Qt.NoPen)
                q.setBrush(QColor(255, 255, 255, 110))
                q.drawEllipse(QPointF(p.x - r * .35, p.y - r * .4), r * .22, r * .13)
            text = p.s if p.vol == 1 else f"{p.s}\n×{p.vol}"
            if r >= 9:
                label(q, QRectF(p.x - 60, p.y - 30, 120, 60), text,
                      "white" if p.st == "g" else text_on(c.name()), min(22, r * .5))
        if self.win.funnel.isChecked():
            q.setPen(QPen(QColor(190, 225, 255, 190), 4, Qt.SolidLine, Qt.RoundCap))
            for x1, y1, x2, y2 in self.glass():
                q.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        if self.win.extras["flame"].isChecked():
            label(q, QRectF(w / 2 - 40, h - 26, 80, 26), "🔥🔥", "#ffb74d", 16)
        for f in self.flashes:
            q.setBrush(Qt.NoBrush)
            q.setPen(QPen(QColor(255, 170, 60, int(255 * max(0, 1 - f[2]))), 3))
            q.drawEllipse(QPointF(f[0], f[1]), 10 + f[2] * 40, 10 + f[2] * 40)

        if self.toast_time > 0:
            box = QRectF(w - 330, 14, 316, 54)
            q.setPen(QPen(QColor("#68d391"), 2))
            q.setBrush(QColor(14, 24, 48, 240))
            q.drawRoundedRect(box, 10, 10)
            label(q, box, self.toast, "#8fe6a8", 12)

    def shape_is_cube(self):
        return self.win.shape.currentIndex() == 1

    def mousePressEvent(self, e):
        x, y = e.position().x(), e.position().y()
        hit = next((p for p in reversed(self.parts) if math.hypot(p.x - x, p.y - y) <= p.r + 4), None)
        if e.button() == Qt.RightButton:
            if hit:
                hit.dead = True
                self.parts.remove(hit)
            self.drag = self.press = None
            return
        self.drag, self.press = hit, (x, y)

    def mouseMoveEvent(self, e):
        if self.drag:
            x, y = e.position().x(), e.position().y()
            self.drag.vx, self.drag.vy = (x - self.drag.x) * 20, (y - self.drag.y) * 20
            self.drag.x, self.drag.y = x, y

    def mouseReleaseEvent(self, e):
        x, y = e.position().x(), e.position().y()
        if self.press and math.hypot(x - self.press[0], y - self.press[1]) < 5:
            if self.drag:
                self.win.select(self.drag.s)
            else:
                self.add(self.win.current, x, y, self.win.count.value())
        self.drag = self.press = None

class Mol(QWidget):
    """مجسم دوار: ذرة بمداراتها، أو جزيء"""
    def __init__(self):
        super().__init__()
        self.s, self.angle, self.flat = "H", 0.0, False
        self.setFixedHeight(280)
        self.tilt, self.zoom, self.last = .35, 1.0, None
        self.setCursor(Qt.OpenHandCursor)

    def paintEvent(self, _):
        q = QPainter(self)
        q.setRenderHint(QPainter.Antialiasing)
        q.fillRect(self.rect(), QColor("#111a3a"))
        atoms = [e for e, n in _counts(self.s).items() for _ in range(n)]
        if len(atoms) > 1:
            draw_mol(q, self.s, self.width() / 2, self.height() / 2, 105 * self.zoom,
                     self.angle, self.tilt, self.flat)
            return
        items = []  # (x, y, z, radius, color, text)

        def sphere(n, R):
            for i in range(n):
                y = 0 if n == 1 else 1 - 2 * i / (n - 1)
                k, th = math.sqrt(max(0, 1 - y * y)), i * 2.39996
                yield math.cos(th) * k * R, y * R, math.sin(th) * k * R

        if len(atoms) == 1:
            z = ZMAP[atoms[0]]
            nucleons = min(z, 30) + min(AMAS[atoms[0]] - z, 30)
            for i, pos in enumerate(sphere(nucleons, 18)):
                items.append((*pos, 7, "#ff5f6d" if i % 2 == 0 else "#9aa6c9", ""))
            left, shell = z, 0
            for cap in (2, 8, 8, 18, 18, 32, 32):
                n, R = min(cap, left), 40 + shell * 12
                for i in range(n):
                    a = i * math.tau / n + self.angle * 3 / (shell + 1)
                    items.append((R * math.cos(a), R * math.sin(a) * .8, R * math.sin(a) * .5, 4, "#5ef0ff", ""))
                left, shell = left - n, shell + 1
                if left <= 0:
                    break
        else:
            atoms = atoms[:30]
            for sym, pos in zip(atoms, sphere(len(atoms), 35 + 8 * math.sqrt(len(atoms)))):
                items.append((*pos, 20, COLOR[sym], sym))
        angle = 0 if self.flat else self.angle
        ca, sa = math.cos(angle), math.sin(angle)
        cx, cy = self.width() / 2, self.height() / 2
        cb, sb, k = math.cos(0 if self.flat else self.tilt), math.sin(0 if self.flat else self.tilt), self.zoom
        turned = []
        for x, y, z, r, c, t in items:
            x, z = x * ca + z * sa, z * ca - x * sa
            y, z = y * cb - z * sb, y * sb + z * cb
            f = k * 400 / (400 - z)  # منظور: القريب أكبر
            turned.append((x * f, y * f, z, r * f, c, t))
        for x, y, z, r, c, text in sorted(turned, key=lambda i: i[2]):
            grad = QRadialGradient(cx + x - r * .3, cy + y - r * .3, r * 1.5)
            grad.setColorAt(0, QColor(c).lighter(160))
            grad.setColorAt(1, QColor(c).darker(160))
            q.setBrush(QBrush(grad))
            q.setPen(Qt.NoPen)
            q.drawEllipse(QPointF(cx + x, cy + y), r, r)
            if text:
                label(q, QRectF(cx + x - r, cy + y - r, 2 * r, 2 * r), text, text_on(c), 10)

    def mol_press(self, e):
        self.last = e.position()

    def mol_move(self, e):
        if self.last is not None:
            d = e.position() - self.last
            self.angle += d.x() * .01
            self.tilt = max(-1.4, min(1.4, self.tilt - d.y() * .01))
            self.last = e.position()

    mousePressEvent, mouseMoveEvent = mol_press, mol_move

    def mouseReleaseEvent(self, e):
        self.last = None

    def wheelEvent(self, e):
        self.zoom = max(.5, min(2.5, self.zoom * (1.1 if e.angleDelta().y() > 0 else .9)))

def slider(lo, hi, val):
    s = QSlider(Qt.Horizontal)
    s.setRange(lo, hi)
    s.setValue(val)
    s.setFixedWidth(90)
    return s

class Win(QWidget):
    def __init__(self):
        super().__init__()
        self.current, self.known, self.paused = "H", set(), False
        self.setWindowTitle("🧪 مختبر الكيمياء")
        root = QVBoxLayout(self)
        def button(text, check=False, tip=""):
            b = QPushButton(text)
            b.setCheckable(check)
            b.setToolTip(tip)
            b.setFocusPolicy(Qt.NoFocus)
            b.setCursor(Qt.PointingHandCursor)
            return b

        def group(title, stretch=1):
            box = QGroupBox(title)
            grid = QGridLayout(box)
            top.addWidget(box, stretch)
            return grid

        head = QHBoxLayout()
        title = QLabel("🧪 مختبر الكيمياء")
        title.setObjectName("title")
        self.badge, self.total = QLabel(), QLabel()
        self.badge.setObjectName("badge")
        self.pause = button("⏸ إيقاف", tip="مسافة")
        clear = button("🗑 امسح الكل", tip="Delete")
        self.view = button("التبديل إلى 2D", True, "V")
        self.view.setChecked(True)
        self.funnel = button("⚱️ قمع ودورق", True)
        helpb, leave = button("⌨️ الاختصارات"), button("✕ خروج", tip="Esc")
        leave.setObjectName("exit")
        head.addWidget(title)
        head.addWidget(self.badge)
        head.addWidget(self.total)
        head.addStretch()
        for b in (self.pause, clear, self.view, self.funnel, helpb, leave):
            head.addWidget(b)
        root.addLayout(head)

        top = QHBoxLayout()
        root.addLayout(top)
        heat = group("🌡️ الحرارة", 3)
        self.temp = slider(-273, 1500, 25)
        self.temp.setMaximumWidth(16777215)
        degrees = QSpinBox()
        degrees.setRange(-273, 1500)
        degrees.setSuffix(" °C")
        degrees.setValue(25)
        degrees.setSingleStep(25)
        degrees.valueChanged.connect(self.temp.setValue)
        self.temp.valueChanged.connect(degrees.setValue)
        self.tlabel = QLabel()
        self.tlabel.hide()
        heat.addWidget(self.temp, 0, 0, 1, 3)
        heat.addWidget(degrees, 0, 3)
        for i, (text, value) in enumerate((("❄️ تجميد", -50), ("🏠 الغرفة", 25), ("🔥 تسخين", 600), ("🌋 أقصى", 1500))):
            b = button(text)
            b.clicked.connect(lambda _=False, v=value: self.temp.setValue(v))
            heat.addWidget(b, 1, i)

        move = group("🎛️ الحركة والإضافة", 3)
        self.speed, self.grav, self.cur = slider(0, 300, 100), slider(0, 200, 100), slider(0, 100, 40)
        self.count, self.shape = QSpinBox(), QComboBox()
        self.count.setRange(1, MAX_UNITS)
        self.shape.addItems(["حجر", "مكعب"])
        self.elec = button("⚡ كهرباء", True)
        for i, (text, widget) in enumerate((("السرعة", self.speed), ("الجاذبية", self.grav), ("التيار", self.cur))):
            move.addWidget(QLabel(text), i, 0)
            move.addWidget(widget, i, 1)
        move.addWidget(QLabel("العدد"), 0, 2)
        move.addWidget(self.count, 0, 3)
        move.addWidget(QLabel("الصلب"), 1, 2)
        move.addWidget(self.shape, 1, 3)
        move.addWidget(self.elec, 2, 2, 1, 2)

        cond = group("⚗️ ظروف التفاعل", 2)
        self.extras = {}
        for i, (key, text) in enumerate((("flame", "🔥 لهب"), ("catalyst", "⚗️ حفاز"), ("pressure", "🗜️ ضغط"), ("light", "💡 ضوء UV"))):
            self.extras[key] = button(text, True)
            cond.addWidget(self.extras[key], i // 2, i % 2)

        keys = {"Space": self.toggle_pause, "Delete": self.clear, "V": self.view.toggle,
                "F": self.extras["flame"].toggle, "Esc": self.close}
        for key, action in keys.items():
            QShortcut(QKeySequence(key), self, action)
        leave.clicked.connect(self.close)
        helpb.clicked.connect(lambda: QMessageBox.information(self, "الاختصارات",
            "ضغطة: إضافة المادة المختارة\nسحب: تحريك ودمج\nزر يمين: حذف مادة\nمسافة: إيقاف وتشغيل\n"
            "Delete: مسح الكل\nV: تبديل 2D و3D\nF: لهب\nEsc: خروج"))
        self.warned = {}
        page = QWidget()
        page.setMinimumHeight(1300)
        cols = QHBoxLayout(page)
        area = SmoothScroll()
        area.setWidgetResizable(True)
        area.setWidget(page)
        root.addWidget(area, 1)
        left, mid, right = QVBoxLayout(), QVBoxLayout(), QVBoxLayout()
        self.info, self.log = QTextBrowser(), QTextBrowser()
        self.pic, self.cache = QLabel(), {}
        self.pic.setFixedHeight(180)
        self.pic.setAlignment(Qt.AlignCenter)
        self.loader = Loader()
        self.loader.done.connect(self.got_picture)
        left.addWidget(self.pic)
        self.safety = QProgressBar()
        self.safety.setRange(0, 100)
        left.addWidget(self.safety)
        left.addWidget(self.info, 2)
        left.addWidget(self.log, 1)

        toggle = QPushButton(f"📘 دليل التفاعلات ({len(GUIDE)} تفاعل)")
        self.guide = QWidget()
        gl = QVBoxLayout(self.guide)
        self.gq, self.gcat, self.glist = QLineEdit(), QComboBox(), QListWidget()
        self.gq.setPlaceholderText("ابحث… واضغط على التفاعل مرتين لتجربته")
        self.gcat.addItems(["كل الأنواع"] + list(CATEGORIES))
        self.glist.setFixedHeight(180)
        for w in (self.gq, self.gcat, self.glist):
            gl.addWidget(w)
        self.guide.hide()
        self.room = Room(self)
        hint = QLabel("اضغط في المختبر لإضافة المادة · اسحب أي مادة لتحريكها أو دمجها")
        self.tabs, self.search = QComboBox(), QLineEdit()
        self.tabs.addItems([g["name"] for g in DOCK])
        self.search.setPlaceholderText("ابحث بالرمز…")
        chips = QWidget()
        self.chips = QGridLayout(chips)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(chips)
        scroll.setFixedHeight(320)
        dock = QHBoxLayout()
        dock.addWidget(self.tabs)
        dock.addWidget(self.search)
        for w in (toggle, self.guide, self.room, hint):
            mid.addWidget(w, 1 if w is self.room else 0)
        mid.addLayout(dock)
        mid.addWidget(scroll)

        self.mol, self.stats = Mol(), QLabel()
        right.addWidget(self.mol)
        right.addWidget(self.stats)
        right.addStretch()
        for layout, width in ((left, 280), (mid, 0), (right, 290)):
            box = QWidget()
            box.setLayout(layout)
            if width:
                box.setFixedWidth(width)
            cols.addWidget(box)

        self.view.toggled.connect(self.set_view)
        self.pause.clicked.connect(self.toggle_pause)
        clear.clicked.connect(self.clear)
        toggle.clicked.connect(lambda: self.guide.setVisible(self.guide.isHidden()))
        self.temp.valueChanged.connect(lambda v: (self.tlabel.setText(f"{v} °C"), self.select(self.current)))
        self.tabs.currentIndexChanged.connect(self.build_chips)
        self.search.textChanged.connect(self.build_chips)
        self.gq.textChanged.connect(self.build_guide)
        self.gcat.currentIndexChanged.connect(self.build_guide)
        self.glist.itemDoubleClicked.connect(self.try_rxn)
        self.build_chips()
        self.build_guide()
        self.select("H")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(30)

    def tick(self):
        if not self.paused:
            dt = 0.03 * self.speed.value() / 100
            for _ in range(3):
                if dt:
                    self.room.step(dt / 3)
        for f in self.room.flashes:
            f[2] += 0.06
        self.room.flashes = [f for f in self.room.flashes if f[2] < 1]
        self.room.toast_time -= 0.03
        if self.mol.last is None:
            self.mol.angle += 0.02
        worst = max([self.current] + [p.s for p in self.room.parts], key=danger)
        level = danger(worst)
        color = "#e5484d" if level > 80 else "#f5a524" if level > 40 else "#30a46c"
        word = "خطر عالي ☠️" if level > 80 else "انتبه ⚠️" if level > 40 else "آمن نسبياً ✅"
        self.safety.setValue(level)
        self.safety.setFormat(f"السلامة: {word} ({worst})")
        self.safety.setStyleSheet(f"QProgressBar{{text-align:center}} QProgressBar::chunk{{background:{color}}}")
        self.total.setText(f"الأجسام: {len(self.room.parts)}")
        self.room.update()
        self.mol.update()

    def set_view(self, on):
        self.room.view3d, self.mol.flat = on, not on
        self.view.setText("التبديل إلى 2D" if on else "التبديل إلى 3D")

    def hint_need(self, name):
        if time.time() - self.warned.get(name, 0) > 8:
            self.warned[name] = time.time()
            self.say(f"🔒 {name} يحتاج: {need_text(name)}")

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause.setText("▶ تشغيل" if self.paused else "⏸ إيقاف")

    def clear(self):
        self.room.parts.clear()
        self.room.drag = None
        self.log.clear()

    def say(self, text):
        self.log.append(text)

    def discover(self, s):
        if s not in self.known and not SIMPLE.fullmatch(s):
            self.known.add(s)
            self.say(f"🎉 مبروك، تعلمت شي جديد: {s} {ar_species(s)}")
            self.room.toast, self.room.toast_time = f"🎉 اكتشفت: {s}  {ar_species(s)}", 4
            if DOCK[self.tabs.currentIndex()]["k"] == "compound":
                self.build_chips()

    def select(self, s):
        self.current = self.mol.s = s
        t = self.temp.value()
        d, (mp, bp) = INFO[s], PHASE[s]
        self.badge.setText(f"{s} · {STATE_AR[phase_of(s, t)]}")
        def card(title, color, rows):
            body = "".join(f"<div>• {x}</div>" for x in rows)
            return (f"<table width='100%' cellpadding='8' style='margin-top:8px'><tr><td bgcolor='{color}'>"
                    f"<b>{title}</b>{body}</td></tr></table>")
        uses_rx = [r[0] for r in ALL_RXN if s in (r[1], r[3])][:4]
        self.info.setHtml(
            f"<table width='100%' cellpadding='10'><tr><td bgcolor='{COLOR[s]}' align='center'>"
            f"<font color='{text_on(COLOR[s])}' size='6'><b>{s}</b><br>{d.get('ar', '')}</font><br>"
            f"<font color='{text_on(COLOR[s])}'>{d['cat']}</font></td></tr></table>"
            + card("🌡️ الحالة", "#16244a", [f"الآن: {STATE_AR[phase_of(s, t)]}", f"ينصهر: {mp}°C", f"يغلي: {bp}°C"])
            + (card("💡 هل تعلم؟", "#3a2d5c", [d["fact"]]) if "fact" in d else "")
            + card("✅ الفوائد", "#12382c", d.get("uses", ["لا توجد بيانات بعد"]))
            + card("⚠️ المخاطر", "#44201f", d.get("hazards", [SAFE_NOTE]))
            + (card("🔬 جرّب تفاعلاتها", "#232a3d", [f"{n}: {need_text(n)}" for n in uses_rx]) if uses_rx else ""))
        self.show_picture(s)
        title = d.get("wiki")
        if title and s not in self.cache:
            self.cache[s] = (b"", "")
            self.loader.fetch(s, title)
        n = _counts(s)
        protons = sum(ZMAP[e] * k for e, k in n.items())
        mass = sum(AMAS[e] * k for e, k in n.items())
        self.stats.setText(f"<h3>{d.get('ar', s)} ({s})</h3>عدد الذرات: {sum(n.values())}<br>البروتونات: {protons}"
                           f"<br>الإلكترونات: {protons}<br>النيوترونات (تقريباً): {mass - protons}"
                           f"<br>الكتلة التقريبية: {mass}")

    def show_picture(self, s):
        img, text = self.cache.get(s, (b"", ""))
        pix = QPixmap()
        if img and pix.loadFromData(img):
            self.pic.setStyleSheet("")
            self.pic.setPixmap(pix.scaled(270, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.pic.clear()
            self.pic.setText(s)
            self.pic.setStyleSheet(f"background:{COLOR[s]}; color:{text_on(COLOR[s])};"
                                   "font-size:42px; font-weight:bold; border-radius:12px")
        if text:
            self.info.append(f"<p>{escape(text)}</p>")
            self.info.verticalScrollBar().setValue(0)

    def got_picture(self, s, img, text):
        self.cache[s] = (img, text)
        if s == self.current:
            self.select(s)

    def build_chips(self):
        while self.chips.count():
            self.chips.takeAt(0).widget().deleteLater()
        group = DOCK[self.tabs.currentIndex()]
        q = self.search.text().strip().lower()
        for i, s in enumerate(x for x in group["items"] if q in x.lower()):
            b = QPushButton(s)
            if group["k"] == "compound" and s not in self.known:
                b.setEnabled(False)
            else:
                b.setStyleSheet(f"background:{COLOR[s]}; color:{text_on(COLOR[s])}")
                b.clicked.connect(lambda _=False, s=s: self.select(s))
            self.chips.addWidget(b, i // 6, i % 6)

    def build_guide(self):
        q, cat = self.gq.text().strip(), self.gcat.currentText()
        self.glist.clear()
        for g in GUIDE:
            if (self.gcat.currentIndex() == 0 or g["cat"] == cat) and q in g["ar"] + g["eq"]:
                item = QListWidgetItem(f"{g['ar']}\n{g['eq']}")
                item.setData(Qt.UserRole, g)
                self.glist.addItem(item)

    def try_rxn(self, item):
        g = item.data(Qt.UserRole)
        name = next(r[0] for r in ALL_RXN if (r[1], r[3]) == (g["A"], g["B"]))
        tmin, extra, _ = condition(name)
        self.temp.setValue(max(25, tmin))
        for key, button in self.extras.items():
            button.setChecked(key in extra)
        self.say(f"المتطلبات: {need_text(name)}")
        w, h = self.room.width(), self.room.height()
        self.room.add(g["A"], w * 0.45, h - 80, g["ca"])
        self.room.add(g["B"], w * 0.55, h - 80, g["cb"])

STYLE = """
QWidget { background:#0f1117; color:#eef0f6; font-family:'Segoe UI'; font-size:14px; }
QLabel { background:transparent; }
QLabel#title { font-size:22px; font-weight:bold; color:#5eead4; padding:0 8px; }
QLabel#badge { background:#312e81; border-radius:12px; padding:5px 14px; font-weight:bold; }
QGroupBox { background:#181b25; border:1px solid #2a2f40; border-radius:14px; margin-top:14px; padding:10px; font-weight:bold; }
QGroupBox::title { subcontrol-origin:margin; subcontrol-position:top right; right:14px; color:#a5b4fc; }
QGroupBox QWidget { background:#181b25; }
QTextBrowser, QListWidget, QScrollArea { background:#151822; border:1px solid #2a2f40; border-radius:12px; }
QLineEdit, QSpinBox, QComboBox { background:#0f1117; border:1px solid #3a4158; border-radius:8px; padding:6px; min-height:20px; }
QPushButton, QGroupBox QPushButton { background:#252a3a; border:1px solid #353c52; border-radius:10px; padding:8px 14px; font-weight:bold; }
QPushButton:hover { border-color:#5eead4; background:#2e3448; }
QPushButton:checked, QGroupBox QPushButton:checked { background:#0f766e; border-color:#5eead4; }
QPushButton:disabled { color:#555d75; background:#171a24; }
QPushButton#exit:hover { background:#9f1239; border-color:#fb7185; }
QSlider::groove:horizontal { height:8px; background:#2a2f40; border-radius:4px; }
QSlider::handle:horizontal { background:#5eead4; width:20px; margin:-6px 0; border-radius:10px; }
QScrollBar:vertical { background:transparent; width:12px; }
QScrollBar::handle:vertical { background:#3a4158; border-radius:6px; min-height:40px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
QProgressBar { background:#181b25; border:1px solid #2a2f40; border-radius:10px; min-height:26px; font-weight:bold; }
"""

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setLayoutDirection(Qt.RightToLeft)
    app.setStyleSheet(STYLE)
    win = Win()
    win.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)  # بدون شريط عنوان، فما تتحرك
    win.showFullScreen()
    sys.exit(app.exec())
