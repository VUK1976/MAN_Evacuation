"""Навчальна модель для МАН, 8 клас.
Тема: «МОДЕЛЮВАННЯ ПРОГРАМНОЇ СИСТЕМИ ДЛЯ МОНІТОРИНГУ ПОШКОДЖЕННЯ СПОРУД ТА ВІЗУАЛІЗАЦІЇ ОПТИМАЛЬНИХ ШЛЯХІВ ЕВАКУАЦІЇ ПРИ НАДЗВИЧАЙНИХ СИТУАЦІЯХ».

"""
import math
import random
import tkinter as tk
from tkinter import ttk

POINTS = {
    "Кімната 101": (160, 60), "Кімната 102": (390, 60),
    "Кімната 103": (620, 60), "Кімната 104": (850, 60),
    "Кімната 105": (160, 520), "Кімната 106": (390, 520),
    "Кімната 107": (620, 520), "Кімната 108": (850, 520),
    "Коридор А": (160, 190), "Коридор Б": (390, 190),
    "Коридор В": (620, 190), "Коридор Г": (850, 190),
    "Коридор Д": (160, 300), "Коридор Е": (390, 300),
    "Коридор Ж": (620, 300), "Коридор З": (850, 300),
    "Коридор И": (160, 410), "Коридор К": (390, 410),
    "Коридор Л": (620, 410), "Коридор М": (850, 410),
    "Вихід 1": (45, 190), "Вихід 2": (955, 410),
}

EXITS = ("Вихід 1", "Вихід 2")

PASSAGES = [
    ("Кімната 101", "Коридор А", 7), ("Кімната 102", "Коридор Б", 6),
    ("Кімната 103", "Коридор В", 7), ("Кімната 104", "Коридор Г", 7),
    ("Кімната 105", "Коридор И", 6), ("Кімната 106", "Коридор К", 8),
    ("Кімната 107", "Коридор Л", 6), ("Кімната 108", "Коридор М", 5),
    ("Вихід 1", "Коридор А", 7), ("Коридор М", "Вихід 2", 6),
    ("Коридор А", "Коридор Б", 10), ("Коридор Б", "Коридор В", 10),
    ("Коридор В", "Коридор Г", 11),
    ("Коридор Д", "Коридор Е", 10), 
    ("Коридор Ж", "Коридор З", 10),
    ("Коридор И", "Коридор К", 14), ("Коридор К", "Коридор Л", 12),
    ("Коридор Л", "Коридор М", 8),
    ("Коридор А", "Коридор Д", 3), ("Коридор Б", "Коридор Е", 4),
    ("Коридор В", "Коридор Ж", 5), 
    ("Коридор Д", "Коридор И", 4), ("Коридор Е", "Коридор К", 4),
    ("Коридор Ж", "Коридор Л", 4), ("Коридор З", "Коридор М", 7),
]

SENSORS = {
    "Тензодатчик": {"unit": "кН", "min": 0, "max": 120, "limit": 80, "resolution": 1},
    "Акселерометр": {"unit": "м/с²", "min": 0, "max": 4, "limit": 2.5, "resolution": 0.1},
    "Газовий аналізатор CO": {"unit": "ppm", "min": 0, "max": 100, "limit": 50, "resolution": 1},
    "Термометр": {"unit": "°C", "min": 0, "max": 90, "limit": 50, "resolution": 1},
}

ox = 70
oy = 35

def passage_key(a, b):
    return tuple(sorted((a, b)))

def build_graph():
    graph = {name: [] for name in POINTS}
    for a, b, length in PASSAGES:
        graph[a].append((b, length))
        graph[b].append((a, length))
    return graph

def dijkstra(graph, start, exits, blocked):
    distances = {name: math.inf for name in graph}
    previous = {name: None for name in graph}
    visited = set()
    distances[start] = 0
    while len(visited) < len(graph):
        current = None
        for name in graph:
            if name not in visited and (current is None or distances[name] < distances[current]):
                current = name
        if current is None or distances[current] == math.inf:
            break
        visited.add(current)
        if current in exits:
            route = []
            while current is not None:
                route.append(current)
                current = previous[current]
            route.reverse()
            return route, distances[route[-1]]
        for neighbor, length in graph[current]:
            if passage_key(current, neighbor) in blocked or neighbor in visited:
                continue
            new_distance = distances[current] + length
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current
    return [], math.inf

def initialize(root):
    global canvas, graph, loading_sliders, route, route_text, selected_label, selected_passage, sensor_blocked, sensor_status, sensor_values, slider_vars, start, status, value_labels, status_label
    graph = build_graph()
    sensor_blocked = set()
    sensor_values = {}
    selected_passage = passage_key("Коридор А", "Коридор Б")
    route = []
    start = tk.StringVar(value="Кімната 101")
    status = tk.StringVar()
    route_text = tk.StringVar()
    selected_label = tk.StringVar(value="Коридор А — Коридор Б")
    sensor_status = tk.StringVar()
    status_fg = tk.StringVar()
    loading_sliders = False
    slider_vars = {}
    value_labels = {}
    
    for a, b, length in PASSAGES:
        key = passage_key(a, b)
        sensor_values[key] = {}
            
    root.title("МАН — моделювання маршрутів евакуації")
    root.geometry("1550x820")
    root.state("zoomed")
    main = ttk.Frame(root, padding=10)
    main.pack(fill="both", expand=True)

    ttk.Label(main, text="Моделювання маршрутів евакуації",
              font=("Arial", 16, "bold")).pack(anchor="w")

    body = ttk.Frame(main)
    body.pack(fill="both", expand=True)
    plan_frame = ttk.Frame(body)
    plan_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

    canvas = tk.Canvas(plan_frame, width=800, height=500, bg="#f8fafc",
                            highlightthickness=1, highlightbackground="#cbd5e1")
    canvas.pack(fill="both", expand=True)
    canvas.bind("<Button-1>", on_click)
    canvas.bind("<Configure>", lambda event: draw_plan())

    ttk.Label(plan_frame, text="Синій — оптимальний маршрут  |  Червоний пунктир — заблоковано  |  Зелений — вихід",
              wraplength=800).pack(anchor="w", pady=(6, 2))
    status_fg.set("black")
    status_label = ttk.Label(plan_frame, textvariable=status, font=("Arial", 11, "bold"))
    status_label.pack(anchor="w", pady=(5, 2))
    ttk.Label(plan_frame, textvariable=route_text, wraplength=800).pack(anchor="w")

    side = ttk.LabelFrame(body, text="Датчики вибраного проходу", padding=2, width=350)
    side.pack(side="right", fill="y")
    side.pack_propagate(False)
    ttk.Label(side, text="Активний прохід", font=("Arial", 10, "bold")).pack(anchor="w")
    ttk.Label(side, textvariable=selected_label, foreground="#1d4ed8",
              wraplength=330, font=("Arial", 12, "bold")).pack(anchor="w", pady=(2, 8))
    
    for name, info in SENSORS.items():
        box = ttk.LabelFrame(side, text=name, padding=7)
        box.pack(fill="x", pady=4)
        ttk.Label(box, text=f"Граничне значення: {info['limit']:g} {info['unit']}").pack(anchor="w")
        var = tk.DoubleVar()
        slider_vars[name] = var
        value_label = ttk.Label(box, text="")
        value_label.pack(anchor="w")
        value_labels[name] = value_label
        slider = ttk.Scale(box, from_=info["min"], to=info["max"], variable=var,
                           command=lambda slider_value, sensor=name: on_slider(sensor, slider_value))
        slider.pack(fill="x", pady=(3, 0))
        ends = ttk.Frame(box)
        ends.pack(fill="x")
        ttk.Label(ends, text=f"{info['min']:g}").pack(side="left")
        ttk.Label(ends, text=f"{info['max']:g} {info['unit']}").pack(side="right")

    ttk.Button(side, text="Згенерувати випадкові значення",
               command=randomize_sensors).pack(fill="x", pady=(9, 4))
    ttk.Button(side, text="Скинути блокування", command=reset_blocks).pack(fill="x", pady=1)
    ttk.Label(side, textvariable=sensor_status, wraplength=330,
              font=("Arial", 10, "bold")).pack(anchor="w", pady=(8, 4))

    reset_blocks()


def route_blocked():
    return sensor_blocked 


def load_selected_values():
    global loading_sliders  
    values = sensor_values[selected_passage]
    loading_sliders = True
    for name, info in SENSORS.items():
        slider_vars[name].set(values[name])
        update_value_label(name, values[name])
    loading_sliders = False
    update_sensor_state()


def update_value_label(name, value):
    info = SENSORS[name]
    shown = round(float(value), 1 if info["resolution"] < 1 else 0)
    state = "НЕБЕЗПЕКА" if shown >= info["limit"] else "у нормі"
    value_labels[name].configure(text=f"Поточне значення: {shown:g} {info['unit']} — {state}")

def on_slider(sensor, raw_value):
    if loading_sliders:
        return
    info = SENSORS[sensor]
    value = float(raw_value)

    if info["resolution"] >= 1:
        value = round(value)
    else:
        value = round(value, 1)
    sensor_values[selected_passage][sensor] = value
    slider_vars[sensor].set(value)
    update_value_label(sensor, value)
    update_sensor_state()
    find_route()


def update_sensor_state():
    values = sensor_values[selected_passage]

    dangerous = [name for name, info in SENSORS.items() if values[name] >= info["limit"]] 
    if dangerous:
        sensor_blocked.add(selected_passage)
        sensor_status.set("НЕБЕЗПЕКА: прохід заблоковано.\nПричина: " + ", ".join(dangerous))
    else:
        sensor_blocked.discard(selected_passage)
        sensor_status.set("Усі показники нижче граничних значень. Датчикового блокування немає.")
    draw_plan()

def randomize_sensors():
    values = sensor_values[selected_passage]
    for name, info in SENSORS.items():
        value = random.uniform(info["min"], info["max"])
        if info["resolution"] >= 1:
            value = round(value)
        else:
            value = round(value, 1)
        values[name] = value
    load_selected_values()
    find_route()


def reset_blocks():
    """Повне скидання: знімає всі блокування та встановлює безпечні значення всюди."""
    global loading_sliders
    sensor_blocked.clear()

    for key, values in sensor_values.items():
        for name, info in SENSORS.items():
            safe_value = info["limit"] - info["resolution"]
            safe_value = max(info["min"], safe_value)
            if info["resolution"] >= 1:
                safe_value = round(safe_value)
            else:
                safe_value = round(safe_value, 1)
            values[name] = safe_value

    loading_sliders = True
    for name in SENSORS:
        slider_vars[name].set(sensor_values[selected_passage][name])
        update_value_label(name, sensor_values[selected_passage][name])
    loading_sliders = False
    sensor_status.set("Скинуто: усі проходи розблоковано, усі датчики встановлено нижче порогів.")
    find_route()


def find_route():
    global route
    route, distance = dijkstra(graph, start.get(), EXITS, route_blocked())
    if route:
        status.set(f"Вихід: {route[-1]} | Довжина маршруту: {distance:g} м")
        status_label.configure(foreground="black")
        route_text.set(" → ".join(route))
    else:
        status.set("Доступного маршруту до жодного виходу немає.")
        status_label.configure(foreground="red")
        route_text.set("")
    draw_plan()

def draw_plan():
    c = canvas
    c.delete("all")
    def xy(x, y):
        return ox + x, oy + y
    
    def rect(x1, y1, x2, y2, fill="", outline="black", width=1):
        ax, ay = xy(x1, y1)
        bx, by = xy(x2, y2)

        c.create_rectangle(
            ax, ay, bx, by,
            fill=fill,
            outline=outline,
            width=width
        )
        
    rect(2, 12, 998, 570, outline="#94a3b8", width=2) 
    
    route_edges = {passage_key(a, b) for a, b in zip(route, route[1:])}
    
    for a, b, length in PASSAGES:
        x1, y1 = xy(POINTS[a][0], POINTS[a][1]) 
        x2, y2 = xy(POINTS[b][0], POINTS[b][1]) 
        c.create_rectangle(x1 - 13, y1 - 13, x2 + 13, y2 + 13, fill="#e2e8f0", outline="")
    
    for name, (x, y) in POINTS.items():
        if name.startswith("Кімната"):
            rect(x - 76, y - 36, x + 76, y + 36,
                 fill="#ffffff", outline="#94a3b8", width=2)
    
    # коридори
    for a, b, length in PASSAGES:
        x1, y1 = xy(*POINTS[a])
        x2, y2 = xy(*POINTS[b])
        key = passage_key(a, b)
        color, width, dash = "#64748b", 4, ()

        if key in route_blocked():
            color, width, dash = "#dc2626", 5, (8, 5) 
        elif key in route_edges:
            color, width = "#2563eb", 7 
        if key == selected_passage:
            c.create_line(x1, y1, x2, y2, fill="#f59e0b", width=11) 


        c.create_line(x1, y1, x2, y2, fill=color, width=width, dash=dash) 
        
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        c.create_rectangle(mx - 13, my - 9, mx + 13, my + 9,
                           fill="#f8fafc", outline="") 
        c.create_text(mx, my, text=str(length), fill=color, font=("Arial", 9, "bold"))

    
    for name, (x, y) in POINTS.items():
        px, py = xy(x, y)
        color = "#86efac" if name in EXITS else "#ffffff"
        if name == start.get():
            color = "#fdba74"
            
        r = 10

        c.create_oval(px - r, py - r, px + r, py + r,
                     fill=color, outline="#334155", width=2)
        label_y = py - 23
        
        if name.startswith("Кімната") and y > 300:
            label_y = py + 23 
        c.create_text(px, label_y, text=name, font=("Arial", 9, "bold"))


def on_click(event):
    global selected_passage
    mx, my = (event.x - ox) , (event.y - oy)
    
    for name, (x, y) in POINTS.items():
        if math.hypot(mx - x, my - y) <= 16:
            start.set(name)
            find_route()
            return
            
    nearest = None
    best_distance = 14
    
    for a, b, _ in PASSAGES:
        x1, y1 = POINTS[a]
        x2, y2 = POINTS[b]
        dx, dy = x2 - x1, y2 - y1
        t = ((mx - x1) * dx + (my - y1) * dy) / (dx * dx + dy * dy) 
        t = max(0, min(1, t))
        dist = math.hypot(mx - (x1 + t * dx), my - (y1 + t * dy)) 
        if dist < best_distance:
            best_distance = dist
            nearest = passage_key(a, b)
    if nearest is not None:
        selected_passage = nearest
        a, b = nearest
        selected_label.set(f"{a} — {b}")
        load_selected_values()
        find_route()

root = tk.Tk()
initialize(root)
root.mainloop()
