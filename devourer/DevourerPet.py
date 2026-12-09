"""
神明吞噬者（Devourer of Gods）桌宠 - Calamity's Vanities 紫粉版
运动模型：参考 Terraria 蠕虫 + Qwen 实现的链式跟随
- 头部带惯性追鼠标，鼠标离开时 Lissajous 曲线漫游
- 节段小间距重叠（消除矩形感），软边界约束
- 右键图标设置：体节数/速度/漫游幅度/呼吸灯/发光/缩放
依赖：PySide6
"""
import os, sys, math
from PySide6.QtCore import (Qt, QTimer, QPointF, QRectF, QSize, Signal)
from PySide6.QtGui import (QPixmap, QPainter, QTransform, QCursor, QAction, QColor)
from PySide6.QtWidgets import (QApplication, QWidget, QDialog, QSlider, QLabel,
                               QVBoxLayout, QHBoxLayout, QPushButton, QMenu,
                               QGroupBox)

# 资源路径：开发环境用脚本同目录，PyInstaller 打包后用 _MEIPASS
if getattr(sys, 'frozen', False):
    ASSET_DIR = os.path.join(sys._MEIPASS, "dog_pet_png")
else:
    ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dog_pet_png")

def load_img(name):
    pm = QPixmap(os.path.join(ASSET_DIR, name))
    if pm.isNull(): print(f"[WARN] missing asset: {name}")
    return pm

# ---------- 设置面板 ----------
class SettingsDialog(QDialog):
    params_changed = Signal(dict)
    def __init__(self, current, parent=None):
        super().__init__(parent)
        self.setWindowTitle("神吞桌宠设置")
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setFixedWidth(320)
        self.cur = dict(current)
        lay = QVBoxLayout(self)
        def slider(label, lo, hi, val, cb):
            g = QGroupBox(label); gl = QVBoxLayout(g)
            row = QHBoxLayout()
            s = QSlider(Qt.Horizontal); s.setRange(lo, hi); s.setValue(val)
            v = QLabel(str(val)); v.setMinimumWidth(40)
            s.valueChanged.connect(lambda x: (v.setText(str(x)), cb(x)))
            row.addWidget(s); row.addWidget(v); gl.addLayout(row); lay.addWidget(g)
        slider("体节数量（不含头尾）", 1, 40, self.cur["body_count"], lambda x: self._set("body_count", x))
        slider("移动速度", 1, 15, self.cur["head_speed"], lambda x: self._set("head_speed", x))
        slider("漫游幅度", 0, 40, int(self.cur["wander_amp"]), lambda x: self._set("wander_amp", float(x)))
        slider("呼吸灯频率", 1, 30, int(self.cur["glow_freq"]), lambda x: self._set("glow_freq", float(x)))
        slider("发光强度", 0, 100, int(self.cur["glow_strength"]*100), lambda x: self._set("glow_strength", x/100.0))
        slider("整体缩放 %", 30, 150, int(self.cur["scale"]*100), lambda x: self._set("scale", x/100.0))
        br = QHBoxLayout()
        q = QPushButton("退出桌宠"); q.clicked.connect(QApplication.instance().quit)
        c = QPushButton("关闭面板"); c.clicked.connect(self.close)
        br.addWidget(q); br.addWidget(c); lay.addLayout(br)
    def _set(self, k, v):
        self.cur[k] = v; self.params_changed.emit(dict(self.cur))

# ---------- 召唤图标 ----------
class SummonIcon(QWidget):
    toggled = Signal(bool); want_settings = Signal()
    def __init__(self, pm):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.pm = pm.scaled(QSize(54, 75), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.setFixedSize(self.pm.size())
        self._drag = None; self._click = None; self.active = False
        scr = QApplication.primaryScreen().availableGeometry()
        self.move(scr.left() + 30, scr.center().y() - 60)
    def paintEvent(self, e):
        QPainter(self).drawPixmap(0, 0, self.pm)
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self._click = e.globalPosition().toPoint()
        elif e.button() == Qt.RightButton:
            m = QMenu(self)
            a1 = QAction("取消召唤" if self.active else "召唤宠物", self)
            a1.triggered.connect(lambda: self.toggled.emit(not self.active))
            a2 = QAction("设置…", self); a2.triggered.connect(self.want_settings.emit)
            a3 = QAction("退出", self); a3.triggered.connect(QApplication.instance().quit)
            m.addAction(a1); m.addAction(a2); m.addSeparator(); m.addAction(a3)
            m.exec(e.globalPosition().toPoint())
    def mouseMoveEvent(self, e):
        if self._drag is not None and (e.buttons() & Qt.LeftButton):
            self.move(e.globalPosition().toPoint() - self._drag)
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and self._click is not None:
            if (e.globalPosition().toPoint() - self._click).manhattanLength() < 5:
                self.toggled.emit(not self.active)
        self._drag = None; self._click = None

# ---------- 单个体节 ----------
class Seg:
    __slots__ = ("x", "y", "vx", "vy", "ang")
    def __init__(self, x, y):
        self.x = x; self.y = y; self.vx = 0.0; self.vy = 0.0; self.ang = -90.0

# ---------- 宠物主窗口 ----------
class PetWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                            | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setGeometry(QApplication.primaryScreen().availableGeometry())

        self.pm_head = load_img("DogHead.png")
        self.pm_body = load_img("DogBody.png")
        self.pm_tail = load_img("DogTail.png")
        self.pm_head_g = load_img("DogHeadGlow.png")
        self.pm_body_g = load_img("DogBodyGlow.png")
        self.pm_tail_g = load_img("DogTailGlow.png")

        # 预生成蓝紫版（神吞本体配色）：色相旋转 +240 度
        self.pm_head_b = self._hue_rotate(self.pm_head, 240)
        self.pm_body_b = self._hue_rotate(self.pm_body, 240)
        self.pm_tail_b = self._hue_rotate(self.pm_tail, 240)
        self.pm_head_bg = self._hue_rotate(self.pm_head_g, 240)
        self.pm_body_bg = self._hue_rotate(self.pm_body_g, 240)
        self.pm_tail_bg = self._hue_rotate(self.pm_tail_g, 240)

        self.params = dict(
            body_count=8, head_speed=5.5, accel=0.18,
            wander_amp=14.0, glow_freq=3.0, glow_strength=0.8, scale=0.6,
            color_scheme=1,
        )
        self.active = False; self.time = 0
        self.segs = []
        self.mouse_cooldown = 0  # 头部碰鼠标后的冷却帧（10秒≈300帧）
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(33)

    @staticmethod
    def _hue_rotate(pm, degrees):
        # 色相旋转：把棕色相旋转到蓝紫色相
        img = pm.toImage()
        w, h = img.width(), img.height()
        for y in range(h):
            for x in range(w):
                c = img.pixelColor(x, y)
                if c.alpha() == 0: continue
                h_, s_, l_, a_ = c.getHslF()
                h_ = (h_ + degrees / 360.0) % 1.0
                nc = QColor.fromHslF(h_, s_, l_, a_)
                img.setPixelColor(x, y, nc)
        return QPixmap.fromImage(img)

    def _gap_body(self):
        # 身体节间距：body 贴图高度的 75%，25% 重叠（露出发光处但保持连续）
        return self.pm_body.height() * self.params["scale"] * 0.75

    def _gap_end(self):
        # 头/尾与相邻 body 的间距：40%，重叠 60%（弯曲时不断裂）
        return self.pm_body.height() * self.params["scale"] * 0.4

    def _gap_head(self):
        return self._gap_end()

    def _build(self):
        scr = self.geometry()
        total = 1 + self.params["body_count"] + 1
        # 初始化：从脖子端往后排
        self.segs = [Seg(scr.center().x(), scr.center().y())]
        y = scr.center().y() + self._gap_head()
        for _ in range(self.params["body_count"]):
            self.segs.append(Seg(scr.center().x(), y))
            y += self._gap_body()
        self.segs.append(Seg(scr.center().x(), y))

    def set_active(self, on):
        self.active = on
        if on: self._build(); self.show()
        else: self.update()

    def apply_params(self, p):
        old = len(self.segs)
        self.params.update(p)
        want = 1 + self.params["body_count"] + 1
        if old != want and self.active:
            self._build()

    def tick(self):
        self.time += 1
        if self.active: self._step()
        self.update()

    def _step(self):
        p = self.params
        w, h = self.geometry().width(), self.geometry().height()
        head = self.segs[0]
        max_turn = 6.0  # 每帧最多转 6 度，更平缓

        # 冷却倒计时
        if self.mouse_cooldown > 0:
            self.mouse_cooldown -= 1

        # 目标点：鼠标 或 Lissajous 漫游
        mpos = QCursor.pos()
        mx = mpos.x() - self.geometry().left()
        my = mpos.y() - self.geometry().top()
        dm = math.hypot(mx - head.x, my - head.y)

        # 边界检测：是否贴边
        m = 40
        near_left = head.x < m
        near_right = head.x > w-m
        near_top = head.y < m
        near_bottom = head.y > h-m

        # 检测头部是否碰到鼠标：碰到则冷却 10 秒（300帧）
        head_r = self.pm_head.height() * self.params["scale"] * 0.5
        head_touch_mouse = math.hypot(mx - head.x, my - head.y) < head_r
        if head_touch_mouse:
            self.mouse_cooldown = 300

        # 目标朝向角（弧度）：朝鼠标 或 漫游（冷却中不追踪）
        can_track = (self.mouse_cooldown == 0 and dm < 400
                     and not (near_left or near_right or near_top or near_bottom))
        if can_track:
            target_heading = math.atan2(my - head.y, mx - head.x)
            # 到达鼠标附近：保持惯性滑行（不转弯）
            if dm < p["head_speed"] * 2:
                target_heading = math.atan2(head.vy, head.vx) if (head.vx or head.vy) else target_heading
        else:
            # 漫游或贴边：Lissajous（幅度由wander_amp控制）
            amp = p["wander_amp"] / 100.0  # 0~0.4
            t = self.time * 0.02
            tx = w*0.5 + math.sin(t*1.07)*w*amp + math.sin(t*2.3)*40*amp
            ty = h*0.5 + math.sin(t*1.73+2)*h*amp*0.9 + math.cos(t*3.1)*24*amp
            target_heading = math.atan2(ty - head.y, tx - head.x)
            # 贴边时限制目标朝向，避免直接撞墙
            if near_left:   target_heading = math.atan2(math.sin(target_heading), abs(math.cos(target_heading)))
            if near_right:  target_heading = math.atan2(math.sin(target_heading), -abs(math.cos(target_heading)))
            if near_top:    target_heading = math.atan2(abs(math.sin(target_heading)), math.cos(target_heading))
            if near_bottom: target_heading = math.atan2(-abs(math.sin(target_heading)), math.cos(target_heading))

        # 当前朝向角
        cur_heading = math.atan2(head.vy, head.vx) if (head.vx or head.vy) else -math.pi/2

        # 角度差（最短路径）
        diff = target_heading - cur_heading
        while diff > math.pi: diff -= 2*math.pi
        while diff < -math.pi: diff += 2*math.pi
        # 限制每帧转向
        max_turn_rad = math.radians(max_turn)
        if abs(diff) > max_turn_rad:
            diff = math.copysign(max_turn_rad, diff)
        new_heading = cur_heading + diff

        # 速度 = 当前朝向 * head_speed
        sp = p["head_speed"]
        head.vx = math.cos(new_heading) * sp
        head.vy = math.sin(new_heading) * sp
        head.x += head.vx
        head.y += head.vy
        head.ang = math.degrees(new_heading) + 90

        # 链式跟随
        gap_e = self._gap_end(); gap_b = self._gap_body()
        n = len(self.segs)
        for i in range(1, n):
            prev = self.segs[i-1]; cur = self.segs[i]
            ddx = prev.x - cur.x; ddy = prev.y - cur.y
            dd = math.hypot(ddx, ddy) or 1
            gap = gap_e if (i == 1 or i == n-1) else gap_b
            cur.x = prev.x - ddx/dd * gap
            cur.y = prev.y - ddy/dd * gap
            cur.ang = math.degrees(math.atan2(ddy, ddx)) + 90

    def _draw(self, p, seg, base, glow, anchor_offset=0.0):
        # anchor_offset: 贴图中心相对于节段位置沿"前方"的偏移（像素，未缩放）
        #   head: 节段=脖子连接点，贴图中心在前方(嘴) head_h/2 → -head_h/2
        #   tail: 节段=尾巴根，贴图中心在后方(尾尖) tail_h/2 → +tail_h/2
        s = self.params["scale"]
        cycle = (self.time/30.0) * self.params["glow_freq"]
        ga = (0.5+0.5*math.sin(cycle*2*math.pi)) * self.params["glow_strength"]
        t = QTransform()
        t.translate(seg.x, seg.y)
        t.rotate(seg.ang)
        t.translate(0, -anchor_offset * s)
        t.scale(s, s)
        p.setTransform(t)
        p.setOpacity(1.0)
        r = QRectF(-base.width()/2, -base.height()/2, base.width(), base.height())
        p.drawPixmap(r, base, QRectF(0, 0, base.width(), base.height()))
        if glow and ga > 0.01:
            p.setOpacity(max(0.0, min(1.0, ga)))
            p.setCompositionMode(QPainter.CompositionMode_Plus)
            gr = QRectF(-glow.width()/2, -glow.height()/2, glow.width(), glow.height())
            p.drawPixmap(gr, glow, QRectF(0, 0, glow.width(), glow.height()))
            p.setCompositionMode(QPainter.CompositionMode_SourceOver)
        p.resetTransform()

    def paintEvent(self, e):
        if not self.active or not self.segs: return
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.setRenderHint(QPainter.Antialiasing)
        n = len(self.segs)
        cs = self.params["color_scheme"]
        if cs == 0:
            pm_h, pm_b, pm_t = self.pm_head, self.pm_body, self.pm_tail
            pm_hg, pm_bg, pm_tg = self.pm_head_g, self.pm_body_g, self.pm_tail_g
        else:
            pm_h, pm_b, pm_t = self.pm_head_b, self.pm_body_b, self.pm_tail_b
            pm_hg, pm_bg, pm_tg = self.pm_head_bg, self.pm_body_bg, self.pm_tail_bg
        for i in range(n-1, -1, -1):
            seg = self.segs[i]
            if i == 0:
                self._draw(p, seg, pm_h, pm_hg, anchor_offset=pm_h.height()/2)
            elif i == n-1:
                self._draw(p, seg, pm_t, pm_tg, anchor_offset=-pm_t.height()/2)
            else:
                self._draw(p, seg, pm_b, pm_bg)
        p.end()

# ---------- 控制器 ----------
class Controller:
    def __init__(self):
        self.pet = PetWindow()
        self.icon = SummonIcon(load_img("GodSlayerDoll.png"))
        self.icon.toggled.connect(self.toggle)
        self.icon.want_settings.connect(self.open_settings)
        self.icon.show()
        self.dlg = None
    def toggle(self, on):
        self.pet.set_active(on)
        self.icon.active = on; self.icon.update()
        if on: self.pet.show()
    def open_settings(self, *args):
        if self.dlg is not None:
            self.dlg.show(); self.dlg.raise_(); self.dlg.activateWindow(); return
        self.dlg = SettingsDialog(self.pet.params, parent=self.icon)
        self.dlg.params_changed.connect(self.pet.apply_params)
        self.dlg.show(); self.dlg.raise_(); self.dlg.activateWindow()
        self.dlg.destroyed.connect(lambda: setattr(self, "dlg", None))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    ctl = Controller()
    sys.exit(app.exec())
