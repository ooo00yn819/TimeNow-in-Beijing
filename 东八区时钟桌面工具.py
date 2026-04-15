import os
import tkinter as tk
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageTk
from tkinter import filedialog
import sys

# ================= 参数区 =================
WINDOW_WIDTH = 240
WINDOW_HEIGHT = 240


# ================= 背景目录自动加载 =================
def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return relative_path

BG_DIR = resource_path("backgroundpic")

BG_LIST = sorted([
    os.path.join(BG_DIR, f)
    for f in os.listdir(BG_DIR)
    if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
])

# 默认背景（避免空列表报错）
BG_PATH = BG_LIST[0] if BG_LIST else None

BG_OPACITY = 0.4

WEEK_MAP = {
    0: "周一",
    1: "周二",
    2: "周三",
    3: "周四",
    4: "周五",
    5: "周六",
    6: "周日",
}

# ================= 背景处理 =================
def load_bg(opacity=0.6):
    if not BG_PATH:
        img = Image.new("RGBA", (WINDOW_WIDTH, WINDOW_HEIGHT), (30, 30, 30, 255))
    else:
        img = Image.open(BG_PATH).convert("RGBA")

    alpha = img.split()[3]
    alpha = alpha.point(lambda p: int(p * opacity))
    img.putalpha(alpha)

    img = img.resize((WINDOW_WIDTH, WINDOW_HEIGHT))
    return ImageTk.PhotoImage(img)

# ================= 创建文字（阴影） =================
def create_text_with_shadow(x, y, text, font, fill):
    canvas.create_text(x+1, y+1, text=text, font=font, fill="#000000")
    return canvas.create_text(x, y, text=text, font=font, fill=fill)

# ================= 更新时间 =================
def update_time():
    now = datetime.now()
    bj = now.astimezone(ZoneInfo("Asia/Shanghai"))

    year = bj.year
    month = bj.month
    day = bj.day
    weekday = WEEK_MAP[bj.weekday()]
    time_str = bj.strftime("%H:%M:%S")

    canvas.itemconfig(text1, text=f"北京时间 · {year}年 {weekday}")
    canvas.itemconfig(text2, text=f"{month}月{day}日")
    canvas.itemconfig(text3, text=time_str)

    root.after(1000, update_time)

# ================= 窗口拖动 =================
def start_move(event):
    root.x = event.x
    root.y = event.y

def on_move(event):
    x = event.x_root - root.x
    y = event.y_root - root.y
    root.geometry(f"+{x}+{y}")

# ================= 背景透明度调节 =================
def change_opacity(event):
    global BG_OPACITY, bg_photo

    if event.delta > 0:
        BG_OPACITY = min(1.0, BG_OPACITY + 0.05)
    else:
        BG_OPACITY = max(0.2, BG_OPACITY - 0.05)

    bg_photo = load_bg(BG_OPACITY)
    canvas.itemconfig(bg_img, image=bg_photo)

# ================= 选择背景图片 =================
def choose_bg(event=None):
    global BG_PATH, bg_photo

    file_path = filedialog.askopenfilename(
        title="选择背景图片",
        filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp")]
    )

    if not file_path:
        return

    BG_PATH = file_path
    bg_photo = load_bg(BG_OPACITY)
    canvas.itemconfig(bg_img, image=bg_photo)

# ================= 通过编号切换背景 =================
def set_bg(index):
    global BG_PATH, bg_photo

    if index < 1 or index > len(BG_LIST):
        return

    BG_PATH = BG_LIST[index - 1]
    bg_photo = load_bg(BG_OPACITY)
    canvas.itemconfig(bg_img, image=bg_photo)

# ================= 主窗口 =================
root = tk.Tk()
root.overrideredirect(True)
root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

# 背景
canvas = tk.Canvas(root, width=WINDOW_WIDTH, height=WINDOW_HEIGHT, highlightthickness=0)
canvas.pack()

bg_photo = load_bg(BG_OPACITY)
bg_img = canvas.create_image(0, 0, image=bg_photo, anchor="nw")

# ================= 文字布局 =================
text1 = create_text_with_shadow(WINDOW_WIDTH//2, 75, "", ("SF Pro Display", 18), "#ffffff")
text2 = create_text_with_shadow(WINDOW_WIDTH//2, 115, "", ("SF Pro Display", 16), "#ffffff")
text3 = create_text_with_shadow(WINDOW_WIDTH//2, 175, "", ("SF Pro Display", 54, "bold"), "#ffffff")

# ================= 关闭按钮 =================
def close_app(event):
    root.destroy()

btn = canvas.create_oval(10, 10, 22, 22, fill="#ff5f57", outline="")
canvas.tag_bind(btn, "<Button-1>", close_app)


menu = tk.Menu(root, tearoff=0)

for i in range(len(BG_LIST)):
    menu.add_command(label=str(i + 1), command=lambda i=i: set_bg(i + 1))

# ================= 蓝色背景按钮（与红色按钮同风格） =================
def open_bg_menu(event):
    menu.tk_popup(event.x_root, event.y_root)

# 蓝色圆点按钮（与关闭按钮一致风格）
bg_btn = canvas.create_oval(0, 0, 0, 0)  # placeholder

# 重新定位成右上角与红点对齐
bg_btn = canvas.create_oval(
    WINDOW_WIDTH - 22,
    10,
    WINDOW_WIDTH - 10,
    22,
    fill="#0a84ff",
    outline=""
)

canvas.tag_bind(bg_btn, "<Button-1>", open_bg_menu)

# ================= 事件绑定 =================
canvas.bind("<Button-1>", start_move)
canvas.bind("<B1-Motion>", on_move)
canvas.bind("<MouseWheel>", change_opacity)
canvas.bind("<Button-3>", choose_bg)

# ================= 启动 =================
update_time()
root.mainloop()