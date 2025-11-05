import tkinter as tk
import re        #for decimal logics
import ast      #for safe eval

#colors for buttons
BG= "#ebfaeb"
DISPLAY_BG= "white"
TEXT_COLOR= "black"
BTN_BG= "#f5f5ef"
OP_BG= "#ffdb4d"
EQ_BG= "#33cc33"
CLR_BG= "#ff4d4d"
BK_BG= "#ffd11a"

#Define the text style and size
FONT_MAIN=("Segoe UI", 14)
FONT_DISPLAY=("Segoe UI", 24)

#Define the operators that use in the calculator
OPS_DISPLAY=["+","-","×","÷"]


def safe_eval(expr: str):
    expr = expr.strip()
    node = ast.parse(expr, mode = "eval")

    def _eval(n):
        if isinstance(n,ast.Expression):
            return _eval(n.body)

        if isinstance(n,ast.BinOp):
            left = _eval(n.left)
            right = _eval(n.right)
            if isinstance(n.op , ast.Add):
                return left + right
            if isinstance(n.op,ast.Sub):
                return left - right
            if isinstance(n.op,ast.Mult):
                return left * right
            if isinstance(n.op,ast.Div):
                return left / right
            raise TypeError("Operator not allowed")

        if isinstance(n,ast.UnaryOp):
            val = _eval(n.operand)
            if isinstance(n.op,ast.UAdd):
                return +val
            if isinstance(n.op, ast.USub):
                return -val
            raise TypeError("Unary operator not allowed")

        if isinstance(n, ast.Constant):
            if isinstance(n.value, (int, float)):
                return n.value
            raise TypeError("Constant type not allowed")

        if isinstance(n, ast.Num):
            return n.n

        if isinstance(n, ast.Tuple):
            raise TypeError("Tuples not allowed")
        if isinstance(n, (ast.Call, ast.Name)):
            raise TypeError("Call/Name not allowed")
        if isinstance(n, (ast.Subscript, ast.Attribute)):
            raise TypeError("Complex AST not allowed")
        if isinstance(n, (ast.List, ast.Dict, ast.Set)):
            raise TypeError("Collections not allowed")

        raise TypeError("Unexpected expression")

    return _eval(node)



class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.configure(bg=BG)
        self.resizable(False, False)#The window can't be resize

        self.display_var = tk.StringVar(value="")
        self.error_state  = False # If have a error state clear it in next input.

        self._build_ui()  #UI widgets
        self._bind_keys() #keyboard shortkuts
        self._center()   #Window align to the center of screen

    #let's build the UI
    def _build_ui(self):
        self.entry = tk.Entry(
            self,
            textvariable=self.display_var,
            font=FONT_DISPLAY,
            bd=0,
            bg=DISPLAY_BG,
            fg=TEXT_COLOR,
            justify="right",#Align to the right the cmd
            insertbackground=TEXT_COLOR,
            relief="flat",
        )
        self.entry.grid(row=0,column=0,columnspan=4,sticky="nsew", padx=12, pady=(12,8), ipady=12)

        #Grid column/row size rules balance
        for c in range(4):
            self.grid_columnconfigure(c,weight=1,minsize=70)

        for r in range(1,6):
            self.grid_rowconfigure(r,weight=1,minsize=60)

        #Button Layout
        #Row 1
        self._btn("C",1,0,bg=CLR_BG,fg="white",cmd=self.clear)
        self._btn("⌫",1,1,bg=BK_BG,fg="black",cmd=self.backspace)
        self._btn("÷",1,2,bg=OP_BG,cmd=lambda:self.press_op("÷"))
        self._btn("×",1,3,bg=OP_BG,cmd=lambda:self.press_op("×"))

        #Row 2
        self._btn("7",2,0,cmd=lambda:self.press("7"))
        self._btn("8",2,1,cmd=lambda:self.press("8"))
        self._btn("9",2,2,cmd=lambda:self.press("9"))
        self._btn("-",2,3,bg=OP_BG,cmd=lambda:self.press_op("-"))

        #Row 3
        self._btn("4",3,0,cmd=lambda:self.press("4"))
        self._btn("5",3,1,cmd=lambda:self.press("5"))
        self._btn("6",3,2,cmd=lambda:self.press("6"))
        self._btn("+",3,3,bg=OP_BG,cmd=lambda:self.press_op("+"))

        #Row 4
        self._btn("1",4,0,cmd=lambda:self.press("1"))
        self._btn("2",4,1,cmd=lambda:self.press("2"))
        self._btn("3",4,2,cmd=lambda:self.press("3"))
        self._btn("=",4,3,bg=EQ_BG,fg="white",cmd=self.equals, rowspan=2)

        #Row 5
        self._btn("0",5,0,cmd=lambda:self.press("0"),colspan=2)
        self._btn(".",5,2,cmd=lambda:self.press("."))

    def _btn(self,text,r,c,cmd=None,bg=BTN_BG, fg="black",colspan=1, rowspan=1):
        b=tk.Button(
            self,
            text=text,
            font=FONT_MAIN,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=10,
            pady=10,
            command=cmd,
        )
        b.grid(row=r, column=c,columnspan=colspan, rowspan=rowspan, sticky="nsew",padx=8,pady=8 )

    def _center(self):  #to align the window center
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 3
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _ends_with_op(self,s:str) -> bool: #check weather a operator is in the end of the string
        return len(s) > 0 and s[-1] in OPS_DISPLAY

    def _can_add_decimal(self,s:str) -> bool: #Check weather can add a '.' to the end of the string
        last_part = re.split(r"[+\-×÷]",s)[-1]
        return "." not in last_part

    def press(self,ch:str): #Is there any error when input digits clear them and reset
        if self.error_state:
            self.display_var.set("")
            self.error_state = False

        s = self.display_var.get()

        if ch==".":
            if not s or self._ends_with_op(s):
                if self._can_add_decimal(s + "0."):
                    self.display_var.set(s+ "0.")
                return
            if self._can_add_decimal(s):
                self.display_var.set(s + ".")
            return

        self.display_var.set(s + ch)

    def press_op(self,op:str):
        if self.error_state:
            return
        s = self.display_var.get()
        if not s:
            if op == "-":
                self.display_var.set("-")
            return
        if self._ends_with_op(s):
            self.display_var.set(s[:-1] + op)
        else:
            self.display_var.set(s + op)

    def clear(self): #Clear the whole dispaly
        self.display_var.set("")
        self.error_state = False

    def backspace(self): #Backspace key
        if self.error_state:
            self.clear()
            return
        s = self.display_var.get()
        if s:
            self.display_var.set(s[:-1])

    def equals(self):
        if self.error_state:
            return
        s = self.display_var.get()
        if not s:
            return
        if self._ends_with_op(s):
            s = s[:-1]

        expr = s.replace("×", "*").replace("÷", "/")
        try:
            result = safe_eval(expr)
            if isinstance(result,float) and result.is_integer():
                result = int(result)
            else:
                result = float(f"{float(result):.10f}")
                if float(result).is_integer():
                    result = int(result)
            self.display_var.set(str(result))
        except ZeroDivisionError:
            self.display_var.set("Error (÷ by 0)")
            self.error_state = True
        except Exception:
            self.display_var.set("Error")
            self.error_state = True

    def _bind_keys(self):
        self.bind("<Key>",self._on_key)
        self.bind("<Return>",lambda e:self.equals())
        self.bind("<KP_Enter>",lambda e:self.equals())
        self.bind("<BackSpace>", lambda e: self.backspace())
        self.bind("<Escape>", lambda e: self.clear())

    def _on_key(self,event):
        ch = event.char
        if ch in "0123456789":
            self.press(ch)
        elif ch == ".":
            self.press(".")
        elif ch in "+-*/":
            disp = {"+": "+", "-": "-", "*": "×", "/": "÷"}[ch]
            self.press_op(disp)
        elif ch == "=":
            self.equals()


if __name__ == "__main__":
    app = Calculator()
    app.mainloop() 