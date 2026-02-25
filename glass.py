import customtkinter as ctk
import random
import math


class GlassCard(ctk.CTkFrame):
    """Glassmorphism card with floating background particles"""

    def __init__(self, master, width=350, height=250,
                 title="Dashboard",
                 subtitle="Real-time Analytics",
                 value="$12,450",
                 trend="+12.5%", **kwargs):

        super().__init__(master,
                         width=width,
                         height=height,
                         fg_color="transparent",
                         **kwargs)

        self.w = width
        self.h = height
        self.title = title
        self.subtitle = subtitle
        self.value = value
        self.trend = trend
        self.animating = True

        # Floating particles
        self.particles = []
        for _ in range(25):
            self.particles.append({
                'x': random.uniform(0, width),
                'y': random.uniform(0, height),
                'r': random.uniform(2, 6),
                'dx': random.uniform(-0.4, 0.4),
                'dy': random.uniform(-0.4, 0.4),
                'color': random.choice([
                    "#ff6b6b", "#4ecdc4", "#45b7d1",
                    "#feca57", "#ff9ff3", "#54a0ff"
                ]),
                'alpha': random.uniform(0.3, 0.7)
            })

        # Gradient blobs
        self.blobs = [
            {'x': width*0.2, 'y': height*0.3, 'r': 90, 'color': '#6c5ce7', 'phase': 0},
            {'x': width*0.8, 'y': height*0.7, 'r': 70, 'color': '#e17055', 'phase': 2},
            {'x': width*0.5, 'y': height*0.5, 'r': 80, 'color': '#00cec9', 'phase': 4},
        ]

        self.canvas = ctk.CTkCanvas(
            self,
            width=width,
            height=height,
            highlightthickness=0,
            bg="#0a0a1a"
        )
        self.canvas.pack()

        self.time = 0
        self._animate()

    # =========================
    # MAIN ANIMATION LOOP
    # =========================
    def _animate(self):
        if not self.animating:
            return

        self.canvas.delete("all")

        # Animated gradient blobs
        for blob in self.blobs:
            bx = blob['x'] + 25 * math.sin(self.time * 0.02 + blob['phase'])
            by = blob['y'] + 20 * math.cos(self.time * 0.015 + blob['phase'])
            r = blob['r']

            for i in range(6, 0, -1):
                cr = r * (i / 6)
                color = self._blend_color(blob['color'], "#0a0a1a", i / 6)
                self.canvas.create_oval(
                    bx-cr, by-cr,
                    bx+cr, by+cr,
                    fill=color,
                    outline=""
                )

        # Particles
        for p in self.particles:
            p['x'] += p['dx']
            p['y'] += p['dy']

            if p['x'] < 0 or p['x'] > self.w:
                p['dx'] *= -1
            if p['y'] < 0 or p['y'] > self.h:
                p['dy'] *= -1

            color = self._fade_color(p['color'], p['alpha'])

            self.canvas.create_oval(
                p['x']-p['r'], p['y']-p['r'],
                p['x']+p['r'], p['y']+p['r'],
                fill=color,
                outline=""
            )

        # Connect nearby particles
        for i, p1 in enumerate(self.particles):
            for p2 in self.particles[i+1:]:
                dist = math.dist((p1['x'], p1['y']), (p2['x'], p2['y']))
                if dist < 80:
                    alpha = max(0, 1 - dist/80)
                    color = self._fade_color("#ffffff", alpha * 0.2)
                    self.canvas.create_line(
                        p1['x'], p1['y'],
                        p2['x'], p2['y'],
                        fill=color,
                        width=1
                    )

        # Glass card
        pad = 25
        self._draw_glass_rect(pad, pad, self.w-pad, self.h-pad, radius=20)

        # Content
        self._draw_content(pad)

        self.time += 1
        self.after(33, self._animate)

    # =========================
    # GLASS RECT
    # =========================
    def _draw_glass_rect(self, x1, y1, x2, y2, radius=20):

        # Rounded base
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill="#1a1a3e",
            outline=""
        )

        # Border glow
        for i in range(3):
            color = self._fade_color("#6c5ce7", 0.2 - i*0.05)
            self.canvas.create_rectangle(
                x1-i, y1-i,
                x2+i, y2+i,
                outline=color,
                width=1
            )

        # Top highlight
        self.canvas.create_line(
            x1+radius, y1,
            x2-radius, y1,
            fill="#ffffff",
            width=1
        )

    # =========================
    # CONTENT
    # =========================
    def _draw_content(self, pad):

        cx = self.w // 2

        self.canvas.create_text(
            pad+20, pad+30,
            text=self.subtitle,
            anchor="w",
            fill="#8888aa",
            font=("Helvetica", 11)
        )

        self.canvas.create_text(
            pad+20, pad+60,
            text=self.title,
            anchor="w",
            fill="white",
            font=("Helvetica", 18, "bold")
        )

        self.canvas.create_text(
            pad+20, pad+110,
            text=self.value,
            anchor="w",
            fill="white",
            font=("Helvetica", 34, "bold")
        )

        trend_color = "#00b894" if "+" in self.trend else "#ff7675"
        arrow = "↑" if "+" in self.trend else "↓"

        self.canvas.create_text(
            pad+20, pad+150,
            text=f"{arrow} {self.trend}",
            anchor="w",
            fill=trend_color,
            font=("Helvetica", 14, "bold")
        )

        self.canvas.create_text(
            pad+110, pad+150,
            text="vs last month",
            anchor="w",
            fill="#666688",
            font=("Helvetica", 10)
        )

        self._draw_sparkline(pad+20, pad+170, self.w-pad*2-40, 30)

    # =========================
    # SPARKLINE
    # =========================
    def _draw_sparkline(self, x, y, w, h):

        points = []
        for i in range(20):
            px = x + (i / 19) * w
            py = y + h/2 + math.sin(i * 0.5 + self.time * 0.05) * h/3
            points.append((px, py))

        flat = [c for p in points for c in p]

        if len(flat) >= 4:
            self.canvas.create_line(
                flat,
                fill="#6c5ce7",
                width=2,
                smooth=True
            )

        lx, ly = points[-1]
        self.canvas.create_oval(
            lx-3, ly-3,
            lx+3, ly+3,
            fill="#6c5ce7",
            outline="white",
            width=1
        )

    # =========================
    # COLOR HELPERS
    # =========================
    def _blend_color(self, c1, c2, factor):
        c1 = [int(c1[i:i+2], 16) for i in (1, 3, 5)]
        c2 = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
        blended = [int(c1[i]*(1-factor) + c2[i]*factor) for i in range(3)]
        return f"#{blended[0]:02x}{blended[1]:02x}{blended[2]:02x}"

    def _fade_color(self, color, alpha):
        return self._blend_color(color, "#0a0a1a", 1 - alpha)

    def destroy(self):
        self.animating = False
        super().destroy()


# =========================
# RUN APP
# =========================
if __name__ == "__main__":

    app = ctk.CTk()
    app.title("Glass Card")
    app.geometry("800x350")
    app.configure(fg_color="#0a0a1a")

    card1 = GlassCard(
        app,
        width=370,
        height=280,
        title="Revenue",
        subtitle="Total Earnings",
        value="$12,450",
        trend="+12.5%"
    )
    card1.pack(side="left", padx=15, pady=20)

    card2 = GlassCard(
        app,
        width=370,
        height=280,
        title="Users",
        subtitle="Active Users",
        value="8,342",
        trend="+5.2%"
    )
    card2.pack(side="left", padx=15, pady=20)

    app.mainloop()