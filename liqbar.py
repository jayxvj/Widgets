import customtkinter as ctk
import math
import time
import threading

class LiquidProgressBar(ctk.CTkFrame):
    """A liquid/wave-style progress bar with animated waves"""
    
    def __init__(self, master, width=300, height=60, progress=0,
                 liquid_color="#00d4ff", bg_color="#1a1a2e", 
                 wave_speed=0.05, **kwargs):
        super().__init__(master, width=width, height=height, 
                         fg_color=bg_color, corner_radius=15, **kwargs)
        
        self.w = width
        self.h = height
        self._progress = progress
        self.liquid_color = liquid_color
        self.bg_color = bg_color
        self.wave_speed = wave_speed
        self.phase = 0
        self.animating = True
        
        self.canvas = ctk.CTkCanvas(self, width=width, height=height,
                                     bg=bg_color, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.label = None
        self._animate()
    
    def set_progress(self, value):
        self._progress = max(0, min(1, value))
    
    def _animate(self):
        if not self.animating:
            return
        self.canvas.delete("all")
        
        # Draw rounded rectangle border
        self._draw_rounded_rect(2, 2, self.w-2, self.h-2, 15, 
                                fill="#00d4ff", width=2)
        
        # Water level
        water_level = self.h - (self._progress * (self.h - 10)) - 5
        
        # Draw two wave layers
        for layer in range(2):
            points = []
            amplitude = 5 + layer * 3
            speed_mult = 1 + layer * 0.5
            
            for x in range(0, self.w + 1, 2):
                y = water_level + amplitude * math.sin(
                    (x / self.w) * 4 * math.pi + self.phase * speed_mult + layer
                )
                points.append((x, y))
            
            # Complete the polygon
            points.append((self.w, self.h))
            points.append((0, self.h))
            
            color = self._adjust_color(self.liquid_color, -20 * layer)
            flat_points = [coord for point in points for coord in point]
            self.canvas.create_polygon(flat_points, fill=color, outline="")
        
        # Percentage text
        pct = f"{int(self._progress * 100)}%"
        self.canvas.create_text(self.w // 2, self.h // 2, text=pct,
                                fill="white", font=("Helvetica", 16, "bold"))
        
        self.phase += self.wave_speed
        self.after(30, self._animate)
    
    def _draw_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        self.canvas.create_arc(x1, y1, x1+2*r, y1+2*r, start=90, extent=90, 
                               style="arc", **kwargs)
        self.canvas.create_arc(x2-2*r, y1, x2, y1+2*r, start=0, extent=90, 
                               style="arc", **kwargs)
        self.canvas.create_arc(x2-2*r, y2-2*r, x2, y2, start=270, extent=90, 
                               style="arc", **kwargs)
        self.canvas.create_arc(x1, y2-2*r, x1+2*r, y2, start=180, extent=90, 
                               style="arc", **kwargs)
        self.canvas.create_line(x1+r, y1, x2-r, y1, **kwargs)
        self.canvas.create_line(x1+r, y2, x2-r, y2, **kwargs)
        self.canvas.create_line(x1, y1+r, x1, y2-r, **kwargs)
        self.canvas.create_line(x2, y1+r, x2, y2-r, **kwargs)
    
    def _adjust_color(self, hex_color, amount):
        hex_color = hex_color.lstrip('#')
        r = max(0, min(255, int(hex_color[0:2], 16) + amount))
        g = max(0, min(255, int(hex_color[2:4], 16) + amount))
        b = max(0, min(255, int(hex_color[4:6], 16) + amount))
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def destroy(self):
        self.animating = False
        super().destroy()


# Demo
if __name__ == "__main__":
    app = ctk.CTk()
    app.title("Liquid Progress Bar")
    app.geometry("400x200")
    app.configure(fg_color="#0a0a1a")
    
    liquid = LiquidProgressBar(app, width=350, height=70, progress=0)
    liquid.pack(pady=30)
    
    def fill():
        import time
        for i in range(101):
            liquid.set_progress(i / 100)
            time.sleep(0.05)
    
    btn = ctk.CTkButton(app, text="Fill Up", command=lambda: threading.Thread(target=fill, daemon=True).start())
    btn.pack()
    
    app.mainloop()