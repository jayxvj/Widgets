import customtkinter as ctk
import math


class MorphingToggle(ctk.CTkFrame):
    """Animated morphing toggle switch with smooth liquid transition"""

    def __init__(self, master, width=120, height=150, on_toggle=None,
                 on_color="#6c5ce7", off_color="#636e72",
                 label_on="ON", label_off="OFF", **kwargs):

        super().__init__(master,
                         width=width,
                         height=height+20,
                         fg_color="transparent",
                         **kwargs)

        self.w = width
        self.h = height
        self.on_toggle = on_toggle
        self.on_color = on_color
        self.off_color = off_color
        self.label_on = label_on
        self.label_off = label_off

        self._state = False
        self._animation_progress = 0.0
        self._target = 0.0
        self._animating = False

        self.canvas = ctk.CTkCanvas(
            self,
            width=width,
            height=height+20,
            highlightthickness=0,
            bg=self._get_parent_bg()
        )
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self._toggle)

        self._render()

    # =========================
    # Background match helper
    # =========================
    def _get_parent_bg(self):
        try:
            return self.master.cget("fg_color")
        except:
            return "#1a1a2e"

    # =========================
    # Toggle Logic
    # =========================
    def _toggle(self, event=None):
        self.set_state(not self._state)

    def set_state(self, state: bool):
        self._state = state
        self._target = 1.0 if state else 0.0

        if not self._animating:
            self._animating = True
            self._animate_step()

        if self.on_toggle:
            self.on_toggle(self._state)

    def get_state(self):
        return self._state

    # =========================
    # Animation
    # =========================
    def _animate_step(self):

        diff = self._target - self._animation_progress

        if abs(diff) < 0.01:
            self._animation_progress = self._target
            self._animating = False
            self._render()
            return

        # Smooth easing
        self._animation_progress += diff * 0.18

        self._render()
        self.after(16, self._animate_step)

    # =========================
    # Rendering
    # =========================
    def _render(self):

        self.canvas.delete("all")
        p = self._animation_progress

        cx_offset = 10
        cy = self.h // 2 + 10

        track_color = self._lerp_color(self.off_color, self.on_color, p)

        track_r = self.h * 0.4
        tx1 = cx_offset
        tx2 = self.w - cx_offset

        # Glow
        for i in range(3, 0, -1):
            glow = self._lerp_color("#000000", track_color, 0.2 * i)
            self.canvas.create_oval(
                tx1-i, cy-track_r-i,
                tx1+2*track_r+i, cy+track_r+i,
                fill=glow, outline=""
            )
            self.canvas.create_oval(
                tx2-2*track_r-i, cy-track_r-i,
                tx2+i, cy+track_r+i,
                fill=glow, outline=""
            )

        # Track
        self.canvas.create_oval(
            tx1, cy-track_r,
            tx1+2*track_r, cy+track_r,
            fill=track_color, outline=""
        )

        self.canvas.create_oval(
            tx2-2*track_r, cy-track_r,
            tx2, cy+track_r,
            fill=track_color, outline=""
        )

        self.canvas.create_rectangle(
            tx1+track_r, cy-track_r,
            tx2-track_r, cy+track_r,
            fill=track_color, outline=""
        )

        # Knob
        knob_r = track_r * 0.75
        travel = tx2 - tx1 - 2 * track_r
        knob_cx = tx1 + track_r + travel * p

        stretch = abs(self._target - p)
        stretch_x = 1 + stretch * 1.2
        stretch_y = 1 - stretch * 0.3

        # Shadow
        self.canvas.create_oval(
            knob_cx - knob_r*stretch_x + 2,
            cy - knob_r*stretch_y + 2,
            knob_cx + knob_r*stretch_x + 2,
            cy + knob_r*stretch_y + 2,
            fill="#000000",
            outline=""
        )

        # Knob
        self.canvas.create_oval(
            knob_cx - knob_r*stretch_x,
            cy - knob_r*stretch_y,
            knob_cx + knob_r*stretch_x,
            cy + knob_r*stretch_y,
            fill="white",
            outline="#dddddd",
            width=1
        )

        # Icon morph
        if p > 0.5:
            self.canvas.create_line(
                knob_cx-6, cy,
                knob_cx-2, cy+5,
                knob_cx+7, cy-5,
                fill=self.on_color,
                width=2.5,
                capstyle="round",
                joinstyle="round"
            )
        else:
            size = 5
            self.canvas.create_line(
                knob_cx-size, cy-size,
                knob_cx+size, cy+size,
                fill=self.off_color,
                width=2.5,
                capstyle="round"
            )
            self.canvas.create_line(
                knob_cx+size, cy-size,
                knob_cx-size, cy+size,
                fill=self.off_color,
                width=2.5,
                capstyle="round"
            )

        # Label
        label = self.label_on if p > 0.5 else self.label_off
        label_color = self.on_color if p > 0.5 else self.off_color

        self.canvas.create_text(
            self.w//2,
            self.h + 12,
            text=label,
            fill=label_color,
            font=("Helvetica", 9, "bold")
        )

    # =========================
    # Color Interpolation
    # =========================
    def _lerp_color(self, c1, c2, t):
        r1, g1, b1 = int(c1[1:3],16), int(c1[3:5],16), int(c1[5:7],16)
        r2, g2, b2 = int(c2[1:3],16), int(c2[3:5],16), int(c2[5:7],16)
        r = int(r1 + (r2-r1)*t)
        g = int(g1 + (g2-g1)*t)
        b = int(b1 + (b2-b1)*t)
        return f"#{r:02x}{g:02x}{b:02x}"


# =========================
# Run App
# =========================
if __name__ == "__main__":

    app = ctk.CTk()
    app.title("Morphing Toggle")
    app.geometry("500x400")
    app.configure(fg_color="#1a1a2e")

    status = ctk.CTkLabel(
        app,
        text="OFF",
        font=("Helvetica", 20),
        text_color="white"
    )
    status.pack(pady=20)

    def on_change(state):
        status.configure(
            text="ON ✨" if state else "OFF 💤",
            text_color="#6c5ce7" if state else "#636e72"
        )

    t1 = MorphingToggle(
        app,
        width=130,
        height=55,
        on_toggle=on_change,
        label_on="Active",
        label_off="Inactive"
    )
    t1.pack(pady=10)

    t2 = MorphingToggle(
        app,
        width=130,
        height=55,
        on_color="#00b894",
        off_color="#d63031",
        label_on="Connected",
        label_off="Disconnected"
    )
    t2.pack(pady=10)

    t3 = MorphingToggle(
        app,
        width=130,
        height=55,
        on_color="#fdcb6e",
        off_color="#74b9ff",
        label_on="Dark Mode",
        label_off="Light Mode"
    )
    t3.pack(pady=10)

    app.mainloop()