#  Qt Style Sheet 完整教程

_作者:LCM_MC_

# #  📖 目录

1. [什么是QSS](# 什么是qss)
2. [基本语法规则](# 基本语法规则)
3. [选择器类型](# 选择器类型)
4. [属性大全](# 属性大全)
5. [子控件控制](# 子控件控制)
6. [伪状态](# 伪状态)
7. [冲突与优先级](# 冲突与优先级)
8. [高级技巧](# 高级技巧)
9. [完整示例](# 完整示例)

---

# #  什么是QSS

**QSS（Qt Style Sheet）** 是Qt框架中用于美化界面的一种样式表语言。它的语法和CSS非常相似，如果你会CSS，那么学习QSS会非常轻松。

> 💡 **核心概念**：QSS就是给Qt界面"穿衣服"，通过选择器找到目标控件，然后给它设置各种样式属性。

---

# #  基本语法规则

# # #  最简单的规则

```qss
选择器 {
    属性1: 值1;
    属性2: 值2;
}
```

# # #  真实例子

```qss
QPushButton {
    background-color: blue;
    color: white;
    border-radius: 5px;
}
```

> ⚠️ **重要规则**：
> - 每个属性必须以分号 `;` 结尾
> - 属性名和值之间用冒号 `:` 分隔
> - 最后一行的分号可以省略（但建议都写上）

# # #  注释

```qss
/* 这是单行注释 */

/*
   这是多行注释
   可以写很多内容
   包括解释说明
*/
```

> ❌ **不支持** `//` 这种注释方式（虽然某些IDE插件支持高亮，但Qt引擎不识别）

---

# #  选择器类型

# # #  1. 通用选择器 `*`

匹配所有控件。

```qss
* {
    font-family: "Microsoft YaHei";
}
```

# # #  2. 类型选择器

直接使用类名匹配该类型的所有控件。

```qss
QPushButton {
    background-color: # 3498db;
}

QLabel {
    color: # 2c3e50;
}
```

# # #  3. 类选择器 `.类名`

匹配特定类的所有子类（包括派生类）。

```qss
.QPushButton {  /* 注意前面的点 */
    border: 1px solid gray;
}
```

> 💡 **区别**：`QPushButton` 只匹配 `QPushButton` 本身，`.QPushButton` 匹配 `QPushButton` 及其所有子类（如 `QToolButton`）。

# # #  4. ID选择器 `# objectName`

匹配设置了 `objectName` 的特定控件。

```qss
# saveButton {
    background-color: green;
}

# cancelButton {
    background-color: red;
}
```

在代码中设置：
```python
button.setObjectName("saveButton")
```

# # #  5. 后代选择器

匹配某个容器内部的所有指定控件。

```qss
QDialog QPushButton {
    /* 只匹配QDialog内部的QPushButton */
    min-width: 80px;
}

QGroupBox QLineEdit {
    /* 只匹配QGroupBox内部的QLineEdit */
    background-color: # f0f0f0;
}
```

# # #  6. 子选择器 `>`

只匹配直接子控件，不匹配孙控件。

```qss
QTabWidget > QWidget {
    /* 只匹配QTabWidget的直接子QWidget */
    background-color: white;
}
```

# # #  7. 属性选择器 `[属性="值"]`

根据控件的属性值进行匹配。

```qss
QPushButton[flat="false"] {
    border: 1px solid # ccc;
}

QLineEdit[echoMode="2"] {
    /* 匹配密码模式的输入框 */
    background-color: # fff5f5;
}
```

# # #  8. 多选择器组合

```qss
QPushButton, QToolButton {
    /* 同时匹配两种按钮 */
    padding: 5px 10px;
}

QDialog QPushButton, QDialog QToolButton {
    /* 匹配QDialog内的两种按钮 */
    min-width: 80px;
}
```

---

# #  属性大全

# # #  背景相关

| 属性 | 说明 | 示例 |
|------|------|------|
| `background-color` | 背景颜色 | `background-color: # 3498db;` |
| `background-image` | 背景图片 | `background-image: url(:/images/bg.png);` |
| `background-repeat` | 图片重复 | `background-repeat: no-repeat;` |
| `background-position` | 图片位置 | `background-position: center;` |
| `background` | 简写属性 | `background: # 3498db url(bg.png) no-repeat;` |

# # #  边框相关

| 属性 | 说明 | 示例 |
|------|------|------|
| `border` | 边框简写 | `border: 2px solid # 2c3e50;` |
| `border-width` | 边框宽度 | `border-width: 1px;` |
| `border-style` | 边框样式 | `border-style: solid/dashed/dotted/none;` |
| `border-color` | 边框颜色 | `border-color: # e74c3c;` |
| `border-radius` | 圆角 | `border-radius: 5px;` |
| `border-top/right/bottom/left` | 单边边框 | `border-top: 1px solid # ccc;` |

# # #  文字相关

| 属性 | 说明 | 示例 |
|------|------|------|
| `color` | 文字颜色 | `color: # ecf0f1;` |
| `font-family` | 字体 | `font-family: "微软雅黑", Arial;` |
| `font-size` | 字号 | `font-size: 12pt;` / `font-size: 14px;` |
| `font-weight` | 粗细 | `font-weight: bold;` |
| `font-style` | 样式 | `font-style: italic;` |
| `font` | 简写属性 | `font: bold 12pt "微软雅黑";` |

# # #  尺寸与间距

| 属性 | 说明 | 示例 |
|------|------|------|
| `width` | 宽度 | `width: 100px;` |
| `height` | 高度 | `height: 30px;` |
| `min-width/max-width` | 最小/最大宽度 | `min-width: 80px;` |
| `min-height/max-height` | 最小/最大高度 | `min-height: 25px;` |
| `padding` | 内边距 | `padding: 5px 10px;` |
| `padding-top/right/bottom/left` | 单边内边距 | `padding-left: 15px;` |
| `margin` | 外边距 | `margin: 3px;` |
| `margin-top/right/bottom/left` | 单边外边距 | `margin-top: 5px;` |
| `spacing` | 间距 | `spacing: 4px;` |

# # #  其他常用属性

| 属性 | 说明 | 示例 |
|------|------|------|
| `opacity` | 透明度（0-1） | `opacity: 0.5;` |
| `text-align` | 文字对齐 | `text-align: center/left/right;` |
| `image` | 图片 | `image: url(:/icons/icon.png);` |
| `icon-size` | 图标大小 | `icon-size: 16px 16px;` |
| `outline` | 轮廓线 | `outline: none;` |
| `selection-background-color` | 选中背景 | `selection-background-color: # 3498db;` |
| `selection-color` | 选中文字颜色 | `selection-color: white;` |
| `alternate-background-color` | 交替行颜色 | `alternate-background-color: # f7f7f7;` |

---

# #  子控件控制

子控件是控件内部的可样式化部分，用双冒号 `::` 表示。

# # #  常见子控件

# # # #  QComboBox

```qss
QComboBox {
    /* 主控件样式 */
    padding: 5px 25px 5px 10px;
}

QComboBox::drop-down {
    /* 下拉按钮 */
    border: none;
    width: 20px;
}

QComboBox::down-arrow {
    /* 下拉箭头 */
    image: url(:/icons/arrow_down.png);
    width: 12px;
    height: 12px;
}

QComboBox QAbstractItemView {
    /* 下拉列表 */
    background-color: white;
    border: 1px solid # ccc;
    selection-background-color: # 3498db;
}
```

# # # #  QCheckBox / QRadioButton

```qss
QCheckBox {
    spacing: 8px;  /* 文字与指示器的间距 */
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 3px;
    border: 2px solid # bdc3c7;
}

QCheckBox::indicator:checked {
    background-color: # 3498db;
    border-color: # 3498db;
    image: url(:/icons/check.png);
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 9px;  /* 圆形 */
    border: 2px solid # bdc3c7;
}

QRadioButton::indicator:checked {
    background-color: # 3498db;
    border-color: # 3498db;
}
```

# # # #  QSpinBox / QDoubleSpinBox

```qss
QSpinBox {
    padding-right: 15px;
}

QSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    background-color: # ecf0f1;
    border: none;
    border-left: 1px solid # bdc3c7;
    border-bottom: 1px solid # bdc3c7;
    width: 16px;
    height: 10px;
}

QSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    background-color: # ecf0f1;
    border: none;
    border-left: 1px solid # bdc3c7;
    border-top: 1px solid # bdc3c7;
    width: 16px;
    height: 10px;
}

QSpinBox::up-arrow {
    image: url(:/icons/arrow_up.png);
    width: 8px;
    height: 8px;
}

QSpinBox::down-arrow {
    image: url(:/icons/arrow_down.png);
    width: 8px;
    height: 8px;
}
```

# # # #  QScrollBar

```qss
/* 垂直滚动条 */
QScrollBar:vertical {
    background-color: # ecf0f1;
    width: 12px;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background-color: # bdc3c7;
    border-radius: 6px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background-color: # 95a5a6;
}

/* 水平滚动条 */
QScrollBar:horizontal {
    background-color: # ecf0f1;
    height: 12px;
    border-radius: 6px;
}

QScrollBar::handle:horizontal {
    background-color: # bdc3c7;
    border-radius: 6px;
    min-width: 20px;
}

QScrollBar::handle:horizontal:hover {
    background-color: # 95a5a6;
}

/* 隐藏滚动条两端的按钮 */
QScrollBar::add-line, QScrollBar::sub-line {
    height: 0px;
    width: 0px;
}
```

# # # #  QSlider

```qss
QSlider::groove:horizontal {
    height: 6px;
    background-color: # ecf0f1;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background-color: # 3498db;
    border-radius: 3px;
}

QSlider::add-page:horizontal {
    background-color: # ecf0f1;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background-color: # 2980b9;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}

QSlider::handle:horizontal:hover {
    background-color: # 3498db;
}
```

# # # #  QProgressBar

```qss
QProgressBar {
    background-color: # ecf0f1;
    border: 1px solid # bdc3c7;
    border-radius: 3px;
    text-align: center;
    color: # 2c3e50;
}

QProgressBar::chunk {
    background-color: # 3498db;
    border-radius: 2px;
}
```

# # # #  QTabBar

```qss
QTabWidget::pane {
    border: 1px solid # bdc3c7;
    background-color: white;
}

QTabBar::tab {
    background-color: # ecf0f1;
    padding: 8px 15px;
    margin-right: 2px;
    border: 1px solid # bdc3c7;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: white;
    border-bottom: 1px solid white;
}

QTabBar::tab:hover {
    background-color: # d5dbdb;
}

QTabBar::tab:!selected {
    margin-top: 2px;  /* 未选中的标签稍微下沉 */
}
```

# # # #  QMenu

```qss
QMenu {
    background-color: white;
    border: 1px solid # bdc3c7;
    padding: 4px 0px;
}

QMenu::item {
    padding: 5px 30px 5px 20px;
}

QMenu::item:selected {
    background-color: # 3498db;
    color: white;
}

QMenu::item:disabled {
    color: # 95a5a6;
}

QMenu::separator {
    height: 1px;
    background-color: # bdc3c7;
    margin: 4px 10px;
}
```

# # #  子控件位置控制

```qss
/* 控制子控件的位置 */
QSpinBox::up-button {
    subcontrol-origin: border;      /* 相对于边框定位 */
    subcontrol-position: top right;  /* 位于右上角 */
}
```

常用位置值：
- `top` / `bottom` / `left` / `right`
- `top left` / `top right` / `bottom left` / `bottom right`
- `center`

---

## 伪状态

伪状态用冒号 `:` 表示，用于描述控件的不同状态。

### 常用伪状态

| 伪状态 | 说明 | 示例 |
|--------|------|------|
| `:hover` | 鼠标悬停 | `QPushButton:hover { color: red; }` |
| `:pressed` | 按下状态 | `QPushButton:pressed { background: #2980b9; }` |
| `:checked` | 选中状态 | `QCheckBox:checked { color: green; }` |
| `:unchecked` | 未选中状态 | `QCheckBox:unchecked { color: gray; }` |
| `:disabled` | 禁用状态 | `QPushButton:disabled { color: #999; }` |
| `:enabled` | 启用状态 | `QPushButton:enabled { color: black; }` |
| `:focus` | 获得焦点 | `QLineEdit:focus { border: 2px solid blue; }` |
| `:selected` | 被选中 | `QListWidget::item:selected { background: blue; }` |
| `:active` | 窗口激活 | `QMainWindow:active { border: none; }` |
| `:inactive` | 窗口非激活 | `QMainWindow:inactive { opacity: 0.9; }` |
| `:open` | 打开状态 | `QComboBox:open { background: white; }` |
| `:closed` | 关闭状态 | `QTreeWidget::branch:closed { image: url(close.png); }` |
| `:indeterminate` | 半选状态 | `QCheckBox:indeterminate { background: gray; }` |
| `:default` | 默认按钮 | `QPushButton:default { border: 2px solid blue; }` |
| `:horizontal` | 水平方向 | `QScrollBar:horizontal { height: 12px; }` |
| `:vertical` | 垂直方向 | `QScrollBar:vertical { width: 12px; }` |
| `:top` / `:bottom` | 顶部/底部 | `QTabBar::tab:top { ... }` |

### 状态组合

```qss
/* 同时满足多个状态 */
QPushButton:hover:checked {
    background-color: #2980b9;
}

QCheckBox:hover:!checked {
    /* 悬停且未选中 */
    border-color: #3498db;
}

/* 在不同状态下的不同样式 */
QPushButton {
    background-color: #3498db;
    color: white;
}

QPushButton:hover {
    background-color: #2980b9;
}

QPushButton:pressed {
    background-color: #1f618d;
}

QPushButton:disabled {
    background-color: #bdc3c7;
    color: #7f8c8d;
}
```

### 否定状态

使用 `!` 表示否定。

```qss
/* 非选中的标签 */
QTabBar::tab:!selected {
    background-color: #ecf0f1;
}

/* 非激活窗口中的选中项 */
QListWidget::item:selected:!active {
    background-color: #d5dbdb;
}
```

---

## 冲突与优先级

### 优先级规则

当多个规则匹配同一个控件时，按以下优先级决定：

1. **特殊性**（权重）
2. **声明顺序**（后声明的覆盖先声明的）
3. **重要性**（`!important`）

### 权重计算

| 选择器类型 | 权重值 | 示例 |
|-----------|--------|------|
| ID选择器 | 100 | `#saveButton` |
| 属性选择器 / 类选择器 | 10 | `[flat="true"]` / `.QPushButton` |
| 类型选择器 | 1 | `QPushButton` |
| 通配选择器 | 0 | `*` |

```qss
/* 权重值: 100 */
#saveButton {
    background-color: green;
}

/* 权重值: 1 */
QPushButton {
    background-color: red;  /* 会被上面的覆盖 */
}

/* 权重值: 11 (类型1 + 属性10) */
QPushButton[flat="false"] {
    background-color: blue; /* 不会被ID选择器覆盖，因为是不同控件 */
}
```

### 子选择器与后代选择器的区别

```qss
/* 后代选择器：匹配所有后代 */
QDialog QPushButton {
    background: red;  /* 权重: 2 */
}

/* 子选择器：只匹配直接子 */
QDialog > QPushButton {
    background: blue;  /* 权重: 2，但更具体 */
}

/* 如果同时存在，后声明的覆盖先声明的 */
```

### 使用 !important

```qss
QPushButton {
    color: red !important;  /* 强制使用，不受其他规则影响 */
}
```

> ⚠️ **谨慎使用** `!important`，过度使用会导致样式难以维护。

---

## 高级技巧

### 1. 使用属性值进行精确匹配

```qss
/* 在代码中设置属性 */
button.setProperty("importance", "high");
```

```qss
/* 在QSS中匹配 */
QPushButton[importance="high"] {
    background-color: #e74c3c;
    font-weight: bold;
}

QPushButton[importance="normal"] {
    background-color: #3498db;
}
```

### 2. 动态切换主题

```python
# 加载不同的QSS文件
def switch_theme(theme_name):
    with open(f"themes/{theme_name}.qss", "r") as f:
        app.setStyleSheet(f.read())
```

### 3. 图标颜色自动适配

```qss
QToolButton {
    color: #2c3e50;
}

QToolButton:disabled {
    color: #95a5a6;
}

/* 使用SVG图标时，颜色会自动跟随文字颜色 */
```

### 4. 圆角与阴影效果

```qss
QWidget {
    border-radius: 10px;
    background-color: white;
}

/* QSS本身不支持阴影，但可以通过嵌套控件模拟 */
QFrame#shadowFrame {
    background-color: rgba(0,0,0,0.1);
    border-radius: 10px;
}

QFrame#contentFrame {
    background-color: white;
    border-radius: 10px;
    margin: 5px;  /* 通过margin制造阴影效果 */
}
```

### 5. 渐变背景

```qss
/* 线性渐变 */
QPushButton {
    background: qlineargradient(
        x1: 0, y1: 0, x2: 0, y2: 1,
        stop: 0 #3498db,
        stop: 1 #2980b9
    );
}

/* 径向渐变 */
QWidget {
    background: qradialgradient(
        cx: 0.5, cy: 0.5, radius: 0.5,
        stop: 0 white,
        stop: 1 #ecf0f1
    );
}

/* 圆锥渐变（Qt 5.7+） */
QWidget {
    background: qconicalgradient(
        cx: 0.5, cy: 0.5, angle: 0,
        stop: 0 #e74c3c,
        stop: 0.25 #f1c40f,
        stop: 0.5 #2ecc71,
        stop: 0.75 #3498db,
        stop: 1 #9b59b6
    );
}
```

### 6. 透明度与RGBA

```qss
QWidget {
    background-color: rgba(52, 152, 219, 0.5);  /* 半透明蓝色 */
}

QPushButton {
    background-color: #3498db;
    opacity: 0.8;  /* 整体透明度 */
}
```

### 7. 自定义属性绑定

```qss
/* 定义不同风格的按钮 */
QPushButton[type="primary"] {
    background-color: #3498db;
    color: white;
}

QPushButton[type="success"] {
    background-color: #2ecc71;
    color: white;
}

QPushButton[type="danger"] {
    background-color: #e74c3c;
    color: white;
}
```

```python
# 在代码中设置
button1.setProperty("type", "primary")
button2.setProperty("type", "success")
button3.setProperty("type", "danger")
```

### 8. 调试技巧

```python
# 在运行时打印当前样式
print(widget.styleSheet())

# 使用Qt Inspector查看样式应用情况
# 运行：designer.exe，使用"样式检查"功能
```

---

## 完整示例

### 现代扁平化主题

```qss
/* ========== 基础设置 ========== */
QWidget {
    background-color: #f8f9fa;
    color: #2c3e50;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 10pt;
    selection-background-color: #3498db;
    selection-color: white;
}

/* ========== 按钮 ========== */
QPushButton {
    background-color: #ecf0f1;
    border: 1px solid #bdc3c7;
    border-radius: 4px;
    padding: 6px 16px;
    color: #2c3e50;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #d5dbdb;
    border-color: #95a5a6;
}

QPushButton:pressed {
    background-color: #bdc3c7;
}

QPushButton[type="primary"] {
    background-color: #3498db;
    border-color: #2980b9;
    color: white;
}

QPushButton[type="primary"]:hover {
    background-color: #2980b9;
}

QPushButton[type="primary"]:pressed {
    background-color: #1f618d;
}

QPushButton[type="success"] {
    background-color: #2ecc71;
    border-color: #27ae60;
    color: white;
}

QPushButton[type="danger"] {
    background-color: #e74c3c;
    border-color: #c0392b;
    color: white;
}

/* ========== 输入框 ========== */
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: white;
    border: 1px solid #bdc3c7;
    border-radius: 4px;
    padding: 6px 10px;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #3498db;
    box-shadow: 0 0 5px rgba(52, 152, 219, 0.3);
}

/* ========== 组合框 ========== */
QComboBox {
    background-color: white;
    border: 1px solid #bdc3c7;
    border-radius: 4px;
    padding: 5px 25px 5px 10px;
    min-height: 22px;
}

QComboBox:hover {
    border-color: #95a5a6;
}

QComboBox:focus {
    border-color: #3498db;
}

QComboBox::drop-down {
    border: none;
    width: 25px;
}

QComboBox::down-arrow {
    image: url(:/icons/chevron-down.svg);
    width: 10px;
    height: 10px;
}

QComboBox QAbstractItemView {
    background-color: white;
    border: 1px solid #bdc3c7;
    selection-background-color: #3498db;
    selection-color: white;
    padding: 4px;
}

/* ========== 复选框和单选按钮 ========== */
QCheckBox, QRadioButton {
    spacing: 8px;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 3px;
    border: 2px solid #bdc3c7;
    background-color: white;
}

QCheckBox::indicator:hover, QRadioButton::indicator:hover {
    border-color: #95a5a6;
}

QCheckBox::indicator:checked {
    background-color: #3498db;
    border-color: #3498db;
    image: url(:/icons/check-white.svg);
}

QRadioButton::indicator {
    border-radius: 9px;
}

QRadioButton::indicator:checked {
    background-color: #3498db;
    border-color: #3498db;
}

/* ========== 滚动条 ========== */
QScrollBar:vertical {
    background-color: #ecf0f1;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #bdc3c7;
    border-radius: 5px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background-color: #95a5a6;
}

QScrollBar:horizontal {
    background-color: #ecf0f1;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #bdc3c7;
    border-radius: 5px;
    min-width: 20px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #95a5a6;
}

QScrollBar::add-line, QScrollBar::sub-line {
    height: 0px;
    width: 0px;
}

/* ========== 进度条 ========== */
QProgressBar {
    background-color: #ecf0f1;
    border: none;
    border-radius: 4px;
    height: 20px;
    text-align: center;
    color: #2c3e50;
}

QProgressBar::chunk {
    background-color: #3498db;
    border-radius: 4px;
}

/* ========== 滑块 ========== */
QSlider::groove:horizontal {
    height: 4px;
    background-color: #ecf0f1;
    border-radius: 2px;
}

QSlider::sub-page:horizontal {
    background-color: #3498db;
    border-radius: 2px;
}

QSlider::handle:horizontal {
    background-color: #3498db;
    width: 18px;
    height: 18px;
    margin: -7px 0;
    border-radius: 9px;
}

QSlider::handle:horizontal:hover {
    background-color: #2980b9;
}

/* ========== 菜单栏 ========== */
QMenuBar {
    background-color: #ecf0f1;
    border-bottom: 1px solid #bdc3c7;
}

QMenuBar::item {
    padding: 6px 12px;
}

QMenuBar::item:selected {
    background-color: #d5dbdb;
}

/* ========== 菜单 ========== */
QMenu {
    background-color: white;
    border: 1px solid #bdc3c7;
    padding: 4px 0px;
}

QMenu::item {
    padding: 6px 30px 6px 20px;
}

QMenu::item:selected {
    background-color: #3498db;
    color: white;
}

QMenu::separator {
    height: 1px;
    background-color: #ecf0f1;
    margin: 4px 10px;
}

/* ========== 标签页 ========== */
QTabWidget::pane {
    border: 1px solid #bdc3c7;
    background-color: white;
    border-radius: 4px;
}

QTabBar::tab {
    background-color: #ecf0f1;
    border: 1px solid #bdc3c7;
    border-bottom: none;
    padding: 8px 16px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: white;
    border-bottom: 1px solid white;
}

QTabBar::tab:hover {
    background-color: #d5dbdb;
}

/* ========== 表格与列表 ========== */
QTableWidget, QListWidget, QTreeWidget {
    background-color: white;
    border: 1px solid #bdc3c7;
    border-radius: 4px;
    alternate-background-color: #f8f9fa;
}

QTableWidget::item, QListWidget::item, QTreeWidget::item {
    padding: 4px;
}

QTableWidget::item:selected, QListWidget::item:selected, 
QTreeWidget::item:selected {
    background-color: #3498db;
    color: white;
}

QHeaderView::section {
    background-color: #ecf0f1;
    padding: 6px;
    border: 1px solid #bdc3c7;
    font-weight: 600;
}
```

---

## 总结



### 📝 关键要点

1. **语法**：`选择器 { 属性: 值; }`
2. **选择器**：类型、类、ID、属性、后代、子选择器
3. **子控件**：用 `::` 访问控件内部部件
4. **伪状态**：用 `:` 表示不同状态
5. **优先级**：ID > 类/属性 > 类型

### 🎯 最佳实践

- ✅ 使用有意义的 `objectName` 便于样式控制
- ✅ 利用属性选择器创建可复用的样式变体
- ✅ 保持样式表的组织和注释清晰
- ✅ 善用伪状态创造交互反馈
- ✅ 设计时考虑不同DPI的适应性

### 🔧 调试建议

- 使用Qt Designer的样式表编辑器预览
- 在代码中动态打印样式表检查
- 逐步测试，从简单样式开始

---

> 💡 **记住**：QSS的本质是"给控件穿衣服"，理解控件的结构和状态，就能写出漂亮的样式表！

---
更多帮助请前往[Qt官方帮助页面](https://doc.qt.io/qt-6/zh/stylesheet.html)