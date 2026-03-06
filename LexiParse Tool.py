import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from anytree import Node, RenderTree
import pyperclip

# ------------------- Token Patterns ------------------
token_patterns = [
    ("Keyword", r"\b(int|if|else|return|scanf|printf|void|while|for)\b"),
    ("Function", r"\b(printf|scanf)\b"),
    ("Identifier", r"\b[_a-zA-Z][_a-zA-Z0-9]*\b"),
    ("Number", r"\b\d+\b"),
    ("Operator", r"[+\-*/%=]"),
    ("Special Character", r"[{}()[\];,]"),
    ("String", r'".*?"'),
]

symbol_table = []  # Global symbol table
token_list = []     # Store last token list for copying or parse tree

# ------------------- Tokenizer -------------------
def tokenize_code(code):
    result = []
    symbol_table.clear()
    lines = code.splitlines()
    for line_num, line in enumerate(lines, 1):
        index = 0
        while index < len(line):
            match_found = False
            for token_type, pattern in token_patterns:
                regex = re.compile(pattern)
                match = regex.match(line, index)
                if match:
                    value = match.group()
                    result.append((value, token_type, line_num))
                    if token_type == "Identifier":
                        symbol_table.append((value, token_type, line_num))
                    index = match.end()
                    match_found = True
                    break
            if not match_found:
                if not line[index].isspace():
                    result.append((line[index], "Unknown", line_num))
                index += 1
    return result

# ------------------- Actions -------------------
def run_tokenizer():
    global token_list
    code = code_input.get("1.0", tk.END)
    token_list = tokenize_code(code)
    output_table.delete(*output_table.get_children())
    for value, ttype, line in token_list:
        output_table.insert("", "end", values=(value, ttype, line))

def clear_all():
    code_input.delete("1.0", tk.END)
    output_table.delete(*output_table.get_children())

def show_symbol_table():
    if not symbol_table:
        messagebox.showinfo("Symbol Table", "No identifiers found.")
        return
    top = tk.Toplevel(root)
    top.title("Symbol Table")
    top.geometry("400x300")
    table = ttk.Treeview(top, columns=("Name", "Type", "Line"), show="headings")
    for col in ("Name", "Type", "Line"):
        table.heading(col, text=col)
        table.column(col, width=120)
    table.pack(fill="both", expand=True)
    for entry in symbol_table:
        table.insert("", "end", values=entry)

def check_syntax():
    code = code_input.get("1.0", tk.END)
    errors = []
    lines = code.splitlines()
    for i, line in enumerate(lines, 1):
        if line.strip().endswith("{") and not any(l.strip() == "}" for l in lines[i:]):
            errors.append(f"Missing closing '}}' after line {i}")
        if ("if" in line or "else" in line) and not line.strip().endswith(":") and not line.strip().endswith("{"):
            if not line.strip().endswith(")"):
                errors.append(f"Suspicious 'if/else' without condition closure at line {i}")
        if line.strip() and not line.strip().endswith((";", "{", "}", ":")) and not line.strip().startswith("#"):
            if not line.strip().startswith("if") and not line.strip().startswith("else"):
                errors.append(f"Missing semicolon at line {i}")
    if errors:
        messagebox.showerror("Syntax Errors", "\n".join(errors))
    else:
        messagebox.showinfo("Syntax Check", "No syntax errors detected!")

def copy_tokens():
    if not token_list:
        messagebox.showinfo("Copy Tokens", "No tokens to copy. Run tokenizer first.")
        return
    formatted = "\n".join([f"{val} ({ttype}) @ line {line}" for val, ttype, line in token_list])
    pyperclip.copy(formatted)
    messagebox.showinfo("Copy Tokens", "Token list copied to clipboard!")

def generate_parse_tree():
    if not token_list:
        messagebox.showinfo("Parse Tree", "No tokens to generate tree. Run tokenizer first.")
        return
    root_node = Node("Program")
    for val, ttype, line in token_list:
        Node(f"{val} [{ttype}]", parent=root_node)
    tree_window = tk.Toplevel(root)
    tree_window.title("Parse Tree (Mock)")
    tree_text = tk.Text(tree_window, font=("Courier", 10))
    tree_text.pack(expand=True, fill="both")
    for pre, _, node in RenderTree(root_node):
        tree_text.insert(tk.END, f"{pre}{node.name}\n")

def load_file():
    file_path = filedialog.askopenfilename(filetypes=[("Code files", "*.c *.cpp *.txt")])
    if file_path:
        with open(file_path, "r") as f:
            content = f.read()
        code_input.delete("1.0", tk.END)
        code_input.insert("1.0", content)

# ------------------- GUI Setup -------------------
root = tk.Tk()
root.title("Lexical Analyzer")
root.geometry("950x590")
root.configure(bg="#cdeefd")

# Code input
tk.Label(root, text="Enter your code:", bg="#cdeefd", font=("Arial", 12, "bold")).place(x=90, y=10)
code_input = tk.Text(root, height=20, width=45, font=("Courier", 10))
code_input.place(x=30, y=40)

# Token table output
tk.Label(root, text="Tokenized Output:", bg="#cdeefd", font=("Arial", 12, "bold")).place(x=630, y=10)
columns = ("Token", "Type", "Line")
output_table = ttk.Treeview(root, columns=columns, show="headings", height=20)
for col in columns:
    output_table.heading(col, text=col)
    output_table.column(col, width=130)
output_table.place(x=480, y=40)

# Buttons
tk.Button(root, text="Tokenize", width=15, command=run_tokenizer, bg="#90ee90").place(x=60, y=470)
tk.Button(root, text="Clear", width=15, command=clear_all, bg="#ffcccb").place(x=210, y=470)
tk.Button(root, text="Show Symbol Table", width=18, command=show_symbol_table, bg="#add8e6").place(x=360, y=470)
tk.Button(root, text="Check Syntax", width=15, command=check_syntax, bg="#d1b3ff").place(x=510, y=470)
tk.Button(root, text="Copy Tokens", width=15, command=copy_tokens, bg="#f0e68c").place(x=660, y=470)
tk.Button(root, text="Generate Parse Tree", width=18, command=generate_parse_tree, bg="#ffdead").place(x=60, y=520)
tk.Button(root, text="Load File", width=15, command=load_file, bg="#e6e6fa").place(x=240, y=520)

root.mainloop()