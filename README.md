# Derivative_Calculator
This is a project in which you enter an expression in the given format and we the program finds the derivative of the given expression.
Here is the markdown documentation generated for your program, tailored in an engaging, professional, and highly humanized format. You can copy it directly into your project repository.

***

# 🧮 Symbolic Derivative Finder

A clean, elegant desktop application built in Python using **Tkinter** that computes the exact symbolic derivative of mathematical functions in real-time. 

Unlike numerical approximation tools, this application acts like a human mathematician—applying fundamental calculus rules (Product, Quotient, and Chain rules) recursively to provide a clean symbolic formula as the output. It also includes an interactive on-screen button layout and a scrollable result area for handling complex expressions.

---

## ✨ Features

- **Recursive Calculus Engine:** Handles algebraic, trigonometric, inverse trigonometric, exponential, and logarithmic expressions natively.
- **Smart Operator Parsing:** Dynamically breaks down long expressions based on operator precedence rules.
- **Interactive Mathematical GUI:** Built-in buttons for standard operations to eliminate syntax mistakes, featuring smart cursor relocation (e.g., clicking `sin` automatically places your cursor inside the parentheses `sin(|)`).
- **Scrollable Result Box:** Got an extremely long derivative? The horizontal scrollbar allows you to pan through massive mathematical outputs seamlessly.
- **Robust Error Catching:** Instantly alerts you if there are unmatched brackets or bad math formatting without crashing the application.

---

## 🛠️ Supported Functions

The app can differentiate combinations of the following terms using standard math notation:

| Category | Supported Functions |
| :--- | :--- |
| **Algebraic** | Powers (`x^n`), Addition (`+`), Subtraction (`-`), Multiplication (`*`), Division (`/`) |
| **Trigonometric** | `sin(x)`, `cos(x)`, `tan(x)`, `cosec(x)`, `sec(x)`, `cot(x)` |
| **Inverse Trig** | `arcsin(x)`, `arccos(x)`, `arctan(x)` |
| **Exponential & Logarithmic** | Natural Log (`ln(x)`), Exponential (`exp(x)` or `e^(x)`) |

---

## 🚀 Getting Started

### Prerequisites

You only need **Python 3.x** installed. The application uses `tkinter`, which comes pre-bundled with standard Python installations.

### Running the App

1. Copy the code into a Python file, for example, `derivative_finder.py`.
2. Open your terminal or command prompt, navigate to the file directory, and run:
