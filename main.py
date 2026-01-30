import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QPushButton, QComboBox, QLabel, 
                             QSplitter, QTextEdit, QFrame)
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QPainter, QPen, QColor, QFont

class DrawingCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setMinimumSize(600, 400)
        self.setStyleSheet("background-color: white; border: 2px solid #ccc;")
        
    def paintEvent(self, event):
        if self.parent:
            self.parent.draw_on_canvas()

class DrawingTutorial(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Учимся рисовать геометрические фигуры")
        self.setGeometry(100, 100, 1200, 700)
        
        self.current_figure = "cube"
        self.current_step = 0
        self.steps_data = {}
        self.animation_progress = 0
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.animate_step)
        self.is_animating = False
        self.completed_steps = set()  # Храним завершенные шаги
        
        self.init_ui()
        self.load_tutorials()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Левая панель - управление
        left_panel = QFrame()
        left_panel.setMaximumWidth(300)
        left_panel.setStyleSheet("QFrame { background-color: #f0f0f0; padding: 10px; }")
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)
        
        # Выбор фигуры
        left_layout.addWidget(QLabel("Выберите фигуру:"))
        self.figure_combo = QComboBox()
        self.figure_combo.addItems(["Куб", "Пирамида", "Треугольная призма", "Шар"])
        self.figure_combo.currentTextChanged.connect(self.change_figure)
        left_layout.addWidget(self.figure_combo)
        
        left_layout.addSpacing(20)
        
        # Информация о текущем шаге
        self.step_info = QLabel("Шаг 1 из 4")
        self.step_info.setFont(QFont("Arial", 10, QFont.Bold))
        left_layout.addWidget(self.step_info)
        
        # Кнопки управления
        btn_layout = QHBoxLayout()
        self.prev_btn = QPushButton("← Назад")
        self.prev_btn.clicked.connect(self.previous_step)
        btn_layout.addWidget(self.prev_btn)
        
        self.next_btn = QPushButton("Вперед →")
        self.next_btn.clicked.connect(self.next_step)
        btn_layout.addWidget(self.next_btn)
        
        left_layout.addLayout(btn_layout)
        
        left_layout.addSpacing(10)
        
        # Кнопка анимации
        self.animate_btn = QPushButton("▶ Запустить анимацию")
        self.animate_btn.clicked.connect(self.toggle_animation)
        left_layout.addWidget(self.animate_btn)
        
        # Прогресс анимации
        self.progress_label = QLabel("Анимация: 0%")
        left_layout.addWidget(self.progress_label)
        
        left_layout.addSpacing(20)
        
        # Описание текущего шага
        self.step_description = QTextEdit()
        self.step_description.setMaximumHeight(200)
        self.step_description.setReadOnly(True)
        left_layout.addWidget(QLabel("Описание шага:"))
        left_layout.addWidget(self.step_description)
        
        left_layout.addStretch()
        
        # Правая панель - холст и инструкции
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        right_panel.setLayout(right_layout)
        
        # Холст для рисования
        right_layout.addWidget(QLabel("Пошаговое рисование:"))

        self.canvas = DrawingCanvas(self)
        right_layout.addWidget(self.canvas)
        
        # Общие советы
        tips_label = QLabel("Советы по рисованию:")
        tips_label.setFont(QFont("Arial", 12, QFont.Bold))
        right_layout.addWidget(tips_label)
        
        self.tips_text = QTextEdit()
        self.tips_text.setMaximumHeight(150)
        self.tips_text.setReadOnly(True)
        self.tips_text.setPlainText(
            "• Начинайте с легких набросков\n"
            "• Используйте базовые формы\n"
            "• Соблюдайте пропорции\n"
            "• Практикуйтесь регулярно\n"
            "• Не бойтесь ошибок - это часть обучения"
        )
        right_layout.addWidget(self.tips_text)
        
        # Разделитель
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 900])
        
        main_layout.addWidget(splitter)
        
    def load_tutorials(self):
        """Загрузка данных по всем фигурам"""
        self.steps_data = {
            "cube": [
                {"desc": "1. НАЧАЛО: Нарисуйте квадрат - это будет передняя грань куба. Используйте легкие линии.", "points": ["square"]},
                {"desc": "2. ПЕРСПЕКТИВА: Из каждого угла квадрата проведите линии под углом 45 градусов. Они должны быть параллельны.", "points": ["square", "back_lines"]},
                {"desc": "3. ЗАДНЯЯ ГРАНЬ: Соедините концы линий, чтобы получить заднюю грань куба.", "points": ["square", "back_lines", "back_face"]},
                {"desc": "4. БОКОВЫЕ ГРАНИ: Соедините соответствующие углы передней и задней граней.", "points": ["square", "back_lines", "back_face", "side_faces"]}
            ],
            "pyramid": [
                {"desc": "1. ОСНОВАНИЕ: Нарисуйте квадрат - это основание пирамиды.", "points": ["base"]},
                {"desc": "2. ЦЕНТР: Найдите центр квадрата, проведя диагонали. Отметьте точку центра.", "points": ["base", "center"]},
                {"desc": "3. ВЫСОТА: Из центра проведите вертикальную линию вверх - это будет высота пирамиды.", "points": ["base", "center", "height"]},
                {"desc": "4. РЕБРА: Соедините вершину с каждым углом основания.", "points": ["base", "center", "height", "edges"]}
            ],
            "prism": [
                {"desc": "1. ПЕРЕДНЯЯ ГРАНЬ: Нарисуйте равносторонний треугольник.", "points": ["front_triangle"]},
                {"desc": "2. ГЛУБИНА: Из каждого угла треугольника проведите горизонтальные линии одинаковой длины.", "points": ["front_triangle", "back_lines"]},
                {"desc": "3. ЗАДНЯЯ ГРАНЬ: Соедините концы линий, чтобы получить задний треугольник.", "points": ["front_triangle", "back_lines", "back_triangle"]},
                {"desc": "4. БОКОВЫЕ ГРАНИ: Соедините соответствующие углы переднего и заднего треугольников.", "points": ["front_triangle", "back_lines", "back_triangle", "sides"]}
            ],
            "sphere": [
                {"desc": "1. КРУГ: Нарисуйте идеальный круг. Можно использовать циркуль или трафарет.", "points": ["circle"]},
                {"desc": "2. ОБЪЕМ: Добавьте вертикальный эллипс внутри круга для создания иллюзии объема.", "points": ["circle", "ellipse"]},
                {"desc": "3. СВЕТ: Определите источник света и отметьте область блика.", "points": ["circle", "ellipse", "highlight"]},
                {"desc": "4. ТЕНИ: Добавьте постепенные тени от краев к центру.", "points": ["circle", "ellipse", "highlight", "shadows"]}
            ]
        }
        
        self.update_display()
    
    def change_figure(self, figure_name):
        """Смена текущей фигуры"""
        figure_map = {
            "Куб": "cube",
            "Пирамида": "pyramid",
            "Треугольная призма": "prism",
            "Шар": "sphere"
        }
        self.current_figure = figure_map[figure_name]
        self.current_step = 0
        self.animation_progress = 0
        self.animation_timer.stop()
        self.is_animating = False
        self.completed_steps.clear()
        self.update_display()
    
    def previous_step(self):
        """Переход к предыдущему шагу"""
        if self.current_step > 0:
            self.current_step -= 1
            self.animation_progress = 0
            self.animation_timer.stop()
            self.is_animating = False
            # Убираем завершенность для текущего и последующих шагов
            steps_to_remove = [i for i in self.completed_steps if i >= self.current_step]
            for step in steps_to_remove:
                self.completed_steps.remove(step)
            self.update_display()
    
    def next_step(self):
        """Переход к следующему шагу"""
        max_steps = len(self.steps_data[self.current_figure])
        if self.current_step < max_steps - 1:
            # Помечаем текущий шаг как завершенный
            self.completed_steps.add(self.current_step)
            self.current_step += 1
            self.animation_progress = 0
            self.animation_timer.stop()
            self.is_animating = False
            self.update_display()
    
    def toggle_animation(self):
        """Включение/выключение анимации"""
        if self.is_animating:
            self.animation_timer.stop()
            self.is_animating = False
            self.animate_btn.setText("▶ Запустить анимацию")
        else:
            self.animation_progress = 0
            self.animation_timer.start(30)
            self.is_animating = True
            self.animate_btn.setText("❚❚ Остановить анимацию")
    
    def animate_step(self):
        """Анимация текущего шага"""
        self.animation_progress += 0.02
        if self.animation_progress >= 1.0:
            self.animation_progress = 1.0
            self.animation_timer.stop()
            self.is_animating = False
            self.animate_btn.setText("▶ Запустить анимацию")
            # Помечаем шаг как завершенный при завершении анимации
            self.completed_steps.add(self.current_step)
        
        progress_percent = int(self.animation_progress * 100)
        self.progress_label.setText(f"Анимация: {progress_percent}%")
        
        self.canvas.update()
    
    def update_display(self):
        """Обновление отображения"""
        max_steps = len(self.steps_data[self.current_figure])
        current_tutorial = self.steps_data[self.current_figure][self.current_step]
        
        self.step_info.setText(f"Шаг {self.current_step + 1} из {max_steps}")
        self.step_description.setPlainText(current_tutorial["desc"])
        
        self.prev_btn.setEnabled(self.current_step > 0)
        self.next_btn.setEnabled(self.current_step < max_steps - 1)
        
        self.animation_progress = 0
        self.progress_label.setText("Анимация: 0%")
        
        self.canvas.update()
    
    def draw_on_canvas(self):
        """Отрисовка фигур на холсте"""
        painter = QPainter(self.canvas)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.canvas.width()
        height = self.canvas.height()
        center_x = width // 2
        center_y = height // 2
        size = min(width, height) * 0.25
        
        current_points = self.steps_data[self.current_figure][self.current_step]["points"]
        progress = self.animation_progress
        
        # Очищаем холст
        painter.fillRect(0, 0, width, height, QColor(255, 255, 255))
        
        # Рисуем сетку для ориентира
        self.draw_grid(painter, width, height)
        
        # Рисуем все завершенные шаги полностью
        for step in range(self.current_step):
            if step in self.completed_steps:
                completed_points = self.steps_data[self.current_figure][step]["points"]
                self.draw_completed_steps(painter, center_x, center_y, size, completed_points)
        
        # Рисуем текущий шаг с анимацией
        if self.current_figure == "cube":
            self.draw_cube(painter, center_x, center_y, size, current_points, progress)
        elif self.current_figure == "pyramid":
            self.draw_pyramid(painter, center_x, center_y, size, current_points, progress)
        elif self.current_figure == "prism":
            self.draw_prism(painter, center_x, center_y, size, current_points, progress)
        elif self.current_figure == "sphere":
            self.draw_sphere(painter, center_x, center_y, size, current_points, progress)
        
        painter.end()
    
    def draw_completed_steps(self, painter, cx, cy, size, points):
        """Рисование завершенных шагов"""
        if self.current_figure == "cube":
            self.draw_cube_completed(painter, cx, cy, size, points)
        elif self.current_figure == "pyramid":
            self.draw_pyramid_completed(painter, cx, cy, size, points)
        elif self.current_figure == "prism":
            self.draw_prism_completed(painter, cx, cy, size, points)
        elif self.current_figure == "sphere":
            self.draw_sphere_completed(painter, cx, cy, size, points)
    
    def draw_grid(self, painter, width, height):
        """Рисование сетки для ориентира"""
        pen = QPen(QColor(240, 240, 240), 1)
        painter.setPen(pen)
        
        for x in range(0, width, 50):
            painter.drawLine(x, 0, x, height)
        for y in range(0, height, 50):
            painter.drawLine(0, y, width, y)
    
    def draw_cube_completed(self, painter, cx, cy, size, points):
        """Рисование завершенных шагов куба"""
        front_face = [
            QPoint(cx - size, cy - size),
            QPoint(cx + size, cy - size),
            QPoint(cx + size, cy + size),
            QPoint(cx - size, cy + size)
        ]
        offset = size * 0.8
        back_face = [QPoint(p.x() + offset, p.y() + offset) for p in front_face]
        
        pen = QPen(QColor(0, 0, 0), 2)
        painter.setPen(pen)
        
        if "square" in points:
            painter.drawPolygon(*front_face)
        if "back_lines" in points:
            for point in front_face:
                painter.drawLine(point, QPoint(point.x() + offset, point.y() + offset))
        if "back_face" in points:
            painter.drawPolygon(*back_face)
        if "side_faces" in points:
            for i in range(4):
                painter.drawLine(front_face[i], back_face[i])
    
    def draw_cube(self, painter, cx, cy, size, points, progress):
        """Рисование куба с анимацией"""
        front_face = [
            QPoint(cx - size, cy - size),
            QPoint(cx + size, cy - size),
            QPoint(cx + size, cy + size),
            QPoint(cx - size, cy + size)
        ]
        offset = size * 0.8
        back_face = [QPoint(p.x() + offset, p.y() + offset) for p in front_face]
        
        # Определяем какие элементы анимировать
        if "square" in points and not any(p in points for p in ["back_lines", "back_face", "side_faces"]):
            alpha = int(255 * progress)
            pen = QPen(QColor(0, 100, 255, alpha), 3)
            painter.setPen(pen)
            self.draw_animated_polygon(painter, front_face, progress)
        
        elif "back_lines" in points and "back_face" not in points and "side_faces" not in points:
            pen = QPen(QColor(255, 100, 0), 2)
            pen.setStyle(Qt.DashLine)
            painter.setPen(pen)
            for point in front_face:
                end_x = point.x() + offset * progress
                end_y = point.y() + offset * progress
                painter.drawLine(point.x(), point.y(), end_x, end_y)
        
        elif "back_face" in points and "side_faces" not in points:
            pen = QPen(QColor(0, 150, 0), 3)
            painter.setPen(pen)
            self.draw_animated_polygon(painter, back_face, progress)
        
        elif "side_faces" in points:
            pen = QPen(QColor(150, 0, 150), 3)
            painter.setPen(pen)
            for i in range(4):
                if progress > i * 0.25:
                    line_progress = min(1.0, (progress - i * 0.25) * 4)
                    end_x = front_face[i].x() + (back_face[i].x() - front_face[i].x()) * line_progress
                    end_y = front_face[i].y() + (back_face[i].y() - front_face[i].y()) * line_progress
                    painter.drawLine(front_face[i], QPoint(int(end_x), int(end_y)))
    
    def draw_pyramid_completed(self, painter, cx, cy, size, points):
        """Рисование завершенных шагов пирамиды"""
        base_points = [
            QPoint(cx - size, cy + size),
            QPoint(cx + size, cy + size),
            QPoint(cx + size, cy - size),
            QPoint(cx - size, cy - size)
        ]
        apex = QPoint(cx, cy - size * 2)
        center = QPoint(cx, cy)
        
        pen = QPen(QColor(0, 0, 0), 2)
        painter.setPen(pen)
        
        if "base" in points:
            painter.drawPolygon(*base_points)
        if "center" in points:
            painter.drawEllipse(center, 3, 3)
        if "height" in points:
            painter.drawLine(center, apex)
        if "edges" in points:
            for point in base_points:
                painter.drawLine(point, apex)
    
    def draw_pyramid(self, painter, cx, cy, size, points, progress):
        """Рисование пирамиды с анимацией"""
        base_points = [
            QPoint(cx - size, cy + size),
            QPoint(cx + size, cy + size),
            QPoint(cx + size, cy - size),
            QPoint(cx - size, cy - size)
        ]
        apex = QPoint(cx, cy - size * 2)
        center = QPoint(cx, cy)
        
        if "base" in points and not any(p in points for p in ["center", "height", "edges"]):
            alpha = int(255 * progress)
            pen = QPen(QColor(0, 100, 255, alpha), 3)
            painter.setPen(pen)
            self.draw_animated_polygon(painter, base_points, progress)
        
        elif "center" in points and "height" not in points and "edges" not in points:
            pen = QPen(QColor(255, 0, 0), 4)
            painter.setPen(pen)
            if progress > 0.5:
                painter.drawEllipse(center, 3, 3)
        
        elif "height" in points and "edges" not in points:
            pen = QPen(QColor(255, 100, 0), 2)
            painter.setPen(pen)
            current_apex = QPoint(cx, center.y() + (apex.y() - center.y()) * progress)
            painter.drawLine(center, current_apex)
        
        elif "edges" in points:
            pen = QPen(QColor(0, 150, 0), 3)
            painter.setPen(pen)
            for i, point in enumerate(base_points):
                if progress > i * 0.25:
                    line_progress = min(1.0, (progress - i * 0.25) * 4)
                    current_x = point.x() + (apex.x() - point.x()) * line_progress
                    current_y = point.y() + (apex.y() - point.y()) * line_progress
                    painter.drawLine(point, QPoint(int(current_x), int(current_y)))
    
    def draw_prism_completed(self, painter, cx, cy, size, points):
        """Рисование завершенных шагов призмы"""
        front_triangle = [
            QPoint(cx, cy - size),
            QPoint(cx - size, cy + size),
            QPoint(cx + size, cy + size)
        ]
        offset = size * 1.2
        back_triangle = [QPoint(p.x() + offset, p.y()) for p in front_triangle]

        pen = QPen(QColor(0, 0, 0), 2)
        painter.setPen(pen)
        
        if "front_triangle" in points:
            painter.drawPolygon(*front_triangle)
        if "back_lines" in points:
            for point in front_triangle:
                painter.drawLine(point, QPoint(point.x() + offset, point.y()))
        if "back_triangle" in points:
            painter.drawPolygon(*back_triangle)
        if "sides" in points:
            for i in range(3):
                painter.drawLine(front_triangle[i], back_triangle[i])
    
    def draw_prism(self, painter, cx, cy, size, points, progress):
        """Рисование призмы с анимацией"""
        front_triangle = [
            QPoint(cx, cy - size),
            QPoint(cx - size, cy + size),
            QPoint(cx + size, cy + size)
        ]
        offset = size * 1.2
        back_triangle = [QPoint(p.x() + offset, p.y()) for p in front_triangle]
        
        if "front_triangle" in points and not any(p in points for p in ["back_lines", "back_triangle", "sides"]):
            alpha = int(255 * progress)
            pen = QPen(QColor(0, 100, 255, alpha), 3)
            painter.setPen(pen)
            painter.drawPolygon(*front_triangle)
        
        elif "back_lines" in points and "back_triangle" not in points and "sides" not in points:
            pen = QPen(QColor(255, 100, 0), 2)
            pen.setStyle(Qt.DashLine)
            painter.setPen(pen)
            for point in front_triangle:
                end_x = point.x() + offset * progress
                painter.drawLine(point.x(), point.y(), end_x, point.y())
        
        elif "back_triangle" in points and "sides" not in points:
            pen = QPen(QColor(0, 150, 0), 3)
            painter.setPen(pen)
            self.draw_animated_polygon(painter, back_triangle, progress)
        
        elif "sides" in points:
            pen = QPen(QColor(150, 0, 150), 3)
            painter.setPen(pen)
            for i in range(3):
                if progress > i * 0.33:
                    line_progress = min(1.0, (progress - i * 0.33) * 3)
                    end_x = front_triangle[i].x() + (back_triangle[i].x() - front_triangle[i].x()) * line_progress
                    end_y = front_triangle[i].y() + (back_triangle[i].y() - front_triangle[i].y()) * line_progress
                    painter.drawLine(front_triangle[i], QPoint(int(end_x), int(end_y)))
    
    def draw_sphere_completed(self, painter, cx, cy, size, points):
        """Рисование завершенных шагов шара"""
        pen = QPen(QColor(0, 0, 0), 2)
        painter.setPen(pen)
        
        if "circle" in points:
            painter.drawEllipse(QPoint(cx, cy), int(size), int(size))
        if "ellipse" in points:
            pen = QPen(QColor(100, 100, 100), 1)
            painter.setPen(pen)
            painter.drawEllipse(QPoint(cx, cy), int(size * 0.4), int(size))
        if "highlight" in points:
            pen = QPen(QColor(200, 200, 200), 2)
            painter.setPen(pen)
            painter.drawEllipse(QPoint(int(cx - size * 0.3), int(cy - size * 0.3)), 
                              int(size * 0.1), int(size * 0.1))
        if "shadows" in points:
            for i in range(3):
                shadow_radius = size * (1 - i * 0.2)
                pen = QPen(QColor(100, 100, 100, 100 - i * 30), 1)
                painter.setPen(pen)
                painter.drawEllipse(QPoint(cx, cy), int(shadow_radius), int(shadow_radius))
    
    def draw_sphere(self, painter, cx, cy, size, points, progress):
        """Рисование шара с анимацией"""
        if "circle" in points and not any(p in points for p in ["ellipse", "highlight", "shadows"]):
            alpha = int(255 * progress)
            pen = QPen(QColor(0, 100, 255, alpha), 3)
            painter.setPen(pen)

            radius = size * progress
            painter.drawEllipse(QPoint(cx, cy), int(radius), int(radius))
        
        elif "ellipse" in points and "highlight" not in points and "shadows" not in points:
            alpha = int(255 * progress)
            pen = QPen(QColor(100, 100, 100, alpha), 1)
            painter.setPen(pen)
            ellipse_width = size * 0.4 * progress
            painter.drawEllipse(QPoint(cx, cy), int(ellipse_width), int(size))
        
        elif "highlight" in points and "shadows" not in points:
            alpha = int(255 * progress)
            pen = QPen(QColor(200, 200, 200, alpha), 2)
            painter.setPen(pen)
            highlight_size = size * 0.1 * progress
            painter.drawEllipse(QPoint(int(cx - size * 0.3), int(cy - size * 0.3)), 
                              int(highlight_size), int(highlight_size))
        
        elif "shadows" in points:
            for i in range(3):
                if progress > i * 0.33:
                    shadow_progress = min(1.0, (progress - i * 0.33) * 3)
                    shadow_radius = size * (1 - i * 0.2) * shadow_progress
                    alpha = int((100 - i * 30) * shadow_progress)
                    pen = QPen(QColor(100, 100, 100, alpha), 1)
                    painter.setPen(pen)
                    painter.drawEllipse(QPoint(cx, cy), int(shadow_radius), int(shadow_radius))
    
    def draw_animated_polygon(self, painter, points, progress):
        """Анимированное рисование многоугольника"""
        if progress >= 1.0:
            painter.drawPolygon(*points)
        else:
            num_points = len(points)
            for i in range(num_points):
                start_point = points[i]
                end_point = points[(i + 1) % num_points]
                if progress > i / num_points:
                    line_progress = min(1.0, (progress - i / num_points) * num_points)
                    current_x = start_point.x() + (end_point.x() - start_point.x()) * line_progress
                    current_y = start_point.y() + (end_point.y() - start_point.y()) * line_progress
                    painter.drawLine(start_point, QPoint(int(current_x), int(current_y)))

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Учимся рисовать фигуры")
    
    window = DrawingTutorial()
    window.show()
    
    sys.exit(app.exec_())

if name == "main":
    main()
