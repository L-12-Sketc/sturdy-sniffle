"""
发射率反解计算器（Kivy 纯原生版）
彻底去除了 numpy 依赖，改用 math 库，打包 100% 成功。
"""
import math
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.popup import Popup
from kivy.core.window import Window
from kivy.core.text import LabelBase

# 中文字体
LabelBase.register(name="ChineseFont", fn_regular="simsun.ttc")

class MyLabel(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.font_name = "ChineseFont"

# 物理常数
H = 6.62607015e-34
C = 299792458.0
K_B = 1.380649e-23

def planck_lambda(lambda_m, T):
    if T <= 0 or lambda_m <= 0:
        return 0.0
    exponent = H * C / (lambda_m * K_B * T)
    if exponent > 700:
        return 0.0
    return (2 * H * C**2) / (lambda_m**5) / (math.exp(exponent) - 1)

def planck_band_integral(l1_um, l2_um, T, n=400):
    l1 = l1_um * 1e-6
    l2 = l2_um * 1e-6
    step = (l2 - l1) / n
    total = 0.0
    for i in range(n + 1):
        lam = l1 + i * step
        val = planck_lambda(lam, T)
        if i == 0 or i == n:
            total += val
        else:
            total += 2 * val
    return total * step / 2.0

BANDS = {
    "8-14 μm (常用)": (8.0, 14.0),
    "7-18 μm (宽波段)": (7.0, 18.0),
}

class EmissivityRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=12, spacing=10, **kwargs)

        self.add_widget(MyLabel(
            text="发射率计算器（亮温输入）",
            font_size="20sp",
            size_hint_y=None,
            height="44dp",
            bold=True,
        ))

        type_row = BoxLayout(size_hint_y=None, height="44dp", spacing=8)
        type_row.add_widget(MyLabel(text="波长类型:", size_hint_x=0.35))
        self.btn_single = ToggleButton(text="单波段", group="wave", state="down", font_name="ChineseFont")
        self.btn_wide = ToggleButton(text="宽波段", group="wave", font_name="ChineseFont")
        self.btn_single.bind(on_release=self.on_wave_type_change)
        self.btn_wide.bind(on_release=self.on_wave_type_change)
        type_row.add_widget(self.btn_single)
        type_row.add_widget(self.btn_wide)
        self.add_widget(type_row)

        self.single_row = BoxLayout(size_hint_y=None, height="44dp", spacing=8)
        self.single_row.add_widget(MyLabel(text="波长 (μm):", size_hint_x=0.35))
        self.single_entry = TextInput(text="10", multiline=False, input_filter="float", font_name="ChineseFont")
        self.single_row.add_widget(self.single_entry)
        self.add_widget(self.single_row)

        self.wide_row = BoxLayout(size_hint_y=None, height="44dp", spacing=8)
        self.wide_row.add_widget(MyLabel(text="波段选择:", size_hint_x=0.35))
        self.wide_combo = Spinner(text="8-14 μm (常用)", values=list(BANDS.keys()), font_name="ChineseFont")
        self.wide_row.add_widget(self.wide_combo)
        self.add_widget(self.wide_row)
        self.wide_row.opacity = 0
        self.wide_row.disabled = True

        self.tset_entry = self._add_input_row("目标温度 T_set (℃):", "100")
        self.tamb_entry = self._add_input_row("环境温度 T_amb (℃):", "25")
        self.Tr_entry = self._add_input_row("实测辐射温度 T_r (℃):", "90")

        self.calc_btn = Button(
            text="计算发射率",
            size_hint_y=None,
            height="52dp",
            font_size="18sp",
            font_name="ChineseFont",
            background_color=(0.2, 0.6, 0.9, 1),
        )
        self.calc_btn.bind(on_release=self.calculate)
        self.add_widget(self.calc_btn)

        self.result_label = MyLabel(
            text="发射率 ε = ---",
            font_size="24sp",
            bold=True,
            size_hint_y=None,
            height="60dp",
        )
        self.add_widget(self.result_label)

        self.detail_label = MyLabel(
            text="",
            font_size="13sp",
            halign="center",
            valign="middle",
        )
        self.detail_label.bind(size=self.detail_label.setter("text_size"))
        self.add_widget(self.detail_label)

        self.on_wave_type_change()

    def _add_input_row(self, label_text, default):
        row = BoxLayout(size_hint_y=None, height="44dp", spacing=8)
        row.add_widget(MyLabel(text=label_text, size_hint_x=0.45))
        entry = TextInput(text=default, multiline=False, input_filter="float", font_name="ChineseFont")
        row.add_widget(entry)
        self.add_widget(row)
        return entry

    def on_wave_type_change(self, *args):
        if self.btn_single.state == "down":
            self.single_row.opacity = 1
            self.single_row.disabled = False
            self.wide_row.opacity = 0
            self.wide_row.disabled = True
        else:
            self.single_row.opacity = 0
            self.single_row.disabled = True
            self.wide_row.opacity = 1
            self.wide_row.disabled = False

    def _radiance_at_T(self, T):
        if self.btn_single.state == "down":
            lambda_um = float(self.single_entry.text)
            if lambda_um <= 0:
                raise ValueError("波长必须为正数")
            return planck_lambda(lambda_um * 1e-6, T)
        else:
            l1, l2 = BANDS[self.wide_combo.text]
            return planck_band_integral(l1, l2, T)

    def calculate(self, *args):
        try:
            T_set_C = float(self.tset_entry.text)
            T_amb_C = float(self.tamb_entry.text)
            T_r_C = float(self.Tr_entry.text)
        except ValueError:
            self._popup("输入错误", "温度必须为数字")
            return

        T_set = T_set_C + 273.15
        T_amb = T_amb_C + 273.15
        T_r = T_r_C + 273.15

        try:
            L_set = self._radiance_at_T(T_set)
            L_amb = self._radiance_at_T(T_amb)
            L_r = self._radiance_at_T(T_r)

            denom = L_set - L_amb
            if abs(denom) < 1e-30:
                raise RuntimeError("目标温度与环境温度辐射值几乎相等，无法反解发射率")

            eps = (L_r - L_amb) / denom

            if eps < 0 or eps > 1:
                self.result_label.text = f"发射率 ε = {eps:.4f}\n(超出 0~1 范围)"
                self.result_label.color = (1, 0.4, 0.4, 1)
            else:
                self.result_label.text = f"发射率 ε = {eps:.4f}"
                self.result_label.color = (1, 1, 1, 1)

            self.detail_label.text = (
                f"L(T_set) = {L_set:.4e}\n"
                f"L(T_amb) = {L_amb:.4e}\n"
                f"L(T_r)   = {L_r:.4e}"
            )
        except Exception as e:
            self._popup("计算错误", str(e))

    def _popup(self, title, msg):
        popup = Popup(
            title=title,
            content=MyLabel(text=msg),
            size_hint=(0.8, 0.35),
        )
        popup.open()

class EmissivityApp(App):
    def build(self):
        self.title = "发射率计算器"
        Window.size = (420, 720)
        return EmissivityRoot()

if __name__ == "__main__":
    EmissivityApp().run()
