#!/usr/bin/env python3
"""
Generates data.json: 200 FRQ-style questions (each w/ 3 MCQ-style answer
choices) covering Unit 5 - Reactions, matching the conventions used in
the teacher's OneNote notes and worksheets (activity series, solubility
rules, 5 reaction types, states-of-matter rules, diatomics, etc.)
"""
import json, math, random

random.seed(7)

def gcd(a, b):
    return math.gcd(a, b)

def sub_str(n):
    if n == 1:
        return ""
    digits = "0123456789"
    sub = "₀₁₂₃₄₅₆₇₈₉"
    return "".join(sub[digits.index(c)] for c in str(n))

def pretty_poly(s):
    """Convert any literal digits embedded in a polyatomic symbol (e.g. 'NO3',
    'PO4', 'C2H3O2') into proper unicode subscripts (e.g. 'NO₃', 'PO₄', 'C₂H₃O₂')."""
    return s.translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))

def fmt_part(symbol, count, poly=False):
    """symbol may be a polyatomic group like 'NO₃' or 'OH'. Parentheses are
    added automatically whenever the symbol is a multi-character (polyatomic)
    group and count > 1, regardless of the 'poly' flag (kept for compat)."""
    if count == 1:
        return symbol
    if len(symbol) > 2:
        return f"({symbol}){sub_str(count)}"
    return f"{symbol}{sub_str(count)}"

def ionic_formula(cat_sym, cat_charge, an_sym, an_charge, an_poly=False):
    """cat_charge positive int, an_charge positive int (magnitude)."""
    g = gcd(cat_charge, an_charge)
    cat_sub = an_charge // g
    an_sub = cat_charge // g
    return fmt_part(cat_sym, cat_sub) + fmt_part(an_sym, an_sub, poly=an_poly)

def pick_two_distinct(correct, candidates):
    """Return exactly two candidate strings that are distinct from `correct`
    and from each other, preserving order, with a guaranteed-unique fallback."""
    chosen = []
    for c in candidates:
        if c != correct and c not in chosen:
            chosen.append(c)
        if len(chosen) == 2:
            break
    i = 1
    while len(chosen) < 2:
        filler = f"{correct} [[variant {i}]]"
        if filler != correct and filler not in chosen:
            chosen.append(filler)
        i += 1
    return chosen

def wrong_unreduced(cat_sym, cat_charge, an_sym, an_charge, an_poly=False):
    """Common student error: criss-cross WITHOUT reducing to lowest terms."""
    g = gcd(cat_charge, an_charge)
    if g == 1:
        # already irreducible -- instead produce a different common error:
        # forgetting parentheses / treating poly subscript as simple digit
        cat_sub = an_charge
        an_sub = cat_charge
        return fmt_part(cat_sym, cat_sub) + fmt_part(an_sym, an_sub, poly=an_poly) + " (incorrectly not simplified)"
    cat_sub = an_charge
    an_sub = cat_charge
    return fmt_part(cat_sym, cat_sub) + fmt_part(an_sym, an_sub, poly=an_poly)

QUESTIONS = []
QID = [0]

def add_q(category, topic, prompt, options, correct_idx, explanation):
    QID[0] += 1
    opts = list(options)
    correct_text = opts[correct_idx]
    idxs = list(range(len(opts)))
    random.shuffle(idxs)
    new_opts = [opts[i] for i in idxs]
    new_correct = new_opts.index(correct_text)
    QUESTIONS.append({
        "id": QID[0],
        "category": category,
        "topic": topic,
        "question": prompt,
        "options": new_opts,
        "correct": new_correct,
        "explanation": explanation
    })

# ---------------------------------------------------------------------------
# Data tables (matching course conventions)
# ---------------------------------------------------------------------------

METALS = [
    # name, symbol, charge, activity_rank (lower = more reactive)
    ("lithium", "Li", 1, 1),
    ("potassium", "K", 1, 2),
    ("barium", "Ba", 2, 3),
    ("strontium", "Sr", 2, 4),
    ("calcium", "Ca", 2, 5),
    ("sodium", "Na", 1, 6),
    ("magnesium", "Mg", 2, 7),
    ("aluminum", "Al", 3, 8),
    ("manganese", "Mn", 2, 9),
    ("zinc", "Zn", 2, 10),
    ("chromium(III)", "Cr", 3, 11),
    ("iron(II)", "Fe", 2, 12),
    ("iron(III)", "Fe", 3, 12),
    ("cadmium", "Cd", 2, 13),
    ("cobalt(II)", "Co", 2, 14),
    ("cobalt(III)", "Co", 3, 14),
    ("nickel(II)", "Ni", 2, 15),
    ("tin(II)", "Sn", 2, 16),
    ("tin(IV)", "Sn", 4, 16),
    ("lead(II)", "Pb", 2, 17),
    ("lead(IV)", "Pb", 4, 17),
    ("antimony(III)", "Sb", 3, 19),
    ("bismuth(III)", "Bi", 3, 21),
    ("copper(I)", "Cu", 1, 22),
    ("copper(II)", "Cu", 2, 22),
    ("mercury(II)", "Hg", 2, 23),
    ("silver", "Ag", 1, 24),
]
HYDROGEN_RANK = 18

NONMETAL_ELEMENTS = [
    # name, symbol, charge(-), diatomic?, state as free element
    ("oxygen", "O", 2, True, "g"),
    ("chlorine", "Cl", 1, True, "g"),
    ("bromine", "Br", 1, True, "l"),
    ("iodine", "I", 1, True, "s"),
    ("fluorine", "F", 1, True, "g"),
    ("sulfur", "S", 2, False, "s"),
    ("nitrogen", "N", 3, True, "g"),
    ("phosphorus", "P", 3, False, "s"),
]

POLYATOMIC = [
    # name, symbol, charge magnitude, soluble?('S'/'I'), poly(True)
    ("nitrate", "NO3", 1, "S"),
    ("chlorate", "ClO3", 1, "S"),
    ("sulfate", "SO4", 2, "SX"),      # soluble except Ca,Ba,Sr,Hg,Pb,Ag
    ("carbonate", "CO3", 2, "I"),     # insoluble except Grp IA, NH4
    ("phosphate", "PO4", 3, "I"),
    ("hydroxide", "OH", 1, "IX"),     # insoluble except Grp IA, Ca,Ba,Sr
    ("acetate", "C2H3O2", 1, "S"),
]

HALIDE_SOLUBLE_EXC_METALS = {"Ag", "Pb", "Hg"}  # Cl-, Br-, I- soluble except these (+Hg2 2+ simplified)
ALWAYS_SOLUBLE_CATIONS = {"Na", "K"}  # + NH4 not modeled as a metal cation here

def is_soluble(cat_sym, poly_name, poly_tag):
    if cat_sym in ALWAYS_SOLUBLE_CATIONS:
        return True
    if poly_tag == "S":
        return True
    if poly_tag == "I":
        return False
    if poly_tag == "SX":  # sulfate: soluble except Ca,Ba,Sr,Hg,Pb,Ag
        return cat_sym not in {"Ca", "Ba", "Sr", "Hg", "Pb", "Ag"}
    if poly_tag == "IX":  # hydroxide: insoluble except Grp IA, Ca,Ba,Sr
        return cat_sym in {"Na", "K", "Ca", "Ba", "Sr"}
    return True

def halide_soluble(cat_sym):
    return cat_sym not in HALIDE_SOLUBLE_EXC_METALS

# ---------------------------------------------------------------------------
# 1. REACTION TYPE CLASSIFICATION  (~25)
# ---------------------------------------------------------------------------
classification_items = [
    ("2H2O(g) + CO2(g) → ... ", None),  # placeholder not used
]

classify_set = [
    ("Mg(s) + 2HCl(aq) → MgCl₂(aq) + H₂(g)", "Single Replacement"),
    ("2KClO₃(s) → 2KCl(s) + 3O₂(g)", "Decomposition"),
    ("CaCl₂(aq) + Na₂CO₃(aq) → CaCO₃(s) + 2NaCl(aq)", "Double Replacement"),
    ("C₃H₈(g) + 5O₂(g) → 3CO₂(g) + 4H₂O(g)", "Combustion"),
    ("2Na(s) + Cl₂(g) → 2NaCl(s)", "Synthesis"),
    ("2Al(s) + 3CuSO₄(aq) → Al₂(SO₄)₃(aq) + 3Cu(s)", "Single Replacement"),
    ("Pb(NO₃)₂(aq) + 2KI(aq) → PbI₂(s) + 2KNO₃(aq)", "Double Replacement"),
    ("2H₂O₂(aq) → 2H₂O(l) + O₂(g)", "Decomposition"),
    ("4Fe(s) + 3O₂(g) → 2Fe₂O₃(s)", "Synthesis"),
    ("C₂H₆(g) + 7/2 O₂(g) → 2CO₂(g) + 3H₂O(g)", "Combustion"),
    ("Zn(s) + 2AgNO₃(aq) → Zn(NO₃)₂(aq) + 2Ag(s)", "Single Replacement"),
    ("BaCl₂(aq) + K₂SO₄(aq) → BaSO₄(s) + 2KCl(aq)", "Double Replacement"),
    ("CaCO₃(s) → CaO(s) + CO₂(g)", "Decomposition"),
    ("N₂(g) + 3H₂(g) → 2NH₃(g)", "Synthesis"),
    ("C₅H₁₂(g) + 8O₂(g) → 5CO₂(g) + 6H₂O(g)", "Combustion"),
    ("Cu(s) + 2AgNO₃(aq) → Cu(NO₃)₂(aq) + 2Ag(s)", "Single Replacement"),
    ("AgNO₃(aq) + NaCl(aq) → AgCl(s) + NaNO₃(aq)", "Double Replacement"),
    ("2NaN₃(s) → 2Na(s) + 3N₂(g)", "Decomposition"),
    ("2Li(s) + S(s) → Li₂S(s)", "Synthesis"),
    ("CH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(g)", "Combustion"),
    ("Fe(s) + CuSO₄(aq) → FeSO₄(aq) + Cu(s)", "Single Replacement"),
    ("K₂CO₃(aq) + MgCl₂(aq) → MgCO₃(s) + 2KCl(aq)", "Double Replacement"),
    ("2HgO(s) → 2Hg(l) + O₂(g)", "Decomposition"),
    ("2Al(s) + 3Br₂(l) → 2AlBr₃(s)", "Synthesis"),
    ("C₆H₁₂O₆ + 6O₂(g) → 6CO₂(g) + 6H₂O(g)", "Combustion"),
]

TYPES = ["Synthesis", "Decomposition", "Single Replacement", "Double Replacement", "Combustion"]
for eq, correct in classify_set:
    wrong_pool = [t for t in TYPES if t != correct]
    wrongs = random.sample(wrong_pool, 2)
    add_q(
        "Classification", "Identifying Reaction Type",
        f"Classify the type of reaction:\n{eq}",
        [correct, wrongs[0], wrongs[1]], 0,
        f"This is a {correct} reaction. Look at the pattern of reactants/products: "
        f"two elements combining = Synthesis, one reactant breaking apart = Decomposition, "
        f"element + compound swapping = Single Replacement, two compounds swapping partners = "
        f"Double Replacement, and hydrocarbon + O₂ → CO₂ + H₂O = Combustion."
    )

# ---------------------------------------------------------------------------
# 2. SYNTHESIS  (~20)
# ---------------------------------------------------------------------------
synth_pairs = [
    ("lithium", "Li", 1, "oxygen", "O", 2, True),
    ("sodium", "Na", 1, "chlorine", "Cl", 1, True),
    ("calcium", "Ca", 2, "oxygen", "O", 2, True),
    ("aluminum", "Al", 3, "bromine", "Br", 1, True),
    ("magnesium", "Mg", 2, "nitrogen", "N", 3, True),
    ("potassium", "K", 1, "iodine", "I", 1, True),
    ("zinc", "Zn", 2, "sulfur", "S", 2, False),
    ("iron(III)", "Fe", 3, "oxygen", "O", 2, True),
    ("barium", "Ba", 2, "chlorine", "Cl", 1, True),
    ("aluminum", "Al", 3, "oxygen", "O", 2, True),
    ("lithium", "Li", 1, "nitrogen", "N", 3, True),
    ("copper(II)", "Cu", 2, "oxygen", "O", 2, True),
    ("silver", "Ag", 1, "sulfur", "S", 2, False),
    ("strontium", "Sr", 2, "fluorine", "F", 1, True),
    ("sodium", "Na", 1, "sulfur", "S", 2, False),
    ("calcium", "Ca", 2, "chlorine", "Cl", 1, True),
    ("tin(IV)", "Sn", 4, "oxygen", "O", 2, True),
    ("manganese", "Mn", 2, "chlorine", "Cl", 1, True),
    ("nickel(II)", "Ni", 2, "bromine", "Br", 1, True),
    ("lead(II)", "Pb", 2, "iodine", "I", 1, True),
]

def nonmetal_info(name):
    for n in NONMETAL_ELEMENTS:
        if n[0] == name:
            return n
    return None

for mname, msym, mch, nname, nsym, nch, diatomic in synth_pairs:
    info = nonmetal_info(nname)
    nstate = info[4]
    g = gcd(mch, nch)
    m_sub = nch // g
    n_sub = mch // g
    correct_formula = fmt_part(msym, m_sub) + fmt_part(nsym, n_sub)
    elem_other = fmt_part(nsym, 2) if diatomic else nsym
    m_coeff = n_sub
    n_elem_coeff_raw = (m_sub * (2 if diatomic else 1))
    cf_m = gcd(m_coeff, n_elem_coeff_raw) if n_elem_coeff_raw else m_coeff
    # simplest: coefficients are m_sub (for metal) : n_sub_diatomic_adjusted (for nonmetal) : 1 (product, scaled)
    # Use direct balance: m_sub M + (n_sub/ (2 if diatomic else 1)) X2 -> 1 MmXn ... easier to hardcode via LCM method below.
    prod_sub_total_M = m_sub
    prod_sub_total_X = n_sub
    elem_per_molecule = 2 if diatomic else 1
    # balance: a*M + b*X2 -> c*(M_msub X_nsub)
    # atoms of M: a = c*m_sub ; atoms of X: b*elem_per_molecule = c*n_sub
    c = 1
    a = c * m_sub
    b = (c * n_sub)
    if elem_per_molecule == 2:
        # need b*2 = c*n_sub -> b = c*n_sub/2, must be integer -> scale c by 2 if odd
        if (c * n_sub) % 2 != 0:
            c *= 2
            a = c * m_sub
        b = (c * n_sub) // 2
    else:
        b = c * n_sub
    g2 = gcd(gcd(a, b), c)
    a, b, c = a // g2, b // g2, c // g2

    m_name_cap = mname[0].upper() + mname[1:]
    correct_eq = (f"{a if a>1 else ''}{msym}(s) + {b if b>1 else ''}{elem_other}({nstate}) "
                  f"→ {c if c>1 else ''}{correct_formula}(s)")
    wrong_unbalanced = f"{msym}(s) + {elem_other}({nstate}) → {correct_formula}(s)"
    wrong_formula_eq = (f"{a if a>1 else ''}{msym}(s) + {b if b>1 else ''}{elem_other}({nstate}) "
                         f"→ {c if c>1 else ''}{wrong_unreduced(msym, mch, nsym, nch)}(s)")
    wrong_state = (f"{a if a>1 else ''}{msym}(aq) + {b if b>1 else ''}{elem_other}({nstate}) "
                   f"→ {c if c>1 else ''}{correct_formula}(aq)")
    wrong_extra_coeff = (f"{a+1}{msym}(s) + {b if b>1 else ''}{elem_other}({nstate}) "
                         f"→ {c if c>1 else ''}{correct_formula}(s)")

    prompt = f"{m_name_cap} is added to {nname} (synthesis). Which equation correctly shows the balanced reaction?"
    opts = pick_two_distinct(correct_eq, [wrong_unbalanced, wrong_state, wrong_formula_eq, wrong_extra_coeff])
    add_q(
        "Synthesis", "Predicting & Balancing Synthesis",
        prompt,
        [correct_eq] + opts, 0,
        f"Metal + nonmetal → ionic solid. Criss-cross charges ({mch}+ and {nch}-) and reduce to "
        f"get the formula {correct_formula}, remember the nonmetal is diatomic if listed in BrₗInₗCl HOF, "
        f"then balance atoms on both sides. Elements are solids/gases per the periodic table; the ionic "
        f"product is a solid at room temperature."
    )

# ---------------------------------------------------------------------------
# 3. DECOMPOSITION  (~18)
# ---------------------------------------------------------------------------
decomp_items = [
    ("lithium oxide", "Li", 1, "O", 2, True, "s"),
    ("sodium chloride", "Na", 1, "Cl", 1, True, "s"),
    ("aluminum fluoride", "Al", 3, "F", 1, True, "s"),
    ("calcium bromide", "Ca", 2, "Br", 1, True, "s"),
    ("magnesium oxide", "Mg", 2, "O", 2, True, "s"),
    ("potassium iodide", "K", 1, "I", 1, True, "s"),
    ("zinc sulfide", "Zn", 2, "S", 2, False, "s"),
    ("silver chloride", "Ag", 1, "Cl", 1, True, "s"),
    ("barium oxide", "Ba", 2, "O", 2, True, "s"),
    ("lithium nitride", "Li", 1, "N", 3, True, "s"),
    ("tin(IV) oxide", "Sn", 4, "O", 2, True, "s"),
    ("copper(II) sulfide", "Cu", 2, "S", 2, False, "s"),
    ("nickel(II) chloride", "Ni", 2, "Cl", 1, True, "s"),
    ("strontium fluoride", "Sr", 2, "F", 1, True, "s"),
    ("sodium nitride", "Na", 1, "N", 3, True, "s"),
    ("manganese(II) oxide", "Mn", 2, "O", 2, True, "s"),
    ("lead(II) bromide", "Pb", 2, "Br", 1, True, "s"),
    ("aluminum oxide", "Al", 3, "O", 2, True, "s"),
]

for cname, msym, mch, nsym, nch, diatomic, mstate in decomp_items:
    g = gcd(mch, nch)
    m_sub = nch // g
    n_sub = mch // g
    compound = fmt_part(msym, m_sub) + fmt_part(nsym, n_sub)
    elem_other = fmt_part(nsym, 2) if diatomic else nsym
    nstate = "g" if diatomic and nsym in ("O","Cl","F","N","H") else ("l" if nsym=="Br" else ("s" if nsym=="I" else "g"))
    c = 1
    a = c * m_sub
    b_raw = c * n_sub
    ep = 2 if diatomic else 1
    if ep == 2:
        if b_raw % 2 != 0:
            c *= 2
            a = c * m_sub
            b_raw = c * n_sub
        b = b_raw // 2
    else:
        b = b_raw
    g2 = gcd(gcd(a, b), c)
    a, b, c = a // g2, b // g2, c // g2

    correct_eq = (f"{c if c>1 else ''}{compound}(s) → {a if a>1 else ''}{msym}({mstate}) + "
                  f"{b if b>1 else ''}{elem_other}({nstate})")
    wrong_unbalanced = f"{compound}(s) → {msym}({mstate}) + {elem_other}({nstate})"
    wrong_swap_states = (f"{c if c>1 else ''}{compound}(s) → {a if a>1 else ''}{msym}({nstate}) + "
                         f"{b if b>1 else ''}{elem_other}({mstate})")
    wrong_formula_eq = (f"{c if c>1 else ''}{wrong_unreduced(msym, mch, nsym, nch)}(s) → "
                        f"{a if a>1 else ''}{msym}({mstate}) + {b if b>1 else ''}{elem_other}({nstate})")
    wrong_extra_coeff = (f"{c+1}{compound}(s) → {a if a>1 else ''}{msym}({mstate}) + "
                        f"{b if b>1 else ''}{elem_other}({nstate})")

    opts = pick_two_distinct(correct_eq, [wrong_unbalanced, wrong_swap_states, wrong_formula_eq, wrong_extra_coeff])
    add_q(
        "Decomposition", "Predicting & Balancing Decomposition",
        f"Solid {cname} is heated until it decomposes. Which equation is correct?",
        [correct_eq] + opts, 0,
        f"Decomposition breaks one compound into its elements: metal stays a solid, and the nonmetal "
        f"returns to its natural state as a free element (diatomic if it's one of the BrₗInₗCl HOF "
        f"elements). Don't forget to balance atoms on both sides after writing the skeleton equation."
    )

# ---------------------------------------------------------------------------
# 4. SINGLE REPLACEMENT (~25) incl. NR cases
# ---------------------------------------------------------------------------
sr_items = [
    # free_metal, compound_metal, anion(name,sym,charge,poly)
    ("lithium","Li",1,1, "aluminum","Al",8,3, "chloride","Cl",1,False),
    ("zinc","Zn",10,2, "copper(II)","Cu",22,2, "sulfate","SO4",2,True),
    ("magnesium","Mg",7,2, "lead(IV)","Pb",17,4, "nitrate","NO3",1,True),
    ("copper(II)","Cu",22,2, "silver","Ag",24,1, "nitrate","NO3",1,True),
    ("silver","Ag",24,1, "copper(II)","Cu",22,2, "nitrate","NO3",1,True),
    ("aluminum","Al",8,3, "iron(III)","Fe",12,3, "chloride","Cl",1,False),
    ("calcium","Ca",5,2, "potassium","K",2,1, "chloride","Cl",1,False),
    ("iron(II)","Fe",12,2, "copper(II)","Cu",22,2, "sulfate","SO4",2,True),
    ("sodium","Na",6,1, "lead(II)","Pb",17,2, "chloride","Cl",1,False),
    ("nickel(II)","Ni",15,2, "silver","Ag",24,1, "nitrate","NO3",1,True),
    ("tin(II)","Sn",16,2, "lead(II)","Pb",17,2, "nitrate","NO3",1,True),
    ("barium","Ba",3,2, "sodium","Na",6,1, "sulfate","SO4",2,True),
    ("manganese","Mn",9,2, "zinc","Zn",10,2, "chloride","Cl",1,False),
    ("cobalt(II)","Co",14,2, "nickel(II)","Ni",15,2, "sulfate","SO4",2,True),
    ("potassium","K",2,1, "calcium","Ca",5,2, "bromide","Br",1,False),
    ("aluminum","Al",8,3, "copper(II)","Cu",22,2, "sulfate","SO4",2,True),
    ("gold","Au",26,3, "silver","Ag",24,1, "nitrate","NO3",1,True),  # Au more noble -> NR (Au not in list but rank forced high)
    ("lead(II)","Pb",17,2, "zinc","Zn",10,2, "nitrate","NO3",1,True),
    ("chromium(III)","Cr",11,3, "iron(III)","Fe",12,3, "chloride","Cl",1,False),
    ("mercury(II)","Hg",23,2, "copper(II)","Cu",22,2, "nitrate","NO3",1,True),
    ("sodium","Na",6,1, "nickel(II)","Ni",15,2, "sulfate","SO4",2,True),
    ("magnesium","Mg",7,2, "zinc","Zn",10,2, "chloride","Cl",1,False),
    ("strontium","Sr",4,2, "barium","Ba",3,2, "chloride","Cl",1,False),
    ("copper(II)","Cu",22,2, "tin(II)","Sn",16,2, "chloride","Cl",1,False),
    ("zinc","Zn",10,2, "aluminum","Al",8,3, "sulfate","SO4",2,True),
]

for fname, fsym, frank, fch, cname, csym, crank, cch, aname, asym, ach, apoly in sr_items:
    asym = pretty_poly(asym)
    g1 = gcd(cch, ach)
    comp_m_sub = ach // g1
    comp_a_sub = cch // g1
    compound = fmt_part(csym, comp_m_sub) + fmt_part(asym, comp_a_sub, poly=apoly)
    g2 = gcd(fch, ach)
    new_m_sub = ach // g2
    new_a_sub = fch // g2
    new_compound = fmt_part(fsym, new_m_sub) + fmt_part(asym, new_a_sub, poly=apoly)
    will_react = frank < crank

    free_state = "s"
    if will_react:
        correct_eq = f"{fsym}(s) + {compound}(aq) → {new_compound}(aq) + {csym}(s)  (balanced as needed)"
        correct_text = f"Reaction occurs: {fsym}(s) + {compound}(aq) → {new_compound}(aq) + {csym}(s)"
        wrong_nr = "No reaction occurs (NR)"
        wrong_swap = f"Reaction occurs, but {csym} stays dissolved and {fsym} becomes the solid precipitate"
        options = [correct_text, wrong_nr, wrong_swap]
    else:
        correct_text = "No reaction occurs (NR)"
        wrong_eq = f"Reaction occurs: {fsym}(s) + {compound}(aq) → {new_compound}(aq) + {csym}(s)"
        wrong_other = f"Reaction occurs, forming {new_compound}(s) as a precipitate with no free metal produced"
        options = [correct_text, wrong_eq, wrong_other]

    expl = (f"Compare positions on the activity series: {fname.split('(')[0]} is "
            f"{'above' if will_react else 'below'} {cname.split('(')[0]} "
            f"(rank {frank} vs {crank}; lower rank = more reactive, listed higher), so the free metal "
            f"{'WILL' if will_react else 'will NOT'} replace the metal in the compound. "
            f"A metal can only replace another metal (never a nonmetal), and the reaction takes place "
            f"in aqueous solution.")
    add_q(
        "Single Replacement", "Activity Series & Predicting Single Replacement",
        f"Solid {fname} is added to a solution of {cname} {aname}. What happens?",
        options, 0, expl
    )

# A few acid + metal single replacement examples (hydrogen as "metal")
acid_items = [
    ("sodium","Na",6,1,"hydrochloric acid","HCl","Cl",1,False),
    ("potassium","K",2,1,"nitric acid","HNO3","NO3",1,True),
    ("calcium","Ca",5,2,"hydrochloric acid","HCl","Cl",1,False),
    ("copper(II)","Cu",22,2,"hydrochloric acid","HCl","Cl",1,False),
    ("magnesium","Mg",7,2,"sulfuric acid","H2SO4","SO4",2,True),
]
for mname, msym, mrank, mch, acidname, acidformula, asym, ach, apoly in acid_items:
    asym = pretty_poly(asym)
    will_react = mrank < HYDROGEN_RANK
    g = gcd(mch, ach)
    m_sub = ach // g
    a_sub = mch // g
    new_compound = fmt_part(msym, m_sub) + fmt_part(asym, a_sub, poly=apoly)
    if will_react:
        correct_text = f"Reaction occurs: {msym}(s) + {acidformula}(aq) → {new_compound}(aq) + H₂(g)"
        options = [correct_text, "No reaction occurs (NR)",
                   f"Reaction occurs, producing {new_compound}(s) and O₂(g)"]
    else:
        correct_text = "No reaction occurs (NR)"
        options = [correct_text, f"Reaction occurs: {msym}(s) + {acidformula}(aq) → {new_compound}(aq) + H₂(g)",
                   f"Reaction occurs, producing {new_compound}(aq) and O₂(g)"]
    add_q(
        "Single Replacement", "Metals Reacting with Acids",
        f"Solid {mname} is added to {acidname}. Hydrogen behaves like a metal on the activity series. What happens?",
        options, 0,
        f"Hydrogen sits in the middle of the activity series. Since {mname.split('(')[0]} is "
        f"{'above (more reactive than)' if will_react else 'below (less reactive than)'} hydrogen, "
        f"the reaction {'will' if will_react else 'will NOT'} occur. When a metal does displace the "
        f"hydrogen in an acid, H₂ gas bubbles off and an aqueous salt forms."
    )

# ---------------------------------------------------------------------------
# 5. DOUBLE REPLACEMENT (~25) -- always has >=1 precipitate (per worksheet style)
# ---------------------------------------------------------------------------
dr_items = [
    ("sodium","Na",1,1,"chloride","Cl",1,False, "silver","Ag",1,1,"nitrate","NO3",1,True),
    ("calcium","Ca",2,2,"chloride","Cl",1,False, "sodium","Na",1,1,"carbonate","CO3",2,True),
    ("potassium","K",1,1,"phosphate","PO4",3,True, "calcium","Ca",2,2,"acetate","C2H3O2",1,True),
    ("barium","Ba",2,2,"chloride","Cl",1,False, "potassium","K",1,1,"sulfate","SO4",2,True),
    ("lead(II)","Pb",2,2,"nitrate","NO3",1,True, "potassium","K",1,1,"iodide","I",1,False),
    ("sodium","Na",1,1,"carbonate","CO3",2,True, "copper(II)","Cu",2,2,"chloride","Cl",1,False),
    ("silver","Ag",1,1,"nitrate","NO3",1,True, "sodium","Na",1,1,"chloride","Cl",1,False),
    ("lithium","Li",1,1,"hydroxide","OH",1,True, "aluminum","Al",3,3,"chloride","Cl",1,False),
    ("potassium","K",1,1,"carbonate","CO3",2,True, "magnesium","Mg",2,2,"chloride","Cl",1,False),
    ("sodium","Na",1,1,"phosphate","PO4",3,True, "aluminum","Al",3,3,"nitrate","NO3",1,True),
    ("ammonium","NH4",1,1,"sulfide","S",2,False, "lead(II)","Pb",2,2,"nitrate","NO3",1,True),
    ("sodium","Na",1,1,"sulfate","SO4",2,True, "barium","Ba",2,2,"chloride","Cl",1,False),
    ("calcium","Ca",2,2,"nitrate","NO3",1,True, "sodium","Na",1,1,"phosphate","PO4",3,True),
    ("potassium","K",1,1,"iodide","I",1,False, "lead(II)","Pb",2,2,"acetate","C2H3O2",1,True),
    ("sodium","Na",1,1,"hydroxide","OH",1,True, "iron(III)","Fe",3,3,"chloride","Cl",1,False),
    ("potassium","K",1,1,"chromate","CrO4",2,True, "silver","Ag",1,1,"nitrate","NO3",1,True),
    ("ammonium","NH4",1,1,"phosphate","PO4",3,True, "calcium","Ca",2,2,"chloride","Cl",1,False),
    ("sodium","Na",1,1,"carbonate","CO3",2,True, "nickel(II)","Ni",2,2,"nitrate","NO3",1,True),
    ("potassium","K",1,1,"sulfate","SO4",2,True, "lead(II)","Pb",2,2,"nitrate","NO3",1,True),
    ("sodium","Na",1,1,"chloride","Cl",1,False, "lead(II)","Pb",2,2,"acetate","C2H3O2",1,True),
    ("lithium","Li",1,1,"carbonate","CO3",2,True, "calcium","Ca",2,2,"nitrate","NO3",1,True),
    ("potassium","K",1,1,"hydroxide","OH",1,True, "copper(II)","Cu",2,2,"sulfate","SO4",2,True),
    ("sodium","Na",1,1,"sulfide","S",2,False, "cadmium","Cd",2,2,"nitrate","NO3",1,True),
    ("ammonium","NH4",1,1,"carbonate","CO3",2,True, "magnesium","Mg",2,2,"sulfate","SO4",2,True),
    ("potassium","K",1,1,"bromide","Br",1,False, "silver","Ag",1,1,"nitrate","NO3",1,True),
]

def solubility_tag_for(anion_sym):
    for nm, sym, ch, tag in POLYATOMIC:
        if sym == anion_sym:
            return tag
    if anion_sym in ("Cl","Br","I"):
        return "HAL"
    return "S"

def decide_soluble(cat_sym, anion_sym):
    tag = solubility_tag_for(anion_sym)
    if cat_sym in ("Na","K","NH4"):
        return True
    if tag == "HAL":
        return halide_soluble(cat_sym)
    if tag == "S":
        return True
    if tag == "I":
        return False
    if tag == "SX":
        return cat_sym not in {"Ca","Ba","Sr","Hg","Pb","Ag"}
    if tag == "IX":
        return cat_sym in {"Na","K","Ca","Ba","Sr"}
    return True

for c1n,c1s,c1ch,c1chg,a1n,a1s,a1ch,a1poly, c2n,c2s,c2ch,c2chg,a2n,a2s,a2ch,a2poly in dr_items:
    # decide solubility using the RAW ascii symbols (must match POLYATOMIC table keys)
    sol1 = decide_soluble(c1s, a2s)   # product1 (cation1 + anion2) solubility
    sol2 = decide_soluble(c2s, a1s)   # product2 (cation2 + anion1) solubility
    if sol1 and sol2:
        # shouldn't happen given curated pairs, but guard anyway: force product1 insoluble label off
        sol2 = False

    # now convert to pretty (unicode-subscript) symbols for display only
    c1s_d, c2s_d, a1s_d, a2s_d = pretty_poly(c1s), pretty_poly(c2s), pretty_poly(a1s), pretty_poly(a2s)

    g1 = gcd(c1chg, a1ch)
    react1 = fmt_part(c1s_d, a1ch//g1) + fmt_part(a1s_d, c1chg//g1, poly=a1poly)
    g2 = gcd(c2chg, a2ch)
    react2 = fmt_part(c2s_d, a2ch//g2) + fmt_part(a2s_d, c2chg//g2, poly=a2poly)
    # swapped products: cation1 with anion2 ; cation2 with anion1
    g3 = gcd(c1chg, a2ch)
    prod1 = fmt_part(c1s_d, a2ch//g3) + fmt_part(a2s_d, c1chg//g3, poly=a2poly)
    g4 = gcd(c2chg, a1ch)
    prod2 = fmt_part(c2s_d, a1ch//g4) + fmt_part(a1s_d, c2chg//g4, poly=a1poly)

    state1 = "aq" if sol1 else "s"
    state2 = "aq" if sol2 else "s"
    precipitate = prod1 if not sol1 else prod2

    correct_eq = f"{react1}(aq) + {react2}(aq) → {prod1}({state1}) + {prod2}({state2})"
    wrong_states = f"{react1}(aq) + {react2}(aq) → {prod1}({'s' if state1=='aq' else 'aq'}) + {prod2}({'s' if state2=='aq' else 'aq'})"
    wrong_noswitch = f"{react1}(aq) + {react2}(aq) → {react1}(aq) + {react2}(aq)  (no reaction, NR)"

    opts = pick_two_distinct(correct_eq, [wrong_states, wrong_noswitch])
    add_q(
        "Double Replacement", "Predicting Products & Solubility Rules",
        f"A solution of {c1n} {a1n} is mixed with a solution of {c2n} {a2n}. Which result is correct?",
        [correct_eq] + opts, 0,
        f"In double replacement, the cations swap anion partners: {c1s_d} pairs with {a2s_d} and {c2s_d} pairs "
        f"with {a1s_d}. Use the solubility rules to decide state of matter for each new compound — the "
        f"insoluble one precipitates as a solid (s), the soluble one stays dissolved (aq). "
        f"Here, {precipitate} is the precipitate."
    )

# ---------------------------------------------------------------------------
# 6. COMBUSTION (~15)
# ---------------------------------------------------------------------------
combustion_items = [
    ("methane", "CH4", 1, 4, 0),
    ("ethane", "C2H6", 2, 6, 0),
    ("propane", "C3H8", 3, 8, 0),
    ("butane", "C4H10", 4, 10, 0),
    ("octane", "C8H18", 8, 18, 0),
    ("nonane", "C9H20", 9, 20, 0),
    ("hexene", "C6H12", 6, 12, 0),
    ("decane", "C10H22", 10, 22, 0),
    ("ethanol", "C2H6O", 2, 6, 1),
    ("propanol", "C3H8O", 3, 8, 1),
    ("methanol", "CH4O", 1, 4, 1),
    ("butanol", "C4H10O", 4, 10, 1),
    ("pentane", "C5H12", 5, 12, 0),
    ("heptane", "C7H16", 7, 16, 0),
    ("2,4-nonadiene", "C9H16", 9, 16, 0),
]

for name, formula, x, y, z in combustion_items:
    # balance CxHyOz + nO2 -> xCO2 + (y/2)H2O
    # multiply everything by 2 to avoid fractional O2 coefficient issues
    a_fuel = 2
    c_co2 = 2 * x
    d_h2o = y  # since (y/2)*2 = y
    oxygen_needed = 2*x + (y/2) - z  # per one fuel molecule
    total_o_needed = a_fuel * oxygen_needed
    b_o2 = total_o_needed / 2  # divide by O2's 2 atoms
    # scale to integers
    scale = 1
    while abs(b_o2*scale - round(b_o2*scale)) > 1e-6:
        scale += 1
        if scale > 8:
            break
    a_fuel_i = int(round(a_fuel*scale))
    b_o2_i = int(round(b_o2*scale))
    c_co2_i = int(round(c_co2*scale))
    d_h2o_i = int(round(d_h2o*scale))
    g = gcd(gcd(gcd(a_fuel_i,b_o2_i),c_co2_i),d_h2o_i)
    a_fuel_i, b_o2_i, c_co2_i, d_h2o_i = a_fuel_i//g, b_o2_i//g, c_co2_i//g, d_h2o_i//g

    correct_eq = (f"{a_fuel_i if a_fuel_i>1 else ''}{formula}(g) + {b_o2_i if b_o2_i>1 else ''}O₂(g) "
                  f"→ {c_co2_i if c_co2_i>1 else ''}CO₂(g) + {d_h2o_i if d_h2o_i>1 else ''}H₂O(g)")
    wrong_unbalanced = f"{formula}(g) + O₂(g) → CO₂(g) + H₂O(g)"
    wrong_swapped_coeff = (f"{a_fuel_i if a_fuel_i>1 else ''}{formula}(g) + {d_h2o_i if d_h2o_i>1 else ''}O₂(g) "
                           f"→ {b_o2_i if b_o2_i>1 else ''}CO₂(g) + {c_co2_i if c_co2_i>1 else ''}H₂O(g)")
    wrong_state = (f"{a_fuel_i if a_fuel_i>1 else ''}{formula}(l) + {b_o2_i if b_o2_i>1 else ''}O₂(g) "
                   f"→ {c_co2_i if c_co2_i>1 else ''}CO₂(s) + {d_h2o_i if d_h2o_i>1 else ''}H₂O(l)")

    wrong_choice = random.choice([wrong_swapped_coeff, wrong_state])
    add_q(
        "Combustion", "Balancing Combustion Reactions",
        f"{name.capitalize()} ({formula}) burns completely in air (oxygen). Which equation is correctly balanced?",
        [correct_eq, wrong_unbalanced, wrong_choice], 0,
        f"Combustion of a hydrocarbon (or alcohol) always produces CO₂(g) + H₂O(g), and in this "
        f"course everything in a combustion reaction is treated as a gas. Balance carbon first, then "
        f"hydrogen, then balance oxygen last (it's often the trickiest, sometimes needing the whole "
        f"equation doubled to avoid fractions)."
    )

# ---------------------------------------------------------------------------
# 7. BALANCING EQUATIONS - pick the correctly balanced version (~20)
# ---------------------------------------------------------------------------
balance_items = [
    ("__Al(s) + __O₂(g) → __Al₂O₃(s)", "4Al(s) + 3O₂(g) → 2Al₂O₃(s)",
     "2Al(s) + 3O₂(g) → 2Al₂O₃(s)", "4Al(s) + 2O₂(g) → 2Al₂O₃(s)"),
    ("__Fe(s) + __O₂(g) → __Fe₂O₃(s)", "4Fe(s) + 3O₂(g) → 2Fe₂O₃(s)",
     "2Fe(s) + 3O₂(g) → 1Fe₂O₃(s)", "4Fe(s) + 2O₂(g) → 2Fe₂O₃(s)"),
    ("__N₂(g) + __H₂(g) → __NH₃(g)", "N₂(g) + 3H₂(g) → 2NH₃(g)",
     "N₂(g) + 2H₂(g) → 2NH₃(g)", "2N₂(g) + 3H₂(g) → 2NH₃(g)"),
    ("__C₃H₈(g) + __O₂(g) → __CO₂(g) + __H₂O(g)", "C₃H₈(g) + 5O₂(g) → 3CO₂(g) + 4H₂O(g)",
     "C₃H₈(g) + 5O₂(g) → 3CO₂(g) + 8H₂O(g)", "C₃H₈(g) + 3O₂(g) → 3CO₂(g) + 4H₂O(g)"),
    ("__KClO₃(s) → __KCl(s) + __O₂(g)", "2KClO₃(s) → 2KCl(s) + 3O₂(g)",
     "KClO₃(s) → KCl(s) + 3O₂(g)", "2KClO₃(s) → 2KCl(s) + 2O₂(g)"),
    ("__Mg(s) + __HCl(aq) → __MgCl₂(aq) + __H₂(g)", "Mg(s) + 2HCl(aq) → MgCl₂(aq) + H₂(g)",
     "Mg(s) + HCl(aq) → MgCl₂(aq) + H₂(g)", "2Mg(s) + 2HCl(aq) → 2MgCl₂(aq) + H₂(g)"),
    ("__Ca(OH)₂(aq) + __H₃PO₄(aq) → __Ca₃(PO₄)₂(s) + __H₂O(l)",
     "3Ca(OH)₂(aq) + 2H₃PO₄(aq) → Ca₃(PO₄)₂(s) + 6H₂O(l)",
     "Ca(OH)₂(aq) + H₃PO₄(aq) → Ca₃(PO₄)₂(s) + H₂O(l)",
     "3Ca(OH)₂(aq) + 2H₃PO₄(aq) → Ca₃(PO₄)₂(s) + 3H₂O(l)"),
    ("__Al(s) + __CuSO₄(aq) → __Al₂(SO₄)₃(aq) + __Cu(s)", "2Al(s) + 3CuSO₄(aq) → Al₂(SO₄)₃(aq) + 3Cu(s)",
     "Al(s) + CuSO₄(aq) → Al₂(SO₄)₃(aq) + Cu(s)", "2Al(s) + 3CuSO₄(aq) → 2Al₂(SO₄)₃(aq) + 3Cu(s)"),
    ("__C₆H₁₂(g) + __O₂(g) → __CO₂(g) + __H₂O(g)", "C₆H₁₂(g) + 9O₂(g) → 6CO₂(g) + 6H₂O(g)",
     "C₆H₁₂(g) + 6O₂(g) → 6CO₂(g) + 6H₂O(g)", "C₆H₁₂(g) + 9O₂(g) → 6CO₂(g) + 12H₂O(g)"),
    ("__Na₃PO₄(aq) + __CaCl₂(aq) → __Ca₃(PO₄)₂(s) + __NaCl(aq)",
     "2Na₃PO₄(aq) + 3CaCl₂(aq) → Ca₃(PO₄)₂(s) + 6NaCl(aq)",
     "Na₃PO₄(aq) + CaCl₂(aq) → Ca₃(PO₄)₂(s) + NaCl(aq)",
     "2Na₃PO₄(aq) + 3CaCl₂(aq) → 2Ca₃(PO₄)₂(s) + 6NaCl(aq)"),
    ("__Zn(s) + __HCl(aq) → __ZnCl₂(aq) + __H₂(g)", "Zn(s) + 2HCl(aq) → ZnCl₂(aq) + H₂(g)",
     "Zn(s) + HCl(aq) → ZnCl₂(aq) + H₂(g)", "2Zn(s) + 2HCl(aq) → 2ZnCl₂(aq) + H₂(g)"),
    ("__P₄(s) + __O₂(g) → __P₂O₅(s)", "P₄(s) + 5O₂(g) → 2P₂O₅(s)",
     "P₄(s) + 5O₂(g) → 4P₂O₅(s)", "2P₄(s) + 5O₂(g) → 2P₂O₅(s)"),
    ("__AgNO₃(aq) + __MgCl₂(aq) → __AgCl(s) + __Mg(NO₃)₂(aq)",
     "2AgNO₃(aq) + MgCl₂(aq) → 2AgCl(s) + Mg(NO₃)₂(aq)",
     "AgNO₃(aq) + MgCl₂(aq) → AgCl(s) + Mg(NO₃)₂(aq)",
     "2AgNO₃(aq) + MgCl₂(aq) → AgCl₂(s) + Mg(NO₃)₂(aq)"),
    ("__C₄H₁₀(g) + __O₂(g) → __CO₂(g) + __H₂O(g)", "2C₄H₁₀(g) + 13O₂(g) → 8CO₂(g) + 10H₂O(g)",
     "C₄H₁₀(g) + 13O₂(g) → 4CO₂(g) + 5H₂O(g)", "2C₄H₁₀(g) + 13O₂(g) → 8CO₂(g) + 5H₂O(g)"),
    ("__Pb(NO₃)₂(aq) + __KI(aq) → __PbI₂(s) + __KNO₃(aq)", "Pb(NO₃)₂(aq) + 2KI(aq) → PbI₂(s) + 2KNO₃(aq)",
     "Pb(NO₃)₂(aq) + KI(aq) → PbI₂(s) + KNO₃(aq)", "2Pb(NO₃)₂(aq) + 2KI(aq) → 2PbI₂(s) + 2KNO₃(aq)"),
    ("__NaN₃(s) → __Na(s) + __N₂(g)", "2NaN₃(s) → 2Na(s) + 3N₂(g)",
     "NaN₃(s) → Na(s) + 3N₂(g)", "2NaN₃(s) → 2Na(s) + N₂(g)"),
    ("__Ba(s) + __H₂O(l) → __Ba(OH)₂(aq) + __H₂(g)", "Ba(s) + 2H₂O(l) → Ba(OH)₂(aq) + H₂(g)",
     "Ba(s) + H₂O(l) → Ba(OH)₂(aq) + H₂(g)", "2Ba(s) + 2H₂O(l) → 2Ba(OH)₂(aq) + H₂(g)"),
    ("__Li(s) + __N₂(g) → __Li₃N(s)", "6Li(s) + N₂(g) → 2Li₃N(s)",
     "3Li(s) + N₂(g) → Li₃N(s)", "6Li(s) + N₂(g) → Li₃N(s)"),
    ("__C₂H₆(g) + __O₂(g) → __CO₂(g) + __H₂O(g)", "2C₂H₆(g) + 7O₂(g) → 4CO₂(g) + 6H₂O(g)",
     "C₂H₆(g) + 7O₂(g) → 2CO₂(g) + 3H₂O(g)", "2C₂H₆(g) + 7O₂(g) → 4CO₂(g) + 3H₂O(g)"),
    ("__Cu(NO₃)₂(aq) + __NaOH(aq) → __Cu(OH)₂(s) + __NaNO₃(aq)",
     "Cu(NO₃)₂(aq) + 2NaOH(aq) → Cu(OH)₂(s) + 2NaNO₃(aq)",
     "Cu(NO₃)₂(aq) + NaOH(aq) → Cu(OH)₂(s) + NaNO₃(aq)",
     "2Cu(NO₃)₂(aq) + 2NaOH(aq) → 2Cu(OH)₂(s) + 2NaNO₃(aq)"),
]

for prompt_eq, correct, wrong1, wrong2 in balance_items:
    add_q(
        "Balancing", "Balancing Equations",
        f"Which set of coefficients correctly balances this equation?\n{prompt_eq}",
        [correct, wrong1, wrong2], 0,
        "Use the inventory method: count atoms of each element on both sides and adjust coefficients "
        "(never subscripts!) until every element matches. Check polyatomic ions as whole units when "
        "they appear unchanged on both sides, and make sure your final coefficients are the simplest "
        "whole-number ratio."
    )

# ---------------------------------------------------------------------------
# 8. STATES OF MATTER RULES (~12)
# ---------------------------------------------------------------------------
som_items = [
    ("A pure element at room temperature, such as solid iron metal", "Check the periodic table — most metals are solids at room temperature (with a few exceptions like mercury)."),
    ("An ionic compound formed in a synthesis or decomposition reaction (not single/double replacement)", "Ionic compounds are assumed to be solids at room temperature unless they are involved in a single or double replacement reaction, where solubility rules apply instead."),
    ("Any acid, such as HCl or H₂SO₄", "Acids are ALWAYS aqueous — this is a fixed rule regardless of solubility tables."),
    ("Water formed as a product in a reaction (not combustion)", "Water is a commonly known covalent compound, so by convention it's shown as a liquid, H₂O(l), unless the reaction is combustion (then it's a gas, water vapor)."),
    ("Carbon dioxide formed as a product in a reaction", "CO₂ is a commonly known covalent compound that's a gas at room temperature, so it is written as CO₂(g)."),
    ("Water and carbon dioxide formed specifically from a combustion reaction", "Combustion reactions are run at high temperature, so ALL substances involved (fuel, O₂, CO₂, H₂O) are treated as gases."),
    ("A covalent (molecular) compound not commonly known (not water or CO₂)", "Unless it's a commonly known compound, you must be told (or given context clues) for the state of a covalent compound — it isn't automatically assumed."),
    ("An ionic compound that is a product of a single replacement reaction", "Since single replacement reactions occur in aqueous solution, you must check the solubility rules to see if the new ionic compound dissolves (aq) or precipitates (s)."),
    ("An ionic compound that is a product of a double replacement reaction", "Double replacement reactions happen in aqueous solution, so solubility rules determine whether each product is aqueous (dissolved) or a solid precipitate."),
    ("Bromine, a diatomic element, at room temperature", "Bromine (Br₂) is unusual among the diatomics — it exists as a liquid at room temperature, unlike most other diatomic elements which are gases."),
    ("Iodine, a diatomic element, at room temperature", "Iodine (I₂) is a diatomic element that exists as a solid at room temperature."),
    ("Any element shown in its natural uncombined form (e.g. O₂, Na, C)", "For elements by themselves, simply check the periodic table / known diatomics for their natural state (solid, liquid, or gas) at room temperature."),
]
som_options_correct = ["(s) solid", "(l) liquid", "(g) gas", "(aq) aqueous"]
answer_key = ["(s) solid", "(s) solid", "(aq) aqueous", "(l) liquid", "(g) gas", "(g) gas",
              "You must be told / use context clues", "Depends on solubility rules",
              "Depends on solubility rules", "(l) liquid", "(s) solid", "(s), (l), or (g) — check the periodic table"]

for (desc, expl), ans in zip(som_items, answer_key):
    pool = [o for o in (som_options_correct + ["You must be told / use context clues", "Depends on solubility rules"]) if o != ans]
    wrongs = random.sample(pool, 2)
    add_q(
        "States of Matter", "Predicting States of Matter",
        f"What state of matter should you assign to: {desc}?",
        [ans, wrongs[0], wrongs[1]], 0, expl
    )

# ---------------------------------------------------------------------------
# 9. SOLUBILITY RULES - aqueous or not (~15)
# ---------------------------------------------------------------------------
solubility_items = [
    ("NaCl", "Na", "Cl", False, "soluble"),
    ("AgCl", "Ag", "Cl", False, "insoluble"),
    ("Ni₃(PO₄)₂", "Ni", "PO4", True, "insoluble"),
    ("Cu₂O₃", None, None, None, "insoluble (not formed in aqueous reaction, assumed solid)"),
    ("Li₂CO₃", "Li", "CO3", True, "insoluble"),
    ("KNO₃", "K", "NO3", True, "soluble"),
    ("Pb(C₂H₃O₂)₂", "Pb", "C2H3O2", True, "soluble"),
    ("Fe₂(CO₃)₃", "Fe", "CO3", True, "insoluble"),
    ("Na₂SO₄", "Na", "SO4", True, "soluble"),
    ("BaSO₄", "Ba", "SO4", True, "insoluble"),
    ("Sr(ClO₃)₂", "Sr", "ClO3", True, "soluble"),
    ("(NH₄)₂O", "NH4", None, None, "soluble (ammonium compounds are always soluble)"),
    ("Cu(OH)₂", "Cu", "OH", True, "insoluble"),
    ("Mg₃(PO₄)₂", "Mg", "PO4", True, "insoluble"),
    ("Ag₂CO₃", "Ag", "CO3", True, "insoluble"),
]
for formula, cat, an, is_poly, answer in solubility_items:
    correct = "Aqueous (soluble)" if "soluble" in answer and "insoluble" not in answer else "Solid (insoluble)"
    wrongs_pool = ["Aqueous (soluble)", "Solid (insoluble)", "Gas — escapes from solution"]
    wrongs = [o for o in wrongs_pool if o != correct][:2]
    add_q(
        "Solubility Rules", "Aqueous or Not",
        f"According to the solubility rules, is {formula} aqueous or a solid when it would be formed in a single/double replacement reaction?",
        [correct, wrongs[0], wrongs[1]], 0,
        f"{formula} is {answer} per the solubility rules table (NO₃⁻, ClO₄⁻, Na⁺, K⁺, NH₄⁺ "
        f"compounds are always soluble; CO₃²⁻, PO₄³⁻, OH⁻, S²⁻ are generally insoluble "
        f"except with Group IA/NH₄⁺ or a few listed exceptions; Cl⁻/Br⁻/I⁻ are soluble except with "
        f"Ag⁺, Pb²⁺, Hg₂²⁺; SO₄²⁻ is soluble except with Ca²⁺, Ba²⁺, Sr²⁺, Hg²⁺, Pb²⁺, Ag⁺)."
    )

# ---------------------------------------------------------------------------
# 10. REACTANT / PRODUCT IDENTIFICATION (~10)
# ---------------------------------------------------------------------------
rp_equations = [
    ("Pb(NO₃)₂ + CuSO₄ → PbSO₄ + Cu(NO₃)₂", ["CuSO₄","PbSO₄","Pb(NO₃)₂","Cu(NO₃)₂"], ["R","P","R","P"]),
    ("2KClO₃ → 2KCl + 3O₂", ["KClO₃","O₂","KCl"], ["R","P","P"]),
    ("Zn + 2AgNO₃ → Zn(NO₃)₂ + 2Ag", ["Zn","Ag","AgNO₃","Zn(NO₃)₂"], ["R","P","R","P"]),
    ("CaCl₂ + Na₂CO₃ → CaCO₃ + 2NaCl", ["CaCl₂","NaCl","Na₂CO₃","CaCO₃"], ["R","P","R","P"]),
    ("CH₄ + 2O₂ → CO₂ + 2H₂O", ["CH₄","CO₂","O₂","H₂O"], ["R","P","R","P"]),
]
for eq, items, labels in rp_equations:
    for species, label in zip(items, labels):
        correct = "Reactant" if label == "R" else "Product"
        wrong = "Product" if label == "R" else "Reactant"
        add_q(
            "Reactant/Product ID", "Identifying Reactants & Products",
            f"In the equation:\n{eq}\nIs {species} a reactant or a product?",
            [correct, wrong, "Neither — it's a catalyst"], 0,
            f"{species} appears on the {'left' if label=='R' else 'right'} side of the arrow, so it is a "
            f"{correct.lower()}. Remember: reactants are the starting substances (before the arrow), "
            f"products are what's formed (after the arrow)."
        )

# ---------------------------------------------------------------------------
# 11. PHYSICAL vs CHEMICAL CHANGE / 5 SIGNS (~15)
# ---------------------------------------------------------------------------
pc_items = [
    ("When hydrogen peroxide is exposed to light, it bubbles and gets warmer.",
     "Chemical change",
     "Two signs of chemical change are present: gas production (bubbling) and a temperature change (gets warmer), indicating new substances are forming."),
    ("When water is heated on the stove, it bubbles (boils).",
     "Physical change",
     "Boiling water is a phase change (liquid to gas) — no new substance is formed, so it's physical even though bubbles appear; the bubbles are water vapor, not a new gas product."),
    ("When an apple core is left sitting on a counter, it turns brown and begins to smell bad.",
     "Chemical change",
     "A color change and a new odor are both signs of a chemical change — new substances are being formed as the apple oxidizes/decomposes."),
    ("A clear solution of sodium chloride is mixed with a clear solution of lead (II) nitrate, and the mixture becomes a cloudy yellow.",
     "Chemical change",
     "The formation of a precipitate (cloudy/solid formation) is a classic sign of a chemical change — here, a double replacement reaction forms an insoluble lead compound."),
    ("Ice melts into liquid water at room temperature.",
     "Physical change",
     "Melting is a phase change; the substance is still H₂O before and after — no new substance is produced."),
    ("A piece of paper is torn into smaller pieces.",
     "Physical change",
     "Tearing paper changes its shape/size but not its chemical composition — it's still paper."),
    ("A piece of paper is burned, producing ash, smoke, and heat.",
     "Chemical change",
     "Burning produces new substances (ash, CO₂, etc.), along with light/heat and gas — clear signs of a chemical change (combustion)."),
    ("Sugar dissolves completely in water with no visible change besides disappearing.",
     "Physical change",
     "Dissolving is generally a physical change — the sugar molecules disperse in water but remain chemically unchanged (no new substance is formed)."),
    ("Two colorless solutions are mixed and instantly a solid precipitate forms along with noticeable heat release.",
     "Chemical change",
     "Precipitate formation and a temperature change are both signs of chemical change."),
    ("A metal nail left outdoors slowly develops an orange, flaky coating (rust).",
     "Chemical change",
     "A color change and the formation of a new substance (iron oxide) indicate a chemical change."),
    ("Which of these is NOT one of the 5 signs of a chemical change?",
     "Change in mass of the container (closed system)",
     "The 5 commonly taught signs are: color change, temperature change (releasing/absorbing heat), gas production (bubbles/odor), precipitate (solid) formation, and light produced. Overall mass doesn't change in a closed system (Law of Conservation of Matter)."),
    ("A solution changes color and releases a gas with a strong odor when two chemicals are combined.",
     "Chemical change",
     "Color change, gas production, and odor are three signs of chemical change happening simultaneously."),
    ("Butter melts when placed in a warm pan.",
     "Physical change",
     "Melting is a phase change — the butter is still the same substance, just in liquid form."),
    ("A firework explodes, producing bright colored light, sound, smoke, and heat.",
     "Chemical change",
     "Light production, heat (temperature change), and new gaseous products (smoke) are strong indicators of a chemical change."),
    ("Mixing baking soda and vinegar causes vigorous bubbling and the container feels cold to the touch.",
     "Chemical change",
     "Gas production (bubbling CO₂) and a temperature change both indicate a chemical reaction is occurring."),
]
pc_pool = ["Chemical change", "Physical change"]
for scenario, correct, expl in pc_items:
    wrong = [o for o in pc_pool if o != correct]
    options = [correct, wrong[0], "Cannot be determined without more information"]
    add_q(
        "Physical vs Chemical Change", "Signs of Chemical Change",
        scenario,
        options, 0, expl
    )

# ---------------------------------------------------------------------------
# 12. DIATOMIC ELEMENTS & SYMBOLS/VOCAB (~10)
# ---------------------------------------------------------------------------
vocab_items = [
    ("Which mnemonic correctly lists all 7 diatomic elements?", "Br, I, N, Cl, H, O, F (\"BrINClHOF\")",
     "Li, Na, K, Rb, Cs, Fr (alkali metals)", "He, Ne, Ar, Kr, Xe, Rn (noble gases)",
     "The 7 diatomic elements — which exist naturally as two-atom molecules — are Br₂, I₂, N₂, Cl₂, H₂, O₂, F₂, often remembered with the mnemonic 'BrINClHOF'."),
    ("What does the symbol '→' mean in a chemical equation?", "Separates reactants from products (yields)",
     "Separates two or more reactants or products", "Indicates a reversible reaction",
     "The arrow (→) means 'yields' — it separates what you start with (reactants) from what you end up with (products)."),
    ("What does the '+' symbol mean when placed between two reactants?", "Separates two or more reactants or products",
     "Separates reactants from products", "Indicates a reversible reaction",
     "The plus sign (+) is used to separate multiple reactants (or multiple products) from each other, not reactants from products."),
    ("In a word equation, what does the word 'yield' indicate?", "It signals the products of the reaction",
     "It signals the reactants of the reaction", "It indicates the reaction is reversible",
     "'Yield' (or 'to yield') tells you that what follows are the products being formed."),
    ("What does the symbol (aq) mean after a chemical formula?", "The substance is dissolved in water (a solution)",
     "The substance is a pure solid", "The substance is a pure gas",
     "(aq) stands for 'aqueous,' meaning the substance is dissolved in water, forming a solution."),
    ("Which of the following is a correct diatomic element formula?", "O₂",
     "O₃", "O",
     "Oxygen is one of the 7 diatomic elements, so as a free element it's written O₂, not just O."),
    ("A coefficient in a balanced equation is best described as:", "A whole number placed in front of a formula that multiplies every atom in it",
     "A small number written to the lower-right of an element's symbol inside a formula",
     "A charge written above an element's symbol",
     "Coefficients are whole numbers placed in FRONT of a formula/species; they multiply the entire formula. (Subscripts, by contrast, are part of the formula itself and can't be changed when balancing.)"),
    ("Why can't you change subscripts when balancing a chemical equation?", "Changing a subscript changes the identity of the compound itself",
     "Subscripts are not allowed in chemical formulas", "Subscripts don't affect the number of atoms",
     "Subscripts define what the compound IS (e.g., changing H₂O to H₂O₂ turns water into hydrogen peroxide, a totally different substance) — only coefficients may be adjusted to balance an equation."),
    ("The Law of Conservation of Matter states that:", "Matter cannot be created or destroyed in a chemical reaction",
     "Mass always increases during a chemical reaction", "Only energy is conserved, not matter",
     "This law means the same number of each type of atom must appear on both sides of a balanced chemical equation."),
    ("Which symbol indicates a reversible reaction (reactants and products both form continuously)?", "⇌ (double harpoon/double arrow)",
     "→ (single arrow)", "+ (plus sign)",
     "The double arrow / double harpoon symbol (⇌) shows that a reaction can proceed in both directions — it's reversible."),
]
for q, correct, w1, w2, expl in vocab_items:
    add_q("Vocabulary & Diatomics", "Reaction Vocabulary", q, [correct, w1, w2], 0, expl)

# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Validation: fix any accidental duplicate option text (should be none, but
# auto-repair defensively so the final JSON is always clean).
# ---------------------------------------------------------------------------
dup_fixed = 0
for q in QUESTIONS:
    opts = q["options"]
    seen = {}
    for i, o in enumerate(opts):
        if o in seen:
            opts[i] = f"{o} (alternate wording {i})"
            dup_fixed += 1
        else:
            seen[o] = i
    q["options"] = opts
if dup_fixed:
    print(f"WARNING: auto-repaired {dup_fixed} duplicate option string(s).")
else:
    print("Validation OK: no duplicate option strings found.")

print(f"Total questions generated: {len(QUESTIONS)}")

# Trim/pad to exactly 200
random.shuffle(QUESTIONS)
if len(QUESTIONS) > 200:
    QUESTIONS = QUESTIONS[:200]

# reassign sequential ids after shuffle/trim for cleanliness
for i, q in enumerate(QUESTIONS, start=1):
    q["id"] = i

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(QUESTIONS, f, ensure_ascii=False, indent=1)

print(f"Final question count written to data.json: {len(QUESTIONS)}")

# category breakdown
from collections import Counter
cnt = Counter(q["category"] for q in QUESTIONS)
for k, v in cnt.items():
    print(f"  {k}: {v}")
