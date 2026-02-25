import customtkinter as ctk
import math

class NeumorphicDial(ctk.CTkFrame):
    """A rotary dial/knob with neumorphic design"""

    def __init__(self, master, size=200, min_val=0, max_val=100,
                 value=0, on_change=None, label="Volume",
                 accent_color="#6c5ce7", **kwargs):

        super().__init__(master,
                         width=size+40,
                         height=size+80,
                         fg_color="transparent",
                         **kwargs)

        self.size = size
        self.min_val = min_val
        self.max_val = max_val
        self._value = value
        self.on_change = on_change
        self.accent = accent_color
        self.dragging = False
        self.label_text = label

        self.bg = "#2d2d3f"
        self.light_shadow = "#3d3d55"
        self.dark_shadow = "#1d1d2a"

        # Create Canvas
        self.canvas = ctk.CTkCanvas(
            self,
            width=size+40,
            height=size+80,
            bg=self.bg,
            highlightthickness=0
        )
        self.canvas.pack()

        # Mouse bindings
        self.canvas.bind("<Button-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

        self._render()

    # 🔥 RENAMED FROM _draw() TO _render()
    def _render(self):
        self.canvas.delete("all")

        cx = (self.size + 40) // 2
        cy = (self.size + 40) // 2
        r = self.size // 2 - 10

        # Outer shadow
        self.canvas.create_oval(cx-r+3, cy-r+3, cx+r+5, cy+r+5,
                                fill=self.dark_shadow, outline="")

        # Outer highlight
        self.canvas.create_oval(cx-r-3, cy-r-3, cx+r-1, cy+r-1,
                                fill=self.light_shadow, outline="")

        # Main circle
        self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r,
                                fill=self.bg, outline="")

        # Inner groove
        ir = r - 15
        self.canvas.create_oval(cx-ir-2, cy-ir-2, cx+ir+2, cy+ir+2,
                                fill=self.dark_shadow, outline="")
        self.canvas.create_oval(cx-ir, cy-ir, cx+ir, cy+ir,
                                fill="#252538", outline="")

        # Background arc
        self._draw_arc(cx, cy, ir-8, 135, -270, width=6, color="#1a1a2e")

        # Progress arc
        progress = (self._value - self.min_val) / (self.max_val - self.min_val)
        sweep = -progress * 270
        self._draw_arc(cx, cy, ir-8, 135, sweep, width=6, color=self.accent)

        # Tick marks
        for i in range(28):
            angle_deg = 135 - i * (270 / 27)
            angle = math.radians(angle_deg)

            x1 = cx + (ir + 2) * math.cos(angle)
            y1 = cy - (ir + 2) * math.sin(angle)
            x2 = cx + (ir + 8) * math.cos(angle)
            y2 = cy - (ir + 8) * math.sin(angle)

            tick_progress = i / 27
            color = self.accent if tick_progress <= progress else "#444460"
            width = 2 if i % 3 == 0 else 1

            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width)

        # Indicator dot
        angle_deg = 135 - progress * 270
        angle = math.radians(angle_deg)

        dot_r = ir - 20
        dx = cx + dot_r * math.cos(angle)
        dy = cy - dot_r * math.sin(angle)

        self.canvas.create_oval(dx-5, dy-5, dx+5, dy+5,
                                fill=self.accent,
                                outline="white",
                                width=1)

        # Value text
        self.canvas.create_text(cx, cy,
                                text=str(int(self._value)),
                                fill="white",
                                font=("Helvetica", 24, "bold"))

        # Label
        self.canvas.create_text(cx, cy + r + 25,
                                text=self.label_text,
                                fill="#888899",
                                font=("Helvetica", 12))

    def _draw_arc(self, cx, cy, radius, start_angle, sweep, width=4, color="white"):
        segments = max(2, int(abs(sweep) / 2))

        for i in range(segments):
            a1 = math.radians(start_angle + (sweep * i / segments))
            a2 = math.radians(start_angle + (sweep * (i + 1) / segments))

            x1 = cx + radius * math.cos(a1)
            y1 = cy - radius * math.sin(a1)
            x2 = cx + radius * math.cos(a2)
            y2 = cy - radius * math.sin(a2)

            self.canvas.create_line(x1, y1, x2, y2,
                                    fill=color,
                                    width=width,
                                    capstyle="round")

    def _on_press(self, event):
        self.dragging = True
        self._update_from_mouse(event)

    def _on_drag(self, event):
        if self.dragging:
            self._update_from_mouse(event)

    def _on_release(self, event):
        self.dragging = False

    def _update_from_mouse(self, event):
        cx = (self.size + 40) // 2
        cy = (self.size + 40) // 2

        dx = event.x - cx
        dy = -(event.y - cy)

        angle = math.degrees(math.atan2(dy, dx))
        if angle < 0:
            angle += 360

        # Clamp usable region
        if 135 <= angle <= 405:
            progress = (angle - 135) / 270
        else:
            return

        progress = max(0, min(1, progress))
        self._value = self.min_val + progress * (self.max_val - self.min_val)

        if self.on_change:
            self.on_change(self._value)

        self._render()

    def set_value(self, val):
        self._value = max(self.min_val, min(self.max_val, val))
        self._render()

    def get_value(self):
        return self._value


if __name__ == "__main__":
    app = ctk.CTk()
    app.title("Neumorphic Dial")
    app.geometry("500x350")
    app.configure(fg_color="#2d2d3f")

    frame = ctk.CTkFrame(app, fg_color="transparent")
    frame.pack(expand=True)

    dial1 = NeumorphicDial(frame, size=180, label="Volume",
                           accent_color="#6c5ce7", value=35)
    dial1.pack(side="left", padx=20)

    dial2 = NeumorphicDial(frame, size=180, label="Bass",
                           accent_color="#e17055", value=70)
    dial2.pack(side="left", padx=20)

    app.mainloop()