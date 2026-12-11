import tkinter as tk
from tkinter import ttk

# =====================================================================
# 1. BASE DERIVATIVE HELPER FUNCTIONS
# =====================================================================

def const(s):
    return "0"

def dpow(s):
    if '^' in s:
        parts = s.split('^')
        power = float(parts[1])
        new_power = power - 1
        if new_power == 0:
            return f"{power}"
        elif new_power == 1:
            return f"{power} * x"
        return f"{power} * x^({new_power})"
    elif s == 'x':
        return "1"
    return "0"

def dsin(s):
    return f"cos({s})"

def dcos(s):
    return f"-sin({s})"

def dtan(s):
    return f"sec^2({s})"

def dcosec(s):
    return f"-cosec({s}) * cot({s})"

def dsec(s):
    return f"sec({s}) * tan({s})"

def dcot(s):
    return f"-cosec^2({s})"

def darcsin(s):
    return f"1 / sqrt(1 - ({s})^2)"

def darccos(s):
    return f"-1 / sqrt(1 - ({s})^2)"

def darctan(s):
    return f"1 / (1 + ({s})^2)"

def dln(s):
    return f"1 / ({s})"

def dexp(s):
    return f"e^({s})"


# =====================================================================
# 2. TOP-LEVEL OPERATOR PARSER
# =====================================================================

class DerivativeError(ValueError):
    """Raised for input the engine can't differentiate (shown in the GUI)."""


FUNCTIONS = {
    "sin": dsin, "cos": dcos, "tan": dtan,
    "cosec": dcosec, "sec": dsec, "cot": dcot,
    "arcsin": darcsin, "arccos": darccos, "arctan": darctan,
    "ln": dln, "exp": dexp,
}
CONSTANTS = {"e", "pi"}


def check_brackets(expr):
    depth = 0
    for ch in expr:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth < 0:
                raise DerivativeError("Unmatched ')' in expression.")
    if depth != 0:
        raise DerivativeError("Unmatched '(' in expression.")


def strip_outer_brackets(expr):
    """Remove brackets that wrap the whole expression, e.g. '((x+1))' -> 'x+1'."""
    while expr.startswith('(') and expr.endswith(')'):
        depth = 0
        for idx, ch in enumerate(expr):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0 and idx != len(expr) - 1:
                    return expr  # first '(' closes early, as in '(x)*(x)'
        expr = expr[1:-1].strip()
    return expr


def is_binary(expr, idx):
    """True if the +/- at idx is a binary operator (not a sign such as '-x' or 'x^-2')."""
    j = idx - 1
    while j >= 0 and expr[j] == ' ':
        j -= 1
    return j >= 0 and expr[j] not in '+-*/^('


def find_top_level_operator(expr):
    """
    Return (op, index) of the operator to split on, or (None, -1).

    + and - bind loosest, then * and /. Within the same level we split on the
    LAST occurrence so that 'a - b + c' is read as '(a - b) + c'. The old
    version split on the first '+'/'-', which made 'x - x + x' mean
    'x - (x + x)'.
    """
    depth = 0
    last_add = last_mul = (None, -1)
    for idx, ch in enumerate(expr):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif depth == 0:
            if ch in '+-' and is_binary(expr, idx):
                last_add = (ch, idx)
            elif ch in '*/':
                last_mul = (ch, idx)
    return last_add if last_add[0] else last_mul


def find_top_level_power(expr):
    """Index of the first top-level '^' (powers are right-associative), or -1."""
    depth = 0
    for idx, ch in enumerate(expr):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif ch == '^' and depth == 0:
            return idx
    return -1


def is_constant(expr):
    """An expression with no x in it differentiates to 0."""
    return 'x' not in expr.replace('exp', '')


def wrap(s):
    """Bracket s unless it is a single simple token."""
    s = s.strip()
    if s.replace('.', '', 1).isdigit() or s.isalpha():
        return s
    if s.startswith('(') and strip_outer_brackets(s) != s:
        return s  # already fully bracketed
    return f"({s})"


def fmt_number(value):
    return str(int(value)) if float(value).is_integer() else str(value)


# =====================================================================
# 3. THE MASTER RECURSIVE DIFFERENTIATION ENGINE
# =====================================================================

def d(expr):
    expr = strip_outer_brackets(expr.strip())
    if not expr:
        raise DerivativeError("Missing term, e.g. a dangling operator.")

    # Sums, differences, products and quotients
    op, idx = find_top_level_operator(expr)
    if op is not None:
        left = expr[:idx].strip()
        right = expr[idx + 1:].strip()
        if not left or not right:
            raise DerivativeError(f"Operator '{op}' is missing an operand.")
        d_left, d_right = d(left), d(right)

        if op == '+':
            if d_left == "0": return d_right
            if d_right == "0": return d_left
            return f"{d_left} + {d_right}"

        if op == '-':
            if d_right == "0": return d_left
            if d_left == "0": return f"-{wrap(d_right)}"
            return f"{d_left} - {wrap(d_right)}"

        if op == '*':
            term1 = f"{wrap(d_left)} * {wrap(right)}" if d_left != "0" else "0"
            term2 = f"{wrap(left)} * {wrap(d_right)}" if d_right != "0" else "0"
            if term1 == "0": return term2
            if term2 == "0": return term1
            return f"{term1} + {term2}"

        if op == '/':
            if d_right == "0":                      # (f / c)' = f' / c
                return "0" if d_left == "0" else f"{wrap(d_left)} / {wrap(right)}"
            term1 = f"{wrap(d_left)} * {wrap(right)}" if d_left != "0" else "0"
            term2 = f"{wrap(left)} * {wrap(d_right)}"
            numerator = f"-{term2}" if term1 == "0" else f"{term1} - {term2}"
            return f"({numerator}) / {wrap(right)}^2"

    # Leading sign: -f
    if expr[0] in '+-':
        inner = d(expr[1:])
        if expr[0] == '+' or inner == "0":
            return inner
        return f"-{wrap(inner)}"

    # Powers: f^g
    p = find_top_level_power(expr)
    if p != -1:
        base, exponent = expr[:p].strip(), expr[p + 1:].strip()
        if not base or not exponent:
            raise DerivativeError("'^' is missing a base or an exponent.")
        if is_constant(exponent):
            if is_constant(base):
                return "0"
            d_base = d(base)
            try:                                    # numeric exponent: tidy output
                n = float(eval(exponent, {"__builtins__": {}}, {}))
                coeff, new_exp = fmt_number(n), fmt_number(n - 1)
            except Exception:
                coeff, new_exp = wrap(exponent), f"{wrap(exponent)} - 1"
            if new_exp == "0":
                power_part = coeff
            elif new_exp == "1":
                power_part = f"{coeff} * {wrap(base)}"
            else:
                power_part = f"{coeff} * {wrap(base)}^({new_exp})"
            return power_part if d_base == "1" else f"{power_part} * {wrap(d_base)}"
        if is_constant(base):                       # (a^g)' = a^g * ln(a) * g'
            d_exp = d(exponent)
            log_part = "" if base == "e" else f" * ln({base})"
            chain = "" if d_exp == "1" else f" * {wrap(d_exp)}"
            return f"{wrap(base)}^{wrap(exponent)}{log_part}{chain}"
        # (f^g)' = f^g * (g' ln f + g f'/f)
        return (f"{wrap(base)}^{wrap(exponent)} * ({wrap(d(exponent))} * ln({base})"
                f" + {wrap(exponent)} * {wrap(d(base))} / {wrap(base)})")

    # Function calls: name(inner)
    if '(' in expr:
        i = expr.index('(')
        if not expr.endswith(')'):
            raise DerivativeError(f"Can't read '{expr}'. Use '*' between terms.")
        name, inner = expr[:i].strip(), expr[i + 1:-1].strip()
        if name not in FUNCTIONS:
            raise DerivativeError(
                f"Unknown function '{name}'. Use '*' for multiplication, e.g. 2*(x+1)."
                if name else f"Can't read '{expr}'."
            )
        outer_der = FUNCTIONS[name](inner)
        inner_der = d(inner)
        if inner_der == "0":
            return "0"
        if inner_der == "1":
            return outer_der
        return f"{outer_der} * {wrap(inner_der)}"

    # Atoms
    if expr == 'x':
        return "1"
    if expr in CONSTANTS:
        return "0"
    try:
        float(expr)
        return "0"
    except ValueError:
        raise DerivativeError(
            f"Can't read '{expr}'. Write products with '*', e.g. 3*x instead of 3x."
        )


# =====================================================================
# 4. TKINTER FRONTEND GUI
# =====================================================================

class DerivativeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Symbolic Derivative Finder")
        self.root.geometry("520x475")  # Slightly expanded height to cleanly fit the scrollbar
        self.root.resizable(False, False)
        
        # Stylizing options
        style = ttk.Style()
        style.theme_use('clam')
        
        # Main Layout Container
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 1. Text Field Input
        ttk.Label(main_frame, text="Enter Expression f(x):", font=('Helvetica', 11, 'bold')).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=(0, 5))
        
        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(main_frame, textvariable=self.entry_var, font=('Consolas', 14), width=42)
        self.entry.grid(row=1, column=0, columnspan=4, ipady=8, pady=(0, 15))
        self.entry.focus() # Target cursor active upon boot
        
        # 2. Button Configurations
        buttons = [
            ('+', ' + ', 0), ('-', ' - ', 0), ('*', ' * ', 0), ('/', ' / ', 0),
            ('(', '()', 1), ('x', 'x', 0),    ('^', '^', 0),    ('Clear', 'CLEAR', 0),
            ('sin', 'sin()', 1),   ('cos', 'cos()', 1),   ('tan', 'tan()', 1),   ('ln', 'ln()', 1),
            ('arcsin', 'arcsin()', 1), ('arccos', 'arccos()', 1), ('arctan', 'arctan()', 1), ('exp', 'exp()', 1)
        ]
        
        # Render Buttons in Grid Frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=(0, 15))
        
        row_idx = 0
        col_idx = 0
        for text, value, offset in buttons:
            action = lambda val=value, off=offset: self.on_button_click(val, off)
            btn = ttk.Button(btn_frame, text=text, width=12, command=action)
            btn.grid(row=row_idx, column=col_idx, padx=4, pady=4, ipady=4)
            
            col_idx += 1
            if col_idx > 3: # 4 buttons per row
                col_idx = 0
                row_idx += 1
                
        # 3. Calculate Action Trigger
        calc_btn = ttk.Button(main_frame, text="Calculate Derivative", command=self.calculate)
        calc_btn.grid(row=3, column=0, columnspan=4, sticky=(tk.W, tk.E), ipady=6, pady=(0, 15))
        
        # 4. Result Area Output Display (UPDATED FOR SCROLLABILITY)
        ttk.Label(main_frame, text="Derivative f'(x):", font=('Helvetica', 11, 'bold')).grid(row=4, column=0, columnspan=4, sticky=tk.W, pady=(0, 5))
        
        # Sub-frame container to align Entry and Scrollbar together
        result_container = ttk.Frame(main_frame)
        result_container.grid(row=5, column=0, columnspan=4, sticky=(tk.W, tk.E))
        
        self.result_var = tk.StringVar()
        self.result_entry = ttk.Entry(result_container, textvariable=self.result_var, font=('Consolas', 12, 'bold'), state='readonly', width=42)
        self.result_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), ipady=8)
        
        # Horizontal Scrollbar attached directly to the entry widget's xview
        xscrollbar = ttk.Scrollbar(result_container, orient=tk.HORIZONTAL, command=self.result_entry.xview)
        xscrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(4, 0))
        
        # Configure the entry widget to update the scrollbar position
        self.result_entry.configure(xscrollcommand=xscrollbar.set)

    def on_button_click(self, value, offset):
        if value == 'CLEAR':
            self.entry_var.set("")
            self.result_var.set("")
            return
            
        current_pos = self.entry.index(tk.INSERT)
        self.entry.insert(current_pos, value)
        new_pos = current_pos + len(value) - offset
        self.entry.icursor(new_pos)
        self.entry.focus()

    def calculate(self):
        expression = self.entry_var.get()
        if not expression.strip():
            self.result_var.set("Please enter a valid expression.")
            return
            
        try:
            check_brackets(expression)
            derivative_output = d(expression)
            self.result_var.set(derivative_output)
            
            # Auto-scroll the entry window to the very beginning so the user sees the start of long formulas
            self.result_entry.xview_moveto(0)
            
        except DerivativeError as e:
            self.result_var.set(f"Error: {e}")
        except (RecursionError, ZeroDivisionError):
            self.result_var.set("Error: expression is too deeply nested or invalid.")


# =====================================================================
# 5. INITIALIZE PROGRAM WINDOW
# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = DerivativeApp(root)
    root.mainloop()

