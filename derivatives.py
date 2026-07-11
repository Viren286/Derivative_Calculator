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

def find_top_level_operator(expr):
    bracket_count = 0
    lowest_priority_op = None
    lowest_priority_idx = -1
    
    for idx, char in enumerate(expr):
        if char == '(':
            bracket_count += 1
        elif char == ')':
            bracket_count -= 1
        elif bracket_count == 0:
            if char in ('+', '-'):
                return char, idx
            elif char in ('*', '/') and lowest_priority_op not in ('+', '-'):
                lowest_priority_op = char
                lowest_priority_idx = idx
                
    return lowest_priority_op, lowest_priority_idx


# =====================================================================
# 3. THE MASTER RECURSIVE DIFFERENTIATION ENGINE
# =====================================================================

def d(expr):
    expr = expr.strip()
    
    op, idx = find_top_level_operator(expr)
    
    if op is not None:
        left = expr[:idx].strip()
        right = expr[idx+1:].strip()
        
        if op == '+':
            d_left = d(left)
            d_right = d(right)
            if d_left == "0": return d_right
            if d_right == "0": return d_left
            return f"{d_left} + {d_right}"
            
        elif op == '-':
            d_left = d(left)
            d_right = d(right)
            if d_left == "0": return f"-({d_right})"
            if d_right == "0": return d_left
            return f"{d_left} - {d_right}"
            
        elif op == '*':
            d_left = d(left)
            d_right = d(right)
            term1 = f"({d_left}) * ({right})" if d_left != "0" else "0"
            term2 = f"({left}) * ({d_right})" if d_right != "0" else "0"
            if term1 == "0": return term2
            if term2 == "0": return term1
            return f"{term1} + {term2}"
            
        elif op == '/':
            d_left = d(left)
            d_right = d(right)
            term1 = f"({d_left}) * ({right})" if d_left != "0" else "0"
            term2 = f"({left}) * ({d_right})" if d_right != "0" else "0"
            numerator = f"{term1} - {term2}" if term2 != "0" else term1
            return f"({numerator}) / ({right})^2"

    if expr.startswith('(') and expr.endswith(')'):
        if find_top_level_operator(expr[1:-1])[0] is None:
            return d(expr[1:-1])

    if '(' not in expr or ')' not in expr:
        if expr == 'x':
            return "1"
        elif 'x' in expr and '^' in expr:
            return dpow(expr)
        else:
            return const(expr)
            
    i = expr.index('(')
    j = expr.rindex(')')
    
    outer_func_name = expr[:i].strip()
    inner_expr = expr[i+1:j].strip()
    
    if outer_func_name == "sin": 
        outer_der = dsin(inner_expr)
    elif outer_func_name == "cos": 
        outer_der = dcos(inner_expr)
    elif outer_func_name == "tan": 
        outer_der = dtan(inner_expr)
    elif outer_func_name == "cosec": 
        outer_der = dcosec(inner_expr)
    elif outer_func_name == "sec": 
        outer_der = dsec(inner_expr)
    elif outer_func_name == "cot": 
        outer_der = dcot(inner_expr)
    elif outer_func_name == "arcsin": 
        outer_der = darcsin(inner_expr)
    elif outer_func_name == "arccos": 
        outer_der = darccos(inner_expr)
    elif outer_func_name == "arctan": 
        outer_der = darctan(inner_expr)
    elif outer_func_name == "ln": 
        outer_der = dln(inner_expr)
    elif outer_func_name in ("exp", "e^"): 
        outer_der = dexp(inner_expr)
    else:
        return "1"

    inner_der = d(inner_expr)
    
    if inner_der == "1":
        return outer_der
    elif inner_der == "0":
        return "0"
        
    return f"{outer_der} * ({inner_der})"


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
            Block := ('+', ' + ', 0), ('-', ' - ', 0), ('*', ' * ', 0), ('/', ' / ', 0),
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
            derivative_output = d(expression)
            self.result_var.set(derivative_output)
            
            # Auto-scroll the entry window to the very beginning so the user sees the start of long formulas
            self.result_entry.xview_moveto(0)
            
        except Exception as e:
            self.result_var.set("Error parsing math context. Check your brackets!")


# =====================================================================
# 5. INITIALIZE PROGRAM WINDOW
# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = DerivativeApp(root)
    root.mainloop()

