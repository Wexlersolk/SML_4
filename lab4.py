import tkinter as tk
from tkinter import ttk, messagebox
import time, random
from collections import deque


COLOR_OBS = "#2b2b2b"
COLOR_FREE = "#ffffff"
COLOR_START = "#2ecc71"
COLOR_GOAL = "#e74c3c"
COLOR_VISITED1 = "#b3d9ff"  
COLOR_VISITED2 = "#f9c0c0"  
COLOR_FRONTIER1 = "#2980b9"
COLOR_FRONTIER2 = "#c0392b"
COLOR_PATH = "#f1c40f"
GRID_LINE = "#cccccc"

class BiWaveApp:
    def __init__(self, root):
        self.root = root
        root.title("Двонаправлений хвильовий пошук — лабораторна")

        # параметри
        self.rows = tk.IntVar(value=20)
        self.cols = tk.IntVar(value=20)
        self.animation_speed = tk.DoubleVar(value=0.02)
        self.operator_type = tk.StringVar(value="4")

        self.grid = []
        self.start = None
        self.goal = None

        self.setup_ui()
        self.reset_grid()

    def setup_ui(self):
        control = ttk.Frame(self.root)
        control.pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=6)

        size_frame = ttk.LabelFrame(control, text="Розмір матриці")
        size_frame.pack(fill=tk.X, pady=4)
        ttk.Label(size_frame, text="Рядки:").grid(row=0, column=0)
        ttk.Entry(size_frame, textvariable=self.rows, width=4).grid(row=0, column=1)
        ttk.Label(size_frame, text="Стовбці:").grid(row=0, column=2)
        ttk.Entry(size_frame, textvariable=self.cols, width=4).grid(row=0, column=3)
        ttk.Button(size_frame, text="Створити", command=self.reset_grid).grid(row=0, column=4, padx=6)

        op_frame = ttk.LabelFrame(control, text="Оператор переходу")
        op_frame.pack(fill=tk.X, pady=4)
        ttk.Radiobutton(op_frame, text="4-напрямки", variable=self.operator_type, value="4").pack(anchor=tk.W)
        ttk.Radiobutton(op_frame, text="4-діагоналі ", variable=self.operator_type, value="diag").pack(anchor=tk.W)
        ttk.Radiobutton(op_frame, text="8-напрямків ", variable=self.operator_type, value="8").pack(anchor=tk.W)

        act_frame = ttk.Frame(control)
        act_frame.pack(fill=tk.X, pady=6)
        ttk.Button(act_frame, text="Випадковий лабіринт", command=self.random_fill).pack(fill=tk.X)
        ttk.Button(act_frame, text="Очистити", command=self.clear_grid).pack(fill=tk.X, pady=3)
        ttk.Button(act_frame, text="Встановити Start", command=lambda: self.set_mode("start")).pack(fill=tk.X)
        ttk.Button(act_frame, text="Встановити Goal", command=lambda: self.set_mode("goal")).pack(fill=tk.X, pady=3)
        ttk.Button(act_frame, text="Пуск пошуку", command=self.start_search).pack(fill=tk.X, pady=6)

        ttk.Label(control, text="Анімація:").pack()
        ttk.Entry(control, textvariable=self.animation_speed, width=6).pack()

        info_frame = ttk.LabelFrame(control, text="Результат")
        info_frame.pack(fill=tk.BOTH, expand=True, pady=6)
        self.result_text = tk.Text(info_frame, width=34, height=12)
        self.result_text.pack(fill=tk.BOTH, expand=True)

        canvas_frame = ttk.Frame(self.root)
        canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(canvas_frame, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self.canvas_click)
        self.mode = None

    def reset_grid(self):
        r, c = self.rows.get(), self.cols.get()
        self.grid = [[0]*c for _ in range(r)]
        self.start = None
        self.goal = None
        self.draw_grid()
        self.result_text.delete(1.0, tk.END)

    def clear_grid(self):
        r,c = self.rows.get(), self.cols.get()
        self.grid = [[0]*c for _ in range(r)]
        self.draw_grid()

    def random_fill(self):
        r,c = self.rows.get(), self.cols.get()
        for i in range(r):
            for j in range(c):
                self.grid[i][j] = 0 if random.random() > 0.25 else -1
        if self.start: self.grid[self.start[0]][self.start[1]] = 0
        if self.goal: self.grid[self.goal[0]][self.goal[1]] = 0
        self.draw_grid()

    def set_mode(self, m):
        self.mode = m
        messagebox.showinfo('Режим', f'Клікніть на клітинку для встановлення {m.upper()}')

    def canvas_click(self, event):
        w = self.canvas.winfo_width(); h = self.canvas.winfo_height()
        r,c = self.rows.get(), self.cols.get()
        cell_w = w/c; cell_h = h/r
        j = int(event.x//cell_w); i = int(event.y//cell_h)
        if not (0<=i<r and 0<=j<c): return
        if self.mode == "start":
            self.start = (i,j); self.grid[i][j]=0; self.mode=None
        elif self.mode == "goal":
            self.goal = (i,j); self.grid[i][j]=0; self.mode=None
        else:
            self.grid[i][j] = 0 if self.grid[i][j]==-1 else -1
        self.draw_grid()

    def draw_grid(self, visited1=None, visited2=None, frontier1=None, frontier2=None, path=None):
        self.canvas.delete("all")
        r,c = self.rows.get(), self.cols.get()
        w,h = self.canvas.winfo_width(), self.canvas.winfo_height()
        cw,ch = w/c, h/r
        for i in range(r):
            for j in range(c):
                x1,y1,x2,y2 = j*cw, i*ch, (j+1)*cw, (i+1)*ch
                val = self.grid[i][j]
                color = COLOR_OBS if val==-1 else COLOR_FREE
                if visited1 and (i,j) in visited1: color = COLOR_VISITED1
                if visited2 and (i,j) in visited2: color = COLOR_VISITED2
                if frontier1 and (i,j) in frontier1: color = COLOR_FRONTIER1
                if frontier2 and (i,j) in frontier2: color = COLOR_FRONTIER2
                if path and (i,j) in path: color = COLOR_PATH
                if self.start==(i,j): color = COLOR_START
                if self.goal==(i,j): color = COLOR_GOAL
                self.canvas.create_rectangle(x1,y1,x2,y2,fill=color,outline=GRID_LINE)

    def start_search(self):
        if not self.start or not self.goal:
            messagebox.showwarning("Помилка","Встановіть Start і Goal")
            return
        moves = self.get_moves()
        path, visited1, visited2, cycles, elapsed = self.bi_bfs(self.start, self.goal, moves, visualize=True)
        self.show_results(path, visited1, visited2, cycles, elapsed)

    def get_moves(self):
        op = self.operator_type.get()
        if op=="4": return [(-1,0),(1,0),(0,-1),(0,1)]
        if op=="diag": return [(-1,-1),(-1,1),(1,-1),(1,1)]
        return [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]

    def bi_bfs(self, start, goal, moves, visualize=False):
        r,c = self.rows.get(), self.cols.get()
        q1,q2 = deque([start]), deque([goal])
        p1,p2 = {start:None},{goal:None}
        v1,v2 = {start},{goal}
        cycles=0
        start_time=time.perf_counter()
        steps=[]
        if visualize: steps.append((set(v1),set(v2),set(q1),set(q2),None))
        meet=None
        while q1 and q2:
            cycles+=1
            for _ in range(len(q1)):
                ci,cj=q1.popleft()
                for di,dj in moves:
                    ni,nj=ci+di,cj+dj
                    if 0<=ni<r and 0<=nj<c and self.grid[ni][nj]!=-1:
                        if (ni,nj) not in v1:
                            v1.add((ni,nj)); p1[(ni,nj)]=(ci,cj); q1.append((ni,nj))
                            if (ni,nj) in v2: meet=(ni,nj); break
                if meet: break
            if meet: break
            for _ in range(len(q2)):
                ci,cj=q2.popleft()
                for di,dj in moves:
                    ni,nj=ci+di,cj+dj
                    if 0<=ni<r and 0<=nj<c and self.grid[ni][nj]!=-1:
                        if (ni,nj) not in v2:
                            v2.add((ni,nj)); p2[(ni,nj)]=(ci,cj); q2.append((ni,nj))
                            if (ni,nj) in v1: meet=(ni,nj); break
                if meet: break
            if meet: break
            if visualize: steps.append((set(v1),set(v2),set(q1),set(q2),None))
        elapsed=time.perf_counter()-start_time
        path=[]
        if meet:
            # reconstruct
            cur=meet
            left=[]
            while cur: left.append(cur); cur=p1[cur]
            left.reverse()
            right=[]
            cur=p2[meet]
            while cur: right.append(cur); cur=p2[cur]
            path=left+right
        if visualize: self.play_steps(steps,path)
        return path,v1,v2,cycles,elapsed

    def play_steps(self, steps, path):
        idx=0; total=len(steps); speed=self.animation_speed.get()
        def step():
            nonlocal idx
            if idx<total:
                v1,v2,f1,f2,_=steps[idx]
                self.draw_grid(v1,v2,f1,f2,None)
                idx+=1
                self.root.after(int(speed*1000),step)
            else:
                self.draw_grid(None,None,None,None,set(path))
        step()

    def show_results(self, path, v1, v2, cycles, elapsed):
        self.result_text.delete(1.0,tk.END)
        if path:
            self.result_text.insert(tk.END,f"Шлях знайдено: довжина={len(path)-1}\n")
            self.result_text.insert(tk.END,"Координати:\n")
            for p in path: self.result_text.insert(tk.END,f"{p}\n")
        else:
            self.result_text.insert(tk.END,"Шлях не знайдено\n")
        self.result_text.insert(tk.END,f"Відвідано зі старту: {len(v1)}\n")
        self.result_text.insert(tk.END,f"Відвідано з цілі: {len(v2)}\n")
        self.result_text.insert(tk.END,f"Циклів: {cycles}\n")
        self.result_text.insert(tk.END,f"Час: {elapsed:.6f} сек\n")

if __name__=="__main__":
    root=tk.Tk()
    app=BiWaveApp(root)
    root.geometry("1000x700")
    root.mainloop()
