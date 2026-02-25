import sys
import math
import calendar
from datetime import datetime
from PyQt5.QtWidgets import QApplication, QWidget, QShortcut
from PyQt5.QtCore import QTimer, Qt, QPoint, QRectF
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QKeySequence, QLinearGradient, QPainterPath, QBrush

# --- Configuration ---
WINDOW_SIZE = 550
BG_COLOR = QColor(15, 20, 25, 250)      
ACCENT_COLOR = QColor(0, 230, 255)      # Cyan
TEXT_COLOR = QColor(240, 240, 240)      
LENS_COLOR = QColor(0, 230, 255, 15)    # Very subtle glass effect
RING_TRACK_COLOR = QColor(255, 255, 255, 10) 
FONT_FAMILY = "Segoe UI"

# Adjusted Radii
R_YEAR = 200
R_MONTH = 155
R_DAY = 110
R_CENTER = 80 

class CompactSafeClock(QWidget):
    def __init__(self):
        super().__init__()
        
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(WINDOW_SIZE, WINDOW_SIZE)
        self.center_on_screen()

        # --- State ---
        now = datetime.now()
        self.sel_year = now.year
        self.sel_month = now.month
        self.sel_day = now.day

        # Angle State
        self.deg_per_year = 20.0
        self.angle_year = -90.0 - (self.sel_year * self.deg_per_year)
        self.angle_month = -90.0 - ((self.sel_month - 1) * (360.0/12.0))
        self.angle_day = 0.0

        self.months_list = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
        self.days_list = []
        self.update_days_list(init=True)

        # Physics / Interaction
        self.dragging = None 
        self.last_mouse_pos = None
        self.last_mouse_angle = 0
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.physics_loop)
        self.timer.start(16) 

        self.quit_shortcut = QShortcut(QKeySequence("Esc"), self)
        self.quit_shortcut.activated.connect(self.close)

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def update_days_list(self, init=False):
        _, num_days = calendar.monthrange(self.sel_year, self.sel_month)
        self.days_list = [str(d) for d in range(1, num_days + 1)]
        
        if self.sel_day > num_days:
            self.sel_day = num_days
            
        if init:
            step = 360.0 / len(self.days_list)
            self.angle_day = -90.0 - ((self.sel_day - 1) * step)

    # --- Math & Helpers ---
    def get_angle_from_pos(self, global_pos):
        local = self.mapFromGlobal(global_pos)
        dx = local.x() - self.width()/2
        dy = local.y() - self.height()/2
        return math.degrees(math.atan2(dy, dx))

    def get_dist(self, global_pos):
        local = self.mapFromGlobal(global_pos)
        dx = local.x() - self.width()/2
        dy = local.y() - self.height()/2
        return math.sqrt(dx*dx + dy*dy)

    def get_snap_target(self, current_angle, step):
        offset = -90.0 - current_angle
        nearest_multiple = round(offset / step) * step
        return -90.0 - nearest_multiple

    def format_rel_time(self, target_date, now):
        diff = target_date - now
        total_seconds = diff.total_seconds()
        is_future = total_seconds > 0
        
        d = abs(diff.days)
        y, d = divmod(d, 365)
        m, d = divmod(d, 30) 
        
        parts = []
        if y > 0: parts.append(f"{y}y")
        if m > 0: parts.append(f"{m}m")
        if d > 0 and y == 0: parts.append(f"{d}d")
        
        if not parts:
            if abs(total_seconds) < 86400: return "TODAY"
            return "TOMORROW" if is_future else "YESTERDAY"
            
        time_str = " ".join(parts[:2])
        if is_future: return f"in {time_str}"
        return f"{time_str} ago"

    # --- Input ---
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            dist = self.get_dist(event.globalPos())
            self.last_mouse_pos = event.globalPos()
            self.last_mouse_angle = self.get_angle_from_pos(event.globalPos())
            
            if abs(dist - R_YEAR) < 25: self.dragging = 'year'
            elif abs(dist - R_MONTH) < 25: self.dragging = 'month'
            elif abs(dist - R_DAY) < 25: self.dragging = 'day'
            elif dist < R_CENTER: self.dragging = 'window'
            else: self.dragging = None

    def mouseMoveEvent(self, event):
        if not self.dragging: return

        if self.dragging == 'window':
            delta = event.globalPos() - self.last_mouse_pos
            self.move(self.pos() + delta)
            self.last_mouse_pos = event.globalPos()
        else:
            curr_angle = self.get_angle_from_pos(event.globalPos())
            delta = curr_angle - self.last_mouse_angle
            
            if delta > 180: delta -= 360
            if delta < -180: delta += 360
            
            if self.dragging == 'year': self.angle_year += delta
            elif self.dragging == 'month': self.angle_month += delta
            elif self.dragging == 'day': self.angle_day += delta
            
            self.last_mouse_angle = curr_angle
            self.update()

    def mouseReleaseEvent(self, event):
        self.dragging = None

    # --- Physics & Logic Loop ---
    def physics_loop(self):
        lerp_f = 0.2 
        
        if self.dragging != 'year':
            target = self.get_snap_target(self.angle_year, self.deg_per_year)
            self.angle_year += (target - self.angle_year) * lerp_f
            calc_year = round((-90 - self.angle_year) / self.deg_per_year)
            if calc_year != self.sel_year:
                self.sel_year = int(calc_year)
                self.update_days_list()

        if self.dragging != 'month':
            step = 360.0 / 12.0
            target = self.get_snap_target(self.angle_month, step)
            self.angle_month += (target - self.angle_month) * lerp_f
            raw_idx = round((-90 - self.angle_month) / step)
            norm_idx = raw_idx % 12
            if (norm_idx + 1) != self.sel_month:
                self.sel_month = norm_idx + 1
                self.update_days_list()

        if self.dragging != 'day':
            count = len(self.days_list)
            if count > 0:
                step = 360.0 / count
                target = self.get_snap_target(self.angle_day, step)
                self.angle_day += (target - self.angle_day) * lerp_f
                raw_idx = round((-90 - self.angle_day) / step)
                norm_idx = raw_idx % count
                self.sel_day = int(self.days_list[norm_idx])

        self.update()

    # --- Rendering ---
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w, h = self.width(), self.height()
        center = QPoint(w // 2, h // 2)

        painter.setPen(Qt.NoPen)
        painter.setBrush(BG_COLOR)
        painter.drawEllipse(0, 0, w, h)

        self.draw_keystone(painter, center)
        self.draw_infinite_year_ring(painter, center)
        self.draw_finite_ring(painter, center, R_MONTH, self.months_list, str(self.months_list[self.sel_month-1]), self.angle_month)
        self.draw_finite_ring(painter, center, R_DAY, self.days_list, str(self.sel_day), self.angle_day)
        self.draw_hud(painter, center)

    def draw_keystone(self, painter, center):
        painter.save()
        painter.translate(center)
        
        path = QPainterPath()
        top_w = 70
        bot_w = 120
        h_start = -R_YEAR - 20
        h_end = -R_CENTER + 10
        
        path.moveTo(-top_w/2, h_start)
        path.lineTo(top_w/2, h_start)
        path.lineTo(bot_w/2, h_end)
        path.lineTo(-bot_w/2, h_end)
        path.closeSubpath()

        grad = QLinearGradient(0, h_start, 0, h_end)
        grad.setColorAt(0, QColor(0, 230, 255, 0))
        grad.setColorAt(0.3, LENS_COLOR) 
        grad.setColorAt(1, QColor(0, 230, 255, 0))
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(grad)
        painter.drawPath(path)
        
        painter.setPen(QPen(ACCENT_COLOR, 2))
        painter.drawLine(-15, -R_YEAR - 10, 15, -R_YEAR - 10)
        
        painter.restore()

    def draw_infinite_year_ring(self, painter, center):
        painter.save()
        painter.translate(center)
        
        painter.setPen(QPen(RING_TRACK_COLOR, 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(-R_YEAR, -R_YEAR, R_YEAR*2, R_YEAR*2)

        center_idx = (-90 - self.angle_year) / self.deg_per_year
        start_year = int(center_idx) - 8
        end_year = int(center_idx) + 9
        
        painter.setFont(QFont(FONT_FAMILY, 11, QFont.Bold))

        for y in range(start_year, end_year):
            visual_angle = self.angle_year + (y * self.deg_per_year)
            
            dist_from_top = abs((visual_angle + 90) % 360)
            if dist_from_top > 180: dist_from_top = 360 - dist_from_top
            
            if dist_from_top > 100: continue 
            
            opacity = 255
            if dist_from_top > 50:
                opacity = max(0, int(255 * (1 - (dist_from_top - 50)/50)))
                
            if opacity < 5: continue

            painter.save()
            painter.rotate(visual_angle)
            painter.translate(R_YEAR, 0)
            painter.rotate(90)

            if y == self.sel_year:
                painter.setPen(ACCENT_COLOR)
                f = painter.font()
                f.setPixelSize(18)
                painter.setFont(f)
            else:
                c = QColor(TEXT_COLOR)
                c.setAlpha(opacity)
                painter.setPen(c)
                f = painter.font()
                f.setPixelSize(11)
                painter.setFont(f)
                
            painter.drawText(QRectF(-30, -15, 60, 30), Qt.AlignCenter, str(y))
            painter.restore()

        painter.restore()

    def draw_finite_ring(self, painter, center, radius, items, selected_val, angle_offset):
        count = len(items)
        if count == 0: return
        step = 360.0 / count
        
        painter.save()
        painter.translate(center)
        
        painter.setPen(QPen(RING_TRACK_COLOR, 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(-radius, -radius, radius*2, radius*2)
        
        painter.setFont(QFont(FONT_FAMILY, 9, QFont.Bold)) 

        for i in range(count):
            visual_angle = angle_offset + (i * step)
            
            dist_from_top = abs((visual_angle + 90) % 360)
            if dist_from_top > 180: dist_from_top = 360 - dist_from_top
            
            if dist_from_top > 100: continue
            
            opacity = 255
            if dist_from_top > 50:
                opacity = max(0, int(255 * (1 - (dist_from_top - 50)/50)))
            
            if opacity < 5: continue

            painter.save()
            painter.rotate(visual_angle)
            painter.translate(radius, 0)
            painter.rotate(90)
            
            txt = str(items[i])
            
            if txt == selected_val:
                painter.setPen(ACCENT_COLOR)
                f = painter.font()
                f.setPixelSize(15)
                painter.setFont(f)
            else:
                c = QColor(TEXT_COLOR)
                c.setAlpha(opacity)
                painter.setPen(c)
                f = painter.font()
                f.setPixelSize(9)
                painter.setFont(f)

            painter.drawText(QRectF(-25, -12, 50, 24), Qt.AlignCenter, txt)
            painter.restore()

        painter.restore()

    def draw_hud(self, painter, center):
        painter.save()
        painter.translate(center)
        
        # Center Ring Border
        painter.setPen(QPen(ACCENT_COLOR, 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(-R_CENTER, -R_CENTER, R_CENTER*2, R_CENTER*2)
        
        # 1. System Time (12 Hour Format)
        now = datetime.now()
        
        # Manual 12-hour conversion to avoid leading zeros
        hour = now.hour % 12
        if hour == 0: hour = 12
        minute = now.strftime("%M")
        second = now.strftime("%S")
        ampm = now.strftime("%p")
        
        time_str = f"{hour}:{minute}:{second}"
        
        # Time
        painter.setPen(TEXT_COLOR)
        f_time = QFont("Consolas", 24, QFont.Bold)
        painter.setFont(f_time)
        painter.drawText(QRectF(-80, -45, 160, 40), Qt.AlignCenter, time_str)
        
        # AM/PM (Smaller)
        f_ampm = QFont(FONT_FAMILY, 8, QFont.Bold)
        painter.setFont(f_ampm)
        painter.drawText(QRectF(-80, -15, 160, 20), Qt.AlignCenter, ampm)
        
        # 2. Day of Week
        try:
            target = datetime(self.sel_year, self.sel_month, self.sel_day)
            day_name = target.strftime("%A").upper()
            
            rel_str = self.format_rel_time(target, now)
            prefix = "FUTURE" if target > now else "PAST"
            if rel_str == "TODAY": prefix = "CURRENT"
            
            full_rel_str = f"{prefix} ({rel_str})"

        except ValueError:
            day_name = "INVALID"
            full_rel_str = "---"

        painter.setPen(ACCENT_COLOR)
        f_day = QFont(FONT_FAMILY, 12, QFont.Bold)
        painter.setFont(f_day)
        painter.drawText(QRectF(-80, 5, 160, 25), Qt.AlignCenter, day_name)
        
        # 3. Relative Time
        painter.setPen(QColor(180, 180, 180))
        f_rel = QFont(FONT_FAMILY, 8)
        painter.setFont(f_rel)
        painter.drawText(QRectF(-80, 30, 160, 20), Qt.AlignCenter, full_rel_str)

        painter.restore()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    clock = CompactSafeClock()
    clock.show()
    sys.exit(app.exec_())