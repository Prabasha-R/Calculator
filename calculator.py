import tkinter as tk
import ast
import operator

# Safe arithmetic operations (no eval)
_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

def safe_calculate(expression):
    """Evaluate basic arithmetic without using eval()."""
    def calculate_node(node):
        if isinstance(node, ast.Expression):
            return calculate_node(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPERATORS:
            left = calculate_node(node.left)
            right = calculate_node(node.right)
            return _ALLOWED_OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPERATORS:
            return _ALLOWED_OPERATORS[type(node.op)](calculate_node(node.operand))
        raise ValueError("Invalid expression")

    tree = ast.parse(expression, mode="eval")
    result = calculate_node(tree)
    if isinstance(result, float) and (result != result or abs(result) == float("inf")):
        raise ValueError("Invalid result")
    return result


class Calculator:
    BG = "#171923"
    DISPLAY_BG = "#202432"
    NUMBER_BG = "#2B3040"
    NUMBER_HOVER = "#3A4052"
    OPERATOR_BG = "#FF9F43"
    OPERATOR_HOVER = "#F28C28"
    TEXT = "#F5F6FA"
    MUTED = "#AAB0C0"
    DANGER = "#E85D75"

    def __init__(self, root):
        self.root = root
        self.root.title("Calculator - Python Calculator")
        self.root.geometry("360x540")
        self.root.resizable(False, False)
        self.root.configure(bg=self.BG)

        self.expression = ""
        self.just_calculated = False

        self.create_widgets()
        self.root.bind("<Key>", self.handle_keyboard)

    def create_widgets(self):
        header = tk.Frame(self.root, bg=self.BG)
        header.pack(fill="x", padx=22, pady=(20, 10))

        tk.Label(
            header, text="Calculator", bg=self.BG, fg=self.TEXT,
            font=("Segoe UI", 19, "bold")
        ).pack(side="left")

        tk.Label(
            header, text="For mathematical operations", bg=self.BG, fg=self.MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right", pady=8)

        display_frame = tk.Frame(self.root, bg=self.DISPLAY_BG)
        display_frame.pack(fill="x", padx=18, pady=(8, 18))

        self.history_label = tk.Label(
            display_frame, text="", anchor="e",
            bg=self.DISPLAY_BG, fg=self.MUTED,
            font=("Segoe UI", 11), padx=16
        )
        self.history_label.pack(fill="x", pady=(17, 3))

        self.display = tk.Label(
            display_frame, text="0", anchor="e",
            bg=self.DISPLAY_BG, fg=self.TEXT,
            font=("Segoe UI", 30, "bold"), padx=16
        )
        self.display.pack(fill="x", pady=(0, 17))

        buttons_frame = tk.Frame(self.root, bg=self.BG)
        buttons_frame.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        buttons = [
            [("AC", "clear"), ("⌫", "delete"), ("%", "operator"), ("÷", "operator")],
            [("7", "number"), ("8", "number"), ("9", "number"), ("×", "operator")],
            [("4", "number"), ("5", "number"), ("6", "number"), ("-", "operator")],
            [("1", "number"), ("2", "number"), ("3", "number"), ("+", "operator")],
            [("±", "special"), ("0", "number"), (".", "number"), ("=", "equal")],
        ]

        for row_index, row in enumerate(buttons):
            buttons_frame.grid_rowconfigure(row_index, weight=1)
            for col_index, (label, kind) in enumerate(row):
                buttons_frame.grid_columnconfigure(col_index, weight=1)
                self.make_button(buttons_frame, label, kind, row_index, col_index)

    def make_button(self, parent, label, kind, row, col):
        colors = {
            "number": (self.NUMBER_BG, self.NUMBER_HOVER, self.TEXT),
            "operator": (self.OPERATOR_BG, self.OPERATOR_HOVER, "#171923"),
            "clear": ("#3A3040", "#514052", "#FFB4C0"),
            "delete": ("#3A3040", "#514052", "#FFB4C0"),
            "special": (self.NUMBER_BG, self.NUMBER_HOVER, self.TEXT),
            "equal": ("#48C78E", "#35AD78", "#10251D"),
        }
        normal, hover, foreground = colors[kind]

        button = tk.Button(
            parent, text=label, command=lambda value=label: self.on_button(value),
            bg=normal, fg=foreground, activebackground=hover,
            activeforeground=foreground, relief="flat", bd=0,
            font=("Segoe UI", 16, "bold" if kind in ("operator", "equal") else "normal"),
            cursor="hand2", takefocus=False
        )
        button.grid(row=row, column=col, sticky="nsew", padx=5, pady=5, ipady=10)
        button.bind("<Enter>", lambda event, b=button, c=hover: b.config(bg=c))
        button.bind("<Leave>", lambda event, b=button, c=normal: b.config(bg=c))

    def update_display(self):
        shown = self.expression.replace("*", "×").replace("/", "÷")
        self.display.config(text=shown if shown else "0")

    def on_button(self, value):
        if value == "AC":
            self.clear()
        elif value == "⌫":
            self.delete_last()
        elif value == "=":
            self.calculate()
        elif value == "±":
            self.toggle_sign()
        elif value == "%":
            self.percentage()
        else:
            self.add_to_expression(value)

    def add_to_expression(self, value):
        value = {"×": "*", "÷": "/"}.get(value, value)
        if self.just_calculated and value not in "+-*/%":
            self.expression = ""
            self.history_label.config(text="")
        self.just_calculated = False

        if value in "+-*/%":
            if not self.expression:
                if value != "-":
                    return
            elif self.expression[-1] in "+-*/%":
                self.expression = self.expression[:-1]
        elif value == ".":
            current_number = self.expression.split("+")[-1].split("-")[-1].split("*")[-1].split("/")[-1]
            if "." in current_number:
                return

        self.expression += value
        self.update_display()

    def clear(self):
        self.expression = ""
        self.just_calculated = False
        self.history_label.config(text="")
        self.update_display()

    def delete_last(self):
        if self.just_calculated:
            self.clear()
            return
        self.expression = self.expression[:-1]
        self.update_display()

    def calculate(self):
        if not self.expression:
            return
        try:
            original = self.expression
            result = safe_calculate(original)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.history_label.config(
                text=original.replace("*", "×").replace("/", "÷") + " ="
            )
            self.expression = str(result)
            self.display.config(text=self.expression)
            self.just_calculated = True
        except ZeroDivisionError:
            self.display.config(text="Cannot divide by zero")
            self.expression = ""
            self.just_calculated = True
        except (ValueError, SyntaxError, TypeError, OverflowError):
            self.display.config(text="Invalid expression")
            self.expression = ""
            self.just_calculated = True

    def toggle_sign(self):
        if not self.expression:
            self.expression = "-"
        elif self.expression.startswith("-"):
            self.expression = self.expression[1:]
        else:
            self.expression = "-" + self.expression
        self.just_calculated = False
        self.update_display()

    def percentage(self):
        if not self.expression:
            return
        try:
            result = safe_calculate(self.expression) / 100
            self.expression = str(result)
            self.just_calculated = True
            self.update_display()
        except (ValueError, SyntaxError, ZeroDivisionError):
            self.display.config(text="Invalid expression")
            self.expression = ""

    def handle_keyboard(self, event):
        char = event.char
        if char in "0123456789.":
            self.add_to_expression(char)
        elif char in "+-*/%":
            self.add_to_expression(char)
        elif event.keysym in ("Return", "KP_Enter"):
            self.calculate()
        elif event.keysym == "BackSpace":
            self.delete_last()
        elif event.keysym == "Escape":
            self.clear()


if __name__ == "__main__":
    root = tk.Tk()
    app = Calculator(root)
    root.mainloop()
