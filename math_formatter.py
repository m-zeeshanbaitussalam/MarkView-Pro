"""
MarkView Pro - LaTeX Mathematical Equation & Symbol Formatter
Translates LaTeX math expressions into clean Unicode mathematical typography.
"""
import re

GREEK_SYMBOLS = {
    r'\alpha': 'α', r'\beta': 'β', r'\gamma': 'γ', r'\delta': 'δ', r'\epsilon': 'ε',
    r'\zeta': 'ζ', r'\eta': 'η', r'\theta': 'θ', r'\iota': 'ι', r'\kappa': 'κ',
    r'\lambda': 'λ', r'\mu': 'μ', r'\nu': 'ν', r'\xi': 'ξ', r'\pi': 'π',
    r'\rho': 'ρ', r'\sigma': 'σ', r'\tau': 'τ', r'\upsilon': 'υ', r'\phi': 'φ',
    r'\chi': 'χ', r'\psi': 'ψ', r'\omega': 'ω',
    r'\Gamma': 'Γ', r'\Delta': 'Δ', r'\Theta': 'Θ', r'\Lambda': 'Λ', r'\Xi': 'Ξ',
    r'\Pi': 'Π', r'\Sigma': 'Σ', r'\Upsilon': 'Υ', r'\Phi': 'Φ', r'\Psi': 'Ψ', r'\Omega': 'Ω'
}

MATH_OPERATORS = {
    r'\times': '×', r'\div': '÷', r'\pm': '±', r'\mp': '∓',
    r'\leq': '≤', r'\le': '≤', r'\geq': '≥', r'\ge': '≥',
    r'\neq': '≠', r'\ne': '≠', r'\approx': '≈', r'\equiv': '≡',
    r'\infty': '∞', r'\partial': '∂', r'\nabla': '∇',
    r'\in': '∈', r'\notin': '∉', r'\subset': '⊂', r'\subseteq': '⊆',
    r'\cup': '∪', r'\cap': '∩', r'\forall': '∀', r'\exists': '∃',
    r'\rightarrow': '→', r'\to': '→', r'\leftarrow': '←', r'\Rightarrow': '⇒', r'\Leftarrow': '⇐',
    r'\sum': '∑', r'\prod': '∏', r'\int': '∫', r'\oint': '∮',
    r'\cdot': '·', r'\circ': '∘', r'\bullet': '•',
    r'\sqrt': '√'
}

SUPERSCRIPTS = {
    '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
    '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹',
    '+': '⁺', '-': '⁻', '=': '⁼', '(': '⁽', ')': '⁾',
    'n': 'ⁿ', 'i': 'ⁱ', 'x': 'ˣ', 'y': 'ʸ', 't': 'ᵗ'
}

SUBSCRIPTS = {
    '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄',
    '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉',
    '+': '₊', '-': '₋', '=': '₌', '(': '₍', ')': '₎',
    'a': 'ₐ', 'e': 'ₑ', 'h': 'ₕ', 'i': 'ᵢ', 'j': 'ⱼ',
    'k': 'ₖ', 'l': 'ₗ', 'm': 'ₘ', 'n': 'ₙ', 'o': 'ₒ',
    'p': 'ₚ', 'r': 'ᵣ', 's': 'ₛ', 't': 'ₜ', 'u': 'ᵤ', 'v': 'ᵥ', 'x': 'ₓ'
}


def format_latex_to_unicode(latex_str: str) -> str:
    """Converts common LaTeX mathematical strings into Unicode math characters."""
    text = latex_str.strip()

    # 1. Fractions: \frac{a}{b} -> (a / b)
    text = re.sub(r'\\frac\{([^}]+)\}\{([^}]+)\}', r'(\1 / \2)', text)

    # 2. Square roots: \sqrt{x} -> √(x)
    text = re.sub(r'\\sqrt\{([^}]+)\}', r'√(\1)', text)
    text = re.sub(r'\\sqrt\[([^\]]+)\]\{([^}]+)\}', r'^\1√(\2)', text)

    # 3. Greek Symbols
    for sym, uchar in GREEK_SYMBOLS.items():
        text = text.replace(sym, uchar)

    # 4. Math Operators
    for op, uchar in MATH_OPERATORS.items():
        text = text.replace(op, uchar)

    # 5. Superscripts: x^{2} or x^2
    def replace_super(m):
        content = m.group(1) or m.group(2)
        return "".join(SUPERSCRIPTS.get(c, c) for c in content)

    text = re.sub(r'\^\{([^}]+)\}|\^([0-9a-zA-Z\+\-\(\)])', replace_super, text)

    # 6. Subscripts: x_{0} or x_0
    def replace_sub(m):
        content = m.group(1) or m.group(2)
        return "".join(SUBSCRIPTS.get(c, c) for c in content)

    text = re.sub(r'\_\{([^}]+)\}|\_([0-9a-zA-Z\+\-\(\)])', replace_sub, text)

    # 7. Clean up common formatting commands: \text{...}, \mathbf{...}, \mathit{...}
    text = re.sub(r'\\(?:text|mathbf|mathrm|mathit)\{([^}]+)\}', r'\1', text)
    text = text.replace(r'\,', ' ').replace(r'\;', ' ').replace(r'\quad', '    ')

    return text
