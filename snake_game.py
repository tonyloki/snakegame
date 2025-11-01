import turtle
import random
import math
import time
WIDTH, HEIGHT = 800, 700
PLAY_W, PLAY_H = 700, 660  
FPS = 60
STEP = 4  
SEG_SPACING = 18  
MAX_PARTICLES = 80

THEMES = {
    "classic": {"head": "lime", "body_start": "#5cb85c", "body_end": "#2f8f2f", "food": "red", "bg": "black"},
    "neon":    {"head": "#00ff00", "body_start": "#8cff8c", "body_end": "#00cc66", "food": "#ff00ff", "bg": "#050505"},
    "ocean":   {"head": "#00ffff", "body_start": "#66d9ff", "body_end": "#006b8f", "food": "#ff6666", "bg": "#001122"},
    "fire":    {"head": "#ff3300", "body_start": "#ff9966", "body_end": "#ff3300", "food": "#ffff66", "bg": "#220000"},
}
current_theme = "classic"

window = turtle.Screen()
window.setup(WIDTH, HEIGHT)
window.title("Modern Smooth Snake — Turtle")
window.bgcolor(THEMES[current_theme]["bg"])
window.tracer(0)
def draw_background():
    bg = turtle.Turtle(visible=False)
    bg.speed(0)
    bg.penup()
    top = HEIGHT // 2
    stripes = 6
    stripe_h = HEIGHT // stripes
    colors = ["#050505", "#0a0a0a", "#050505", "#0a0a0a", "#050505", THEMES[current_theme]["bg"]] 
    bg.goto(-WIDTH//2, top)
    for c in colors:
        bg.color(c)
        bg.begin_fill()
        for _ in range(2):
            bg.forward(WIDTH)
            bg.right(90)
            bg.forward(stripe_h)
            bg.right(90)
        bg.end_fill()
        bg.sety(bg.ycor() - stripe_h)

draw_background()

border = turtle.Turtle(visible=False)
border.penup()
border.goto(-PLAY_W//2, -PLAY_H//2)
border.pendown()
border.pensize(3)
border.color("white")
for _ in range(2):
    border.forward(PLAY_W)
    border.left(90)
    border.forward(PLAY_H)
    border.left(90)

head = turtle.Turtle()
head.shape("square")
head.shapesize(1.4, 1.4)
head.penup()
head.speed(0)
head.color(THEMES[current_theme]["head"])
head.goto(0, 0)
head.heading_angle = 0
head.target_angle = 0
head.vel = STEP
head.direction = "stop"

food = turtle.Turtle()
food.shape("circle")
food.shapesize(0.9, 0.9)
food.penup()
food.speed(0)
food.color(THEMES[current_theme]["food"])

special = turtle.Turtle(visible=False)
special.shape("triangle")
special.penup()
special.speed(0)
special.color("gold")
special_active = False
special_spawn_time = 0

score = 0
high_score = 0
segments_count = 0

score_display = turtle.Turtle(visible=False)
score_display.penup()
score_display.hideturtle()
score_display.goto(0, HEIGHT//2 - 60)

status_display = turtle.Turtle(visible=False)
status_display.penup()
status_display.hideturtle()
status_display.goto(0, -HEIGHT//2 + 20)

particles = []

class Particle:
    def __init__(self, x, y, dx, dy, life, size=4):
        self.t = turtle.Turtle(visible=False)
        self.t.penup()
        self.t.shape("circle")
        self.t.shapesize(size/10, size/10)
        self.t.goto(x, y)
        self.t.showturtle()
        self.dx = dx
        self.dy = dy
        self.life = life
        self.max_life = life

    def step(self):
        self.t.goto(self.t.xcor() + self.dx, self.t.ycor() + self.dy)
        self.life -= 1
        alpha = max(0, self.life / self.max_life)
        gray = int(255 * alpha)
        hexc = f"#{gray:02x}{gray:02x}{gray:02x}"
        try:
            self.t.color(hexc)
        except turtle.TurtleGraphicsError:
            pass

    def destroy(self):
        try:
            self.t.hideturtle()
            self.t.clear()
        except:
            pass

def spawn_particles(x, y, color="white", count=12, spread=3, life=18):
    if len(particles) >= MAX_PARTICLES:
        return
    for _ in range(count):
        angle = random.uniform(0, 2*math.pi)
        speed = random.uniform(0.8, spread)
        dx = math.cos(angle) * speed
        dy = math.sin(angle) * speed
        p = Particle(x, y, dx, dy, life, size=random.randint(3,7))
        p.t.color(color)
        particles.append(p)

def update_particles():
    for p in particles[:]:
        p.step()
        if p.life <= 0:
            p.destroy()
            particles.remove(p)

segments = []
path = []  

def add_segment():
    s = turtle.Turtle()
    s.shape("square")
    s.penup()
    s.speed(0)
    s.goto(1000, 1000)
    segments.append(s)
    update_segment_colors()

def update_segment_colors():
    theme = THEMES[current_theme]
    start = theme["body_start"]
    end = theme["body_end"]
    def hex_to_rgb(h): return tuple(int(h[i:i+2], 16) for i in (1,3,5))
    def rgb_to_hex(r,g,b): return f"#{int(r):02x}{int(g):02x}{int(b):02x}"
    rs, gs, bs = hex_to_rgb(start)
    re, ge, be = hex_to_rgb(end)
    n = max(1, len(segments))
    for i,seg in enumerate(segments):
        t = i / n
        r = rs + (re - rs) * t
        g = gs + (ge - gs) * t
        b = bs + (be - bs) * t
        seg.color(rgb_to_hex(r,g,b))
def inside_play_area(x, y):
    half_w = PLAY_W//2 - 10
    half_h = PLAY_H//2 - 10
    return -half_w <= x <= half_w and -half_h <= y <= half_h

def place_food():
    half_w = PLAY_W//2 - 30
    half_h = PLAY_H//2 - 30
    while True:
        x = random.randint(-half_w, half_w)
        y = random.randint(-half_h, half_h)
        x = x - (x % SEG_SPACING)
        y = y - (y % SEG_SPACING)
        ok = True
        if head.distance(x,y) < 30:
            ok = False
        for s in segments:
            if s.distance(x,y) < 20:
                ok = False
                break
        if ok:
            food.goto(x, y)
            food.base_size = 0.9
            food.pulse = 0
            return

def place_special():
    global special_active, special_spawn_time
    if special_active:
        return
    if random.random() < 0.28: 
        half_w = PLAY_W//2 - 30
        half_h = PLAY_H//2 - 30
        while True:
            x = random.randint(-half_w, half_w)
            y = random.randint(-half_h, half_h)
            x = x - (x % SEG_SPACING)
            y = y - (y % SEG_SPACING)
            ok = True
            if head.distance(x,y) < 40: ok = False
            for s in segments:
                if s.distance(x,y) < 20: ok = False; break
            if ok:
                special.goto(x,y)
                special.showturtle()
                special_active = True
                special_spawn_time = time.time()
                return

def set_direction(dir_name):
    if game_state["paused"]:
        return
    if head.direction == "stop":
        head.direction = dir_name
        return
    opposites = {"up":"down","down":"up","left":"right","right":"left"}
    if dir_name == opposites.get(head.direction):
        return
    head.direction = dir_name

def up(): set_direction("up")
def down(): set_direction("down")
def left(): set_direction("left")
def right(): set_direction("right")

game_state = {
    "paused": False,
    "running": True,
    "delay": 1/ FPS,
    "last_special_check": time.time(),
    "food_anim_phase": 0.0,
}

def update_score_display():
    score_display.clear()
    score_display.color("white")
    score_display.write(f"Score: {score}    High Score: {high_score}    Length: {len(segments)+1}",
                         align="center", font=("Arial", 16, "bold"))

def update_status(msg="", color="yellow"):
    status_display.clear()
    status_display.color(color)
    status_display.write(msg, align="center", font=("Arial", 14, "normal"))

def toggle_pause():
    game_state["paused"] = not game_state["paused"]
    update_status("PAUSED - Press SPACE", "yellow" if game_state["paused"] else "white")

def reset_game():
    global score, high_score, segments, path, special_active
    update_status("GAME OVER — Restarting...", "red")
    spawn_particles(head.xcor(), head.ycor(), color="red", count=18)
    window.update()
    time.sleep(0.8)
    head.goto(0,0)
    head.direction = "stop"
    head.heading_angle = 0
    head.target_angle = 0
    for s in segments:
        s.goto(1000,1000)
    segments.clear()
    path.clear()
    place_food()
    special.goto(1000,1000)
    special.hideturtle()
    reset_values()
    update_score_display()
    update_status("")

def reset_values():
    global score, special_active
    score = 0
    special_active = False
place_food()

def step_world():
    global score, high_score, special_active, special_spawn_time, path

    if game_state["paused"]:
        window.ontimer(step_world, int(1000 * game_state["delay"]))
        return
    ang_map = {"up":90, "down":270, "left":180, "right":0}
    if head.direction in ang_map:
        head.target_angle = ang_map[head.direction]
        rad = math.radians(head.target_angle)
        nx = head.xcor() + math.cos(rad) * head.vel
        ny = head.ycor() + math.sin(rad) * head.vel
        head.goto(nx, ny)
    diff = (head.target_angle - head.heading_angle + 180) % 360 - 180
    head.heading_angle += diff * 0.25  
    try:
        head.setheading(head.heading_angle)
    except turtle.TurtleGraphicsError:
        pass
    path.insert(0, (head.xcor(), head.ycor()))
    max_path = (len(segments) + 5) * (SEG_SPACING // STEP) + 100 
    if len(path) > max_path:
        path = path[:max_path]
    for i, seg in enumerate(segments):
        idx = min(len(path)-1, (i+1) * SEG_SPACING // STEP)
        
        if idx >= 0 and idx < len(path):
            x, y = path[idx]
            seg.goto(x, y)
    food.pulse = getattr(food, "pulse", 0) + 0.12
    scale = 0.9 + 0.08 * math.sin(food.pulse)
    try:
        food.shapesize(scale, scale)
    except turtle.TurtleGraphicsError:
        pass
    if special_active:
        special.right(6)
        if time.time() - special_spawn_time > 10:
            special.hideturtle()
            special.goto(1000,1000)
            special_active = False
    if not inside_play_area(head.xcor(), head.ycor()):
        reset_game()
        window.ontimer(step_world, int(1000 * game_state["delay"]))
    if head.distance(food) < 18:
        spawn_particles(food.xcor(), food.ycor(), color=THEMES[current_theme]["food"], count=12)
        place_food()
        add_segment()
        head.vel = min(12, head.vel + 0.18)
        score += 10
        if score > high_score:
            high_score = score
        update_score_display()
    if special_active and head.distance(special) < 20:
        spawn_particles(special.xcor(), special.ycor(), color="gold", count=22)
        special.hideturtle()
        special.goto(1000,1000)
        for _ in range(3):
            add_segment()
        score += 50
        update_score_display()
        update_status("BONUS! +50 & +3 segments", "gold")
        window.ontimer(lambda: update_status(""), 2000)
        special_active = False
    for seg in segments[2:]:
        if seg.distance(head) < 14:
            reset_game()
            break
    if time.time() - game_state["last_special_check"] > 5:
        place_special()
        game_state["last_special_check"] = time.time()
    update_particles()

    window.update()
    window.ontimer(step_world, int(1000 * game_state["delay"]))
window.listen()
window.onkey(up, "Up")
window.onkey(down, "Down")
window.onkey(left, "Left")
window.onkey(right, "Right")
window.onkey(toggle_pause, "space")
window.onkey(lambda: change_theme("classic"), "1")
window.onkey(lambda: change_theme("neon"), "2")
window.onkey(lambda: change_theme("ocean"), "3")
window.onkey(lambda: change_theme("fire"), "4")

def change_theme(theme_name):
    global current_theme
    current_theme = theme_name
    th = THEMES[theme_name]
    head.color(th["head"])
    food.color(th["food"])
    window.bgcolor(th["bg"])
    update_segment_colors()
def init_game():
    update_score_display()
    update_status("Press arrow keys to start", "white")
    for _ in range(3):
        add_segment()
    place_food()
init_game()
step_world()
window.mainloop()