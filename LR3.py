import math
import re
import tkinter as tk
from tkinter import filedialog

def read_svg(filename):
    try:
        with open(filename, 'r') as f:
            text = f.read()
        radii = re.findall(r'r="([^"]*)"', text)
        if len(radii) < 2: return 80, 40
        r_list = sorted([abs(int(float(r))) for r in radii], reverse=True)
        return r_list[0], r_list[1]
    except:
        return 80, 40

def save_pbm(img, filename):
    with open(filename, 'w') as f:
        f.write("P1\n400 400\n")
        for row in img:
            f.write(' '.join(str(p) for p in row) + '\n')

def plot_pixel(img, x, y):
    if 0 <= x < 400 and 0 <= y < 400:
        img[int(y)][int(x)] = 1

def draw_equation(cx, cy, r, img):
    for x in range(int(cx - r), int(cx + r + 1)):
        y_sq = r**2 - (x - cx)**2
        if y_sq >= 0:
            y = cy - math.sqrt(y_sq)
            plot_pixel(img, x, y)

def draw_parametric(cx, cy, r, img):
    for deg in range(180, 361):
        a = math.radians(deg)
        x = cx + r * math.cos(a)
        y = cy + r * math.sin(a)
        plot_pixel(img, x, y)

def draw_bresenham(cx, cy, r, img):
    x, y, d = 0, int(r), 3 - 2 * int(r)
    while x <= y:
        plot_pixel(img, cx + x, cy - y)
        plot_pixel(img, cx - x, cy - y)
        plot_pixel(img, cx + y, cy - x)
        plot_pixel(img, cx - y, cy - x)
        if d < 0: d += 4 * x + 6
        else:
            d += 4 * (x - y) + 10
            y -= 1
        x += 1

def render_arbelos(method, r1, r2, img):
    R_big = r1 + r2
    base_y, center_x = 250, 200
    method(center_x, base_y, R_big, img)
    method(center_x - R_big + r1, base_y, r1, img)
    method(center_x + R_big - r2, base_y, r2, img)
    for x in range(int(center_x - R_big), int(center_x + R_big)):
        plot_pixel(img, x, base_y)

class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.geometry("1450x550")
        self.root.title("Lab 4 - Variant 4 (Arbelos)")
        
        btn_fr = tk.Frame(self.root)
        btn_fr.pack(pady=10)
        
        tk.Button(btn_fr, text="Load SVG", command=self.load, width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_fr, text="Draw Arbelos", command=self.draw, width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_fr, text="Save PBM", command=self.save, width=12).pack(side=tk.LEFT, padx=5)
        
        c_frame = tk.Frame(self.root)
        c_frame.pack()
        
        self.canvases = []
        titles = ["Original SVG", "Equation", "Parametric", "Bresenham", "Built-in"]
        for i, t in enumerate(titles):
            tk.Label(c_frame, text=t, font=("Arial", 10, "bold")).grid(row=0, column=i)
            c = tk.Canvas(c_frame, width=270, height=270, bg='white', relief="solid", bd=1)
            c.grid(row=1, column=i, padx=5)
            self.canvases.append(c)
            
        self.r1, self.r2 = 80, 40
        self.images = []

    def load(self):
        f = filedialog.askopenfilename(filetypes=[("SVG", "*.svg")])
        if f:
            self.r1, self.r2 = read_svg(f)
            self.show_original()

    def show_original(self):
        c = self.canvases[0]
        c.delete("all")
        R = self.r1 + self.r2
        sc = 120 / R
        c.create_arc(135-R*sc, 220-R*sc, 135+R*sc, 220+R*sc, start=0, extent=180, style='arc', outline="blue", width=2)
        c.create_arc(135-R*sc, 220-self.r1*sc, 135-R*sc+2*self.r1*sc, 220+self.r1*sc, start=0, extent=180, style='arc', outline="red", width=2)
        c.create_arc(135+R*sc-2*self.r2*sc, 220-self.r2*sc, 135+R*sc, 220+self.r2*sc, start=0, extent=180, style='arc', outline="green", width=2)
        c.create_line(135-R*sc, 220, 135+R*sc, 220, fill="black")

    def draw(self):
        methods = [draw_equation, draw_parametric, draw_bresenham, draw_parametric]
        self.images = []
        for i in range(4):
            canv = self.canvases[i+1]
            canv.delete("all")
            img = [[0]*400 for _ in range(400)]
            render_arbelos(methods[i], self.r1, self.r2, img)
            self.images.append(img)
            for y in range(0, 400):
                for x in range(0, 400):
                    if img[y][x]:
                        nx, ny = x * 270 // 400, y * 270 // 400
                        canv.create_rectangle(nx, ny, nx+1, ny+1, fill="black", outline="")

    def save(self):
        if not self.images: return
        f = filedialog.asksaveasfilename(defaultextension=".pbm")
        if f: save_pbm(self.images[0], f)

if __name__ == "__main__":
    App().root.mainloop()