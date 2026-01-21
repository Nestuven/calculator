import tkinter as tk
from tkinter import messagebox
import math
import re

class ComplexCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("進階科學計算機")
        self.root.geometry("400x600")
        self.root.resizable(False, False)

        # 顏色設定 (更現代的配色)
        self.colors = {
            "light": {
                "bg": "#F3F3F3",
                "fg": "#1C1C1C",
                "btn_num": "#FFFFFF",
                "btn_op": "#F9F9F9",
                "btn_sci": "#F0F0F0",
                "btn_equal": "#0078D7",
                "btn_equal_fg": "#FFFFFF",
                "btn_clear": "#E81123",
                "btn_clear_fg": "#FFFFFF",
                "btn_special": "#E1E1E1",
                "display_bg": "#F3F3F3",
                "hover": "#D1D1D1"
            },
            "dark": {
                "bg": "#202020",
                "fg": "#FFFFFF",
                "btn_num": "#3B3B3B",
                "btn_op": "#323232",
                "btn_sci": "#323232",
                "btn_equal": "#4CC2FF",
                "btn_equal_fg": "#000000",
                "btn_clear": "#FF99A4",
                "btn_clear_fg": "#000000",
                "btn_special": "#323232",
                "display_bg": "#202020",
                "hover": "#454545"
            }
        }

        # 狀態設定
        self.current_expression = ""
        self.history = []
        self.memory = 0
        self.is_dark_mode = False
        self.is_degree_mode = True
        self.theme = self.colors["light"]

        self.create_widgets()
        self.bind_keys()

    def create_widgets(self):
        self.root.config(bg=self.theme["bg"])
        
        # 顯示區域
        self.display_frame = tk.Frame(self.root, bg=self.theme["bg"], padx=20, pady=20)
        self.display_frame.pack(fill=tk.BOTH)

        self.mode_label = tk.Label(
            self.display_frame, text="DEG", font=("Segoe UI", 10, "bold"),
            bg=self.theme["bg"], fg="#0078D7"
        )
        self.mode_label.pack(side=tk.LEFT)

        self.history_label = tk.Label(
            self.display_frame, text="", anchor="e", font=("Segoe UI", 12),
            bg=self.theme["display_bg"], fg="#808080", padx=10
        )
        self.history_label.pack(fill=tk.X)

        self.display_var = tk.StringVar(value="0")
        self.display_label = tk.Label(
            self.display_frame, textvariable=self.display_var, font=("Segoe UI Semibold", 36),
            anchor="e", bg=self.theme["display_bg"], fg=self.theme["fg"],
            padx=10, pady=10
        )
        self.display_label.pack(fill=tk.X)

        # 按鈕區域
        self.buttons_frame = tk.Frame(self.root, bg=self.theme["bg"], padx=10, pady=10)
        self.buttons_frame.pack(fill=tk.BOTH, expand=True)

        # 按鈕配置
        buttons = [
            ('MC', 'M+', 'M-', 'MR', 'Theme'),
            ('sin', 'cos', 'tan', 'log', 'ln'),
            ('(', ')', '√', '^', '/'),
            ('7', '8', '9', '*', 'π'),
            ('4', '5', '6', '-', 'e'),
            ('1', '2', '3', '+', '!'),
            ('0', '.', 'Deg', 'DEL', '='),
            ('His', 'C', '', '', '')
        ]

        self.button_objs = {}

        for r, row in enumerate(buttons):
            for c, char in enumerate(row):
                if not char: continue
                
                btn_style = self.get_button_style(char)
                btn = tk.Button(
                    self.buttons_frame, text=char, font=("Segoe UI", 11),
                    bg=btn_style["bg"], fg=btn_style["fg"],
                    command=lambda x=char: self.on_button_click(x),
                    relief=tk.FLAT, bd=0, width=5, height=2,
                    activebackground=self.theme["hover"],
                    activeforeground=btn_style["fg"]
                )
                btn.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")
                
                # 懸停效果
                btn.bind("<Enter>", lambda e, b=btn, s=btn_style: self.on_hover(b, s, True))
                btn.bind("<Leave>", lambda e, b=btn, s=btn_style: self.on_hover(b, s, False))
                
                self.button_objs[char] = btn

        for i in range(5):
            self.buttons_frame.grid_columnconfigure(i, weight=1)
        for i in range(8):
            self.buttons_frame.grid_rowconfigure(i, weight=1)

    def bind_keys(self):
        self.root.bind("<Key>", self.on_key_press)

    def on_key_press(self, event):
        key = event.char
        if key.isdigit() or key in "+-*/.()":
            self.on_button_click(key)
        elif event.keysym == "Return":
            self.on_button_click("=")
        elif event.keysym == "BackSpace":
            self.on_button_click("DEL")
        elif event.keysym == "Escape":
            self.on_button_click("C")

    def on_button_click(self, char):
        if char == '=':
            self.calculate()
        elif char == 'C':
            self.current_expression = ""
            self.display_var.set("0")
            self.history_label.config(text="")
        elif char == 'DEL':
            self.current_expression = self.current_expression[:-1]
            self.display_var.set(self.display_var.get()[:-1] if len(self.display_var.get()) > 1 else "0")
        elif char == 'π':
            self.current_expression += "math.pi"
            self.display_var.set((self.display_var.get() if self.display_var.get() != "0" else "") + "π")
        elif char == 'e':
            self.current_expression += "math.e"
            self.display_var.set((self.display_var.get() if self.display_var.get() != "0" else "") + "e")
        elif char == 'His':
            self.show_history()
        elif char == 'Theme':
            self.toggle_theme()
        elif char == 'Deg' or char == 'Rad':
            self.toggle_mode()
        elif char in ('MC', 'M+', 'M-', 'MR'):
            self.handle_memory(char)
        elif char in ('sin', 'cos', 'tan', 'log', 'ln', '√', '!'):
            self.current_expression += char + "("
            self.display_var.set((self.display_var.get() if self.display_var.get() != "0" else "") + char + "(")
        else:
            if self.display_var.get() == "0" and char.isdigit():
                self.current_expression = char
                self.display_var.set(char)
            else:
                self.current_expression += str(char)
                self.display_var.set(self.display_var.get() + str(char))

    def get_button_style(self, char):
        if char == '=':
            return {"bg": self.theme["btn_equal"], "fg": self.theme["btn_equal_fg"]}
        elif char in ('C', 'DEL'):
            return {"bg": self.theme["btn_clear"], "fg": self.theme["btn_clear_fg"]}
        elif char.isdigit() or char == '.':
            return {"bg": self.theme["btn_num"], "fg": self.theme["fg"]}
        elif char in ('+', '-', '*', '/', '(', ')'):
            return {"bg": self.theme["btn_op"], "fg": self.theme["fg"]}
        elif char in ('Theme', 'Deg', 'His'):
            return {"bg": self.theme["btn_special"], "fg": self.theme["fg"]}
        else:
            return {"bg": self.theme["btn_sci"], "fg": self.theme["fg"]}

    def on_hover(self, btn, style, entering):
        if entering:
            btn.config(bg=self.theme["hover"])
        else:
            btn.config(bg=style["bg"])

    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.theme = self.colors["dark"] if self.is_dark_mode else self.colors["light"]
        self.update_ui_colors()

    def update_ui_colors(self):
        self.root.config(bg=self.theme["bg"])
        self.display_frame.config(bg=self.theme["bg"])
        self.mode_label.config(bg=self.theme["bg"], fg="#0078D7" if not self.is_dark_mode else "#4CC2FF")
        self.history_label.config(bg=self.theme["display_bg"], fg="#808080")
        self.display_label.config(bg=self.theme["display_bg"], fg=self.theme["fg"])
        self.buttons_frame.config(bg=self.theme["bg"])
        
        for char, btn in self.button_objs.items():
            btn_style = self.get_button_style(char)
            btn.config(
                bg=btn_style["bg"], 
                fg=btn_style["fg"],
                activebackground=self.theme["hover"],
                activeforeground=btn_style["fg"]
            )
            # 重新綁定懸停事件以使用新的顏色
            btn.bind("<Enter>", lambda e, b=btn, s=btn_style: self.on_hover(b, s, True))
            btn.bind("<Leave>", lambda e, b=btn, s=btn_style: self.on_hover(b, s, False))

    def toggle_mode(self):
        self.is_degree_mode = not self.is_degree_mode
        mode_text = "DEG" if self.is_degree_mode else "RAD"
        self.mode_label.config(text=mode_text)
        self.button_objs['Deg'].config(text="Deg" if self.is_degree_mode else "Rad")

    def handle_memory(self, op):
        try:
            # 這裡簡單處理，只取顯示數字的第一個有效數值
            current_val = float(eval(self.current_expression, {"math": math}))
            if op == 'MC':
                self.memory = 0
            elif op == 'M+':
                self.memory += current_val
            elif op == 'M-':
                self.memory -= current_val
            elif op == 'MR':
                self.current_expression = str(self.memory)
                self.display_var.set(self.current_expression)
        except:
            pass

    def calculate(self):
        try:
            expr = self.current_expression
            
            # 使用正則處理三角函數，確保括號內的內容被正確轉換
            if self.is_degree_mode:
                # 匹配 sin(...) 並將內容包裝在 math.radians 中
                expr = re.sub(r'sin\(([^)]+)\)', r'math.sin(math.radians(\1))', expr)
                expr = re.sub(r'cos\(([^)]+)\)', r'math.cos(math.radians(\1))', expr)
                expr = re.sub(r'tan\(([^)]+)\)', r'math.tan(math.radians(\1))', expr)
            else:
                expr = expr.replace('sin(', 'math.sin(')
                expr = expr.replace('cos(', 'math.cos(')
                expr = expr.replace('tan(', 'math.tan(')

            expr = expr.replace('√(', 'math.sqrt(')
            expr = expr.replace('^', '**')
            expr = expr.replace('log(', 'math.log10(')
            expr = expr.replace('ln(', 'math.log(')
            
            # 處理階乘 ! (支援數字與括號後的階乘)
            expr = re.sub(r'(\d+)!', r'math.factorial(\1)', expr)
            # 處理如 (5)! 這種情況
            expr = re.sub(r'\(([^)]+)\)!', r'math.factorial(\1)', expr)

            # 評估表達式
            result = eval(expr, {"math": math, "__builtins__": None})
            
            # 格式化結果
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10) # 避免浮點數精度問題
            
            formatted_result = str(result)
            self.history.append(f"{self.display_var.get()} = {formatted_result}")
            self.history_label.config(text=f"{self.display_var.get()} =")
            self.display_var.set(formatted_result)
            self.current_expression = formatted_result
        except Exception as e:
            messagebox.showerror("錯誤", f"無效的表達式: {e}")
            self.current_expression = ""
            self.display_var.set("0")

    def show_history(self):
        if not self.history:
            messagebox.showinfo("歷史紀錄", "尚無紀錄")
            return
        history_str = "\n".join(self.history[-10:]) # 顯示最後10筆
        messagebox.showinfo("歷史紀錄 (最近10筆)", history_str)

if __name__ == "__main__":
    root = tk.Tk()
    app = ComplexCalculator(root)
    root.mainloop()
