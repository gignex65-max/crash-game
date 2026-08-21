import hashlib
import hmac
import math
import random
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label


class CrashGameUI(BoxLayout):

  def __init__(self, **kwargs):
    super().__init__(orientation="vertical", padding=15, spacing=15, **kwargs)

    # ১. হিস্ট্রি বার
    history_box = BoxLayout(
        orientation="vertical", size_hint=(1, 0.25), spacing=5
    )

    history_title = Label(
        text="LAST 10 MULTIPLIERS HISTORY",
        font_size="13sp",
        bold=True,
        color=(0.7, 0.7, 0.7, 1),
        size_hint=(1, 0.3),
    )
    history_box.add_widget(history_title)

    self.history_bar = BoxLayout(
        orientation="horizontal", spacing=4, size_hint=(1, 0.7)
    )
    history_box.add_widget(self.history_bar)
    self.add_widget(history_box)

    # ২. কারেন্ট স্ট্যাটাস এবং ডিসপ্লে
    self.status_label = Label(
        text="READY TO LAUNCH",
        font_size="20sp",
        bold=True,
        color=(1, 1, 1, 1),
        size_hint=(1, 0.15),
    )
    self.add_widget(self.status_label)

    self.multiplier_label = Label(
        text="1.00x",
        font_size="52sp",
        bold=True,
        color=(0.2, 1, 0.3, 1),
        size_hint=(1, 0.35),
    )
    self.add_widget(self.multiplier_label)

    # ৩. কন্ট্রোল বাটন
    self.start_btn = Button(
        text="START ROCKET",
        font_size="20sp",
        bold=True,
        size_hint=(1, 0.25),
        background_color=(0, 0.6, 1, 1),
    )
    self.start_btn.bind(on_press=self.start_game)
    self.add_widget(self.start_btn)

    self.current_mult = 1.00
    self.target_mult = 1.00
    self.history_list = []

  def generate_crash_point(self):
    server_seed = str(random.randint(100000, 999999))
    client_seed = "user_seed_123"
    nonce = str(random.randint(1, 1000))

    message = f"{client_seed}:{nonce}".encode("utf-8")
    hmac_obj = hmac.new(server_seed.encode("utf-8"), message, hashlib.sha256)
    hex_hash = hmac_obj.hexdigest()

    int_val = int(hex_hash[:8], 16)

    if int_val % 33 == 0:
      return 1.00

    max_val = 2**32 - 1
    raw_multiplier = (max_val / (max_val - int_val)) * 0.96
    return max(1.00, math.floor(raw_multiplier * 100) / 100)

  def start_game(self, instance):
    self.start_btn.disabled = True
    self.current_mult = 1.00
    self.target_mult = self.generate_crash_point()

    self.status_label.text = "FLYING..."
    self.status_label.color = (1, 0.8, 0, 1)
    self.multiplier_label.color = (0.2, 1, 0.3, 1)

    Clock.schedule_interval(self.update_multiplier, 0.04)

  def update_multiplier(self, dt):
    if self.current_mult < self.target_mult:
      increment = 0.02 + (self.current_mult * 0.015)
      self.current_mult += increment
      self.multiplier_label.text = f"{self.current_mult:.2f}x"
    else:
      Clock.unschedule(self.update_multiplier)
      final_val = f"{self.target_mult:.2f}x"

      self.multiplier_label.text = final_val
      self.multiplier_label.color = (1, 0.2, 0.2, 1)
      self.status_label.text = "FLEW AWAY (CRASHED)"
      self.status_label.color = (1, 0.2, 0.2, 1)

      self.update_history(final_val, self.target_mult)
      self.start_btn.disabled = False

  def update_history(self, val_str, raw_num):
    self.history_list.insert(0, (val_str, raw_num))
    if len(self.history_list) > 10:
      self.history_list.pop()

    self.history_bar.clear_widgets()

    for item, raw_val in self.history_list:
      # বড় গুণকের ব্যাকগ্রাউন্ড কালার টেক্সট কালারে সেট করা
      t_color = (
          (0.8, 0.4, 1, 1) if raw_val >= 10.0 else (0.8, 0.8, 0.8, 1)
      )

      lbl = Label(
          text=item,
          font_size="11sp",
          bold=True,
          color=t_color,
          size_hint=(0.1, 1),
      )
      self.history_bar.add_widget(lbl)


class CrashApp(App):

  def build(self):
    return CrashGameUI()


if __name__ == "__main__":
  CrashApp().run()
