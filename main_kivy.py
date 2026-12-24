import kivy
from kivy.core.window import Window
from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.graphics import Color, Ellipse
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from yijing import YI_JING_DATA
import action
import random
import sys

global_ans1 = None
global_ans2 = None
global_ans3 = None

FONT_PATH = "NotoSansSC.otf"

class ActionCircle(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = (0, 0, 0, 0)
        self.text = "行动"
        self.font_size = "40sp"
        self.font_name = FONT_PATH
        with self.canvas.before:
            Color(0.1, 0.1, 0.18, 1)
            self.ellipse = Ellipse(pos=self.pos, size=self.size)
            Color(0.8, 0.5, 1, 1)
            self.outline = Ellipse(pos=self.pos, size=self.size)
        self.bind(pos=self.update_canvas, size=self.update_canvas)

    def update_canvas(self, *args):
        self.ellipse.pos = self.pos
        self.ellipse.size = self.size
        self.outline.pos = (self.pos[0] + 5, self.pos[1] + 5)
        self.outline.size = (self.size[0] - 10, self.size[1] - 10)

def ask_question(title_text, question_text, callback):
    box = BoxLayout(orientation='vertical')
    box.add_widget(Label(text=question_text, font_name=FONT_PATH, font_size="18sp"))
    
    btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
    btn_yes = Button(text="是", font_name=FONT_PATH)
    btn_no = Button(text="否", font_name=FONT_PATH)
    
    btn_layout.add_widget(btn_yes)
    btn_layout.add_widget(btn_no)
    box.add_widget(btn_layout)
    
    popup = Popup(title=f"{title_text} (⊙_⊙)?", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
    
    def on_yes(instance):
        popup.dismiss()
        callback(True)
        
    def on_no(instance):
        popup.dismiss()
        callback(False)
        
    btn_yes.bind(on_release=on_yes)
    btn_no.bind(on_release=on_no)
    
    popup.open()

def check_answer_1(ans1):
    global global_ans1
    global_ans1 = ans1
    ask_question("状态探查", "现在有人靠近你吗？", check_answer_2)

def check_answer_2(ans2):
    global global_ans2
    global_ans2 = ans2
    ask_question("状态探查", "你在想远离别人吗？", check_answer_3)

def check_answer_3(ans3):
    global global_ans3
    global_ans3 = ans3
    show_final_result()

def show_final_result():
    inner_gua_info = action.BAGUA.get((global_ans1, global_ans2, global_ans3))
    inner_name = inner_gua_info["name"]

    if random.choice([True, False]):
        top_name = inner_name
        bottom_name = random.choice([v["name"] for k, v in action.BAGUA.items() if v["name"] != inner_name])
    else:
        top_name = random.choice([v["name"] for k, v in action.BAGUA.items() if v["name"] != inner_name])
        bottom_name = inner_name
        
    hexagram_name = action.get_hexagram(bottom_name, top_name)
    res_text = f"上卦：{top_name}\n下卦：{bottom_name}\n\n重卦：【{hexagram_name}】"
        # 获取游戏数据
    correct, shuffled = action.get_sorting_data(hexagram_name)

    box = BoxLayout(orientation='vertical')
    box.add_widget(Label(text=res_text, font_name=FONT_PATH, font_size="20sp"))
    
    # 水平布局用来放左右两个按钮
    btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4, spacing=10)
    btn_left = Button(text="爻辞定位", font_name=FONT_PATH, background_color=(0.2, 0.4, 0.6, 1))
    btn_right = Button(text="真假爻辞", font_name=FONT_PATH, background_color=(0.6, 0.4, 0.2, 1))
    
    btn_layout.add_widget(btn_left)
    btn_layout.add_widget(btn_right)
    box.add_widget(btn_layout)
    
    popup = Popup(title="卦象结果 ( ^_^ )", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
    
    # 定义点击按钮后发生的事
    def start_game(instance):
        popup.dismiss()
        main_app = App.get_running_app()
        main_app.root.clear_widgets()
        main_app.root.add_widget(SortGameScreen(hexagram_name, correct, shuffled))

    def start_true_false(instance):
        popup.dismiss()
        main_app = App.get_running_app()
        main_app.root.clear_widgets()
        # 获取真假爻辞的数据
        fake_data = action.get_fake_data(hexagram_name)
        main_app.root.add_widget(TrueFalseScreen(hexagram_name, fake_data))
        
    btn_left.bind(on_release=start_game)
    btn_right.bind(on_release=start_true_false)
    popup.open()
    
class SortGameScreen(FloatLayout):
    def __init__(self, gua_name, correct_texts, shuffled_texts, **kwargs):
        super().__init__(**kwargs)
        self.gua_name = gua_name
        self.correct_texts = correct_texts # 正确的顺序
        self.shuffled_texts = shuffled_texts # 乱序的文本
        self.user_answers = [None, None, None, None, None, None]
        self.yong9_locked = [False, False, False, False, False, False]
        self.hint_used = False
        self.hint_timer_event = None
        self.daily_hints = 1  # 模拟每天有1次提示次数（跨局共用）
        self.used_hint_this_round = False # 记录本局是否用过提示
        
        # 标题
        self.add_widget(Label(text=f"爻辞定位：{gua_name}卦", font_name=FONT_PATH, font_size="24sp", pos_hint={'center_x': 0.5, 'top': 0.7}))
        # 提示按钮
        self.hint_btn = Button(text="提示", font_name=FONT_PATH, size_hint=(None, None), size=(80, 50), pos_hint={'center_x': 0.5, 'top': 0.3}, background_color=(0.4, 0.4, 0.6, 1))
        self.hint_btn.bind(on_release=self.use_hint)
        # 游戏内的退出按钮（左边）
        self.game_exit_btn = Button(text="退出", font_name=FONT_PATH, size_hint=(None, None), size=(80, 50), pos_hint={'center_x': 0.15, 'top': 0.3}, background_color=(0.3, 0.1, 0.1, 1))
        self.game_exit_btn.bind(on_release=self.confirm_game_exit)
        # 用九按钮（右边，和退出对称）
        self.yong9_btn = Button(text="用九", font_name=FONT_PATH, size_hint=(None, None), size=(80, 50), pos_hint={'center_x': 0.85, 'top': 0.3}, background_color=(0.6, 0.4, 0.2, 1), disabled=False)
        self.yong9_btn.bind(on_release=self.use_yong9)
        
        # 滚动区域
        self.scroll = ScrollView(size_hint=(1, 0.8), pos_hint={'x': 0, 'y': 0.15})
        self.grid = GridLayout(cols=1, spacing=10, size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter('height'))
        self.scroll.add_widget(self.grid)
        self.add_widget(self.scroll)
        self.render_buttons()
        self.add_widget(self.hint_btn)
        self.add_widget(self.game_exit_btn)
        self.add_widget(self.yong9_btn)

    def confirm_game_exit(self, instance):
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="确定要退出本局游戏吗？\n当前进度不保存哦！", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
        
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
        btn_yes = Button(text="退出游戏", font_name=FONT_PATH)
        btn_no = Button(text="点错了，取消", font_name=FONT_PATH)
        btn_layout.add_widget(btn_yes)
        btn_layout.add_widget(btn_no)
        box.add_widget(btn_layout)
        
        popup = Popup(title="退出确认(°ー°〃)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
        
        def return_home(instance):
            popup.dismiss()
            app = App.get_running_app()
            app.root.clear_widgets()
            app.root.add_widget(app.build())
            
        btn_yes.bind(on_release=return_home)
        btn_no.bind(on_release=popup.dismiss)
        popup.open()

    def use_yong9(self, instance):
        # 创建一个弹窗
        box = BoxLayout(orientation='vertical', padding=10, spacing=10)
        box.add_widget(Label(text="【用九】点击爻辞，查看它的真实位置：", font_name=FONT_PATH, font_size="18sp", size_hint_y=0.1))
        
        # 滚动区域放打乱的爻辞按钮
        scroll = ScrollView(size_hint_y=0.8)
        grid = GridLayout(cols=1, spacing=10, size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))
        
        # 遍历界面上现有的乱序爻辞
        for text in self.shuffled_texts:
            # 只要用过了，就全部变成禁用状态
            is_disabled = self.yong9_btn.disabled 
            btn = Button(text=text, font_name=FONT_PATH, size_hint_y=None, height=80, text_size=(Window.width * 0.7, None), halign="center", valign="middle", disabled=is_disabled)
            # 绑定点击事件时，把 btn 自己（b）也传进去
            btn.bind(on_release=lambda b, t=text: self.show_yao_position(t, b))
            grid.add_widget(btn)
            
        scroll.add_widget(grid)
        box.add_widget(scroll)
        
        # 关闭按钮
        close_btn = Button(text="关闭用九", font_name=FONT_PATH, size_hint_y=0.1, background_color=(0.4, 0.4, 0.6, 1))
        box.add_widget(close_btn)
        
        # 弹窗实例化
        popup = Popup(title="用九：洞察天机(・ω・)ノ", title_font=FONT_PATH, content=box, size_hint=(0.9, 0.8), auto_dismiss=False)
        close_btn.bind(on_release=popup.dismiss)
        self.yong9_popup = popup
        popup.open()

    def show_yao_position(self, text, btn_obj):
        self.yong9_btn.disabled = True
        self.yong9_btn.background_color = (0.2, 0.2, 0.2, 1)
        btn_obj.disabled = True
        btn_obj.background_color = (0.2, 0.2, 0.2, 1)
        # 在正确顺序里寻找这个爻辞的真实位置
        for i in range(6):
            if self.correct_texts[i] == text:
                real_position = i + 1 # 索引从0开始，所以要+1
                break
        if text in self.shuffled_texts: self.shuffled_texts.remove(text)
        self.user_answers = [None if x == text else x for x in self.user_answers]
        self.user_answers[real_position - 1] = text
        self.yong9_locked[real_position - 1] = True
        self.render_buttons()
        self.yong9_popup.dismiss()

    def use_hint(self, instance):
        # 防止误触的二次确认弹窗
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="你确定要使用提示吗？\n（本局仅限一次，将显示完整爻辞55秒）", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
        
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
        btn_yes = Button(text="确定使用", font_name=FONT_PATH)
        btn_no = Button(text="取消", font_name=FONT_PATH)
        
        btn_layout.add_widget(btn_yes)
        btn_layout.add_widget(btn_no)
        box.add_widget(btn_layout)
        
        popup = Popup(title="提示确认 (ﾟοﾟ人))", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
        
        def on_yes(instance):
            popup.dismiss()
            self.show_hint_overlay()
            
        btn_yes.bind(on_release=on_yes)
        btn_no.bind(on_release=popup.dismiss)
        
        popup.open()

    def show_hint_overlay(self):
        # 如果已经用过了，就不让再用了
        if self.hint_used:
            return
        
        self.hint_used = True
        self.hint_btn.disabled = True # 按钮变灰，防止再用
        self.used_hint_this_round = True
        
        # 创建一个全屏遮罩布局
        overlay = BoxLayout(orientation='vertical', padding=20, spacing=10)
        overlay.size_hint = (1, 1) # 占满全屏
        
        # 倒计时Label
        self.timer_label = Label(text="剩余时间：55 秒", font_name=FONT_PATH, font_size="24sp", size_hint_y=0.1, color=(1, 0.4, 0.4, 1))
        overlay.add_widget(self.timer_label)
        
        # 摆放爻辞的滚动区域
        scroll = ScrollView(size_hint_y=0.8)
        grid = GridLayout(cols=1, spacing=10, size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))
        
        # 倒序展示六个爻辞（带制器，因为是提示，所以要让玩家看到原本的初九、六二等）
        for i in range(5, -1, -1):
            # 注意这里我们需要用原始的带制器的数据
            from yijing import YI_JING_DATA
            raw_yao = YI_JING_DATA[self.gua_name]["爻辞"][i]
            grid.add_widget(Label(text=raw_yao, font_name=FONT_PATH, font_size="16sp", size_hint_y=None, height=100, text_size=(Window.width * 0.7, None)))
            
        scroll.add_widget(grid)
        overlay.add_widget(scroll)
        
        # 手动关闭按钮
        close_btn = Button(text="我记住了，关闭提示", font_name=FONT_PATH, size_hint_y=0.1, background_color=(0.2, 0.4, 0.2, 1))
        overlay.add_widget(close_btn)
        
        self.hint_popup = Popup(title="官方透题Σ(ﾟдﾟ；)", title_font=FONT_PATH, content=overlay, size_hint=(0.9, 0.8), auto_dismiss=False)
        close_btn.bind(on_release=self.close_hint)
        
        self.hint_popup.open()
        
        # 开始倒计时
        self.hint_time = 55
        self.hint_timer_event = Clock.schedule_interval(self.update_timer, 1)

    def update_timer(self, dt):
        self.hint_time -= 1
        self.timer_label.text = f"剩余时间：{self.hint_time} 秒"
        if self.hint_time <= 0:
            self.close_hint(None)

    def close_hint(self, instance):
        if self.hint_timer_event:
            self.hint_timer_event.cancel()
            self.hint_timer_event = None
        if self.hint_popup:
            self.hint_popup.dismiss()

    def render_buttons(self):
        self.grid.clear_widgets()
        # 渲染打乱后剩下的选项
        for text in self.shuffled_texts:
            if text not in self.user_answers:
                btn = Button(text=text, font_name=FONT_PATH, size_hint_y=None, height=100, text_size=(Window.width * 0.8, None), halign="center", valign="middle")
                btn.bind(on_release=lambda b, t=text: self.on_select(t))
                self.grid.add_widget(btn)
                
        # 渲染已选答案（作为确认按钮）
        if any(self.user_answers):
            self.grid.add_widget(Label(text="--- 你排好的顺序 ---", font_name=FONT_PATH, size_hint_y=None, height=30))
            for i in range(5, -1, -1):
                text = self.user_answers[i]
                if text is not None:
                    # 判断是否被用九锁定
                    if self.yong9_locked[i]:
                        # 金光锁定版：金色、不可点
                        # 金光锁定版：用16进制亮金色，彻底避开灰色遮罩
                        btn = Button(text=f"第{i+1}爻：{text}", font_name=FONT_PATH, size_hint_y=None, height=100, text_size=(Window.width * 0.8, None), halign="center", valign="middle", background_normal='', background_color=(0.9, 0.75, 0.2, 1), background_down='', color=(1, 1, 1, 1))
                    else:
                        # 普通版：深蓝色、可点击撤回
                        btn = Button(text=f"第{i+1}爻：{text}", font_name=FONT_PATH, size_hint_y=None, height=100, text_size=(Window.width * 0.8, None), halign="center", valign="middle", background_color=(0.3, 0.3, 0.5, 1))
                        btn.bind(on_release=lambda b, idx=i: self.on_cancel(idx))
                    
                    self.grid.add_widget(btn)

        if all(self.user_answers):
            submit_btn = Button(text="提交答案", font_name=FONT_PATH, size_hint_y=None, height=60, background_color=(0.2, 0.6, 0.2, 1))
            submit_btn.bind(on_release=self.check_answer)
            self.grid.add_widget(submit_btn)

    def on_select(self, text):
        # 如果槽位里没有 None（说明已经选满了），就不让再选了
        if None not in self.user_answers:
            return
            
        # 找到第一个空槽位填进去
        empty_index = self.user_answers.index(None)
        self.user_answers[empty_index] = text
        self.render_buttons()

    def on_cancel(self, index):
        # 如果是被用九锁定的，直接拒绝撤回
        if self.yong9_locked[index]:
            return
        
        self.user_answers[index] = None
        self.render_buttons()

    def check_answer(self, instance):
        if self.user_answers == self.correct_texts:
            from yijing import YI_JING_DATA
            gua_ci = YI_JING_DATA[self.gua_name]["卦辞"]
            self.show_popup("闯关成功！ ヽ(*ﾟ▽ﾟ)ノ", f"记忆超群，道法自然！\n\n【卦辞奖励】\n{gua_ci}")
        else:
             # 如果本局没主动用过提示，且还有每日次数，才允许复活
            if not self.used_hint_this_round and self.daily_hints > 0:
                self.ask_resurrect()
            else:
                self.show_fail_answer()

    def ask_resurrect(self):
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="发现排错了哦！\n你要消耗1次提示次数，复活并保留选对的爻辞吗？", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
        
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
        btn_yes = Button(text="消耗次数复活", font_name=FONT_PATH)
        btn_no = Button(text="放弃，看答案", font_name=FONT_PATH)
        
        btn_layout.add_widget(btn_yes)
        btn_layout.add_widget(btn_no)
        box.add_widget(btn_layout)
        
        popup = Popup(title="复活确认(・_・;)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
        
        def on_yes(instance):
            popup.dismiss()
            self.daily_hints -= 1 # 扣除次数
            self.used_hint_this_round = True
            self.hint_btn.disabled = True
            
            # 核心逻辑：保留选对的坑位，把选错的清空
            for i in range(6):
                if self.user_answers[i] == self.correct_texts[i]:
                    continue # 选对的保持不变
                else:
                    self.user_answers[i] = None # 选错的清空
            self.render_buttons() # 刷新界面
            
        def on_no(instance):
            popup.dismiss()
            self.show_fail_answer()
            
        btn_yes.bind(on_release=on_yes)
        btn_no.bind(on_release=on_no)
        popup.open()

    def show_fail_answer(self):
        correct_str = ""
        for i in range(5, -1, -1):
            correct_str += f"第{i+1}爻：{self.correct_texts[i]}\n"
        self.show_popup("闯关失败(ㄒoㄒ)", f"排错啦！正确答案是：\n\n{correct_str}")

    def show_popup(self, title, content):
        box = BoxLayout(orientation='vertical')
        # 用ScrollView防止正确答案太长超出屏幕
        scroll = ScrollView()
        label = Label(text=content, font_name=FONT_PATH, font_size="14sp", size_hint_y=None, text_size=(Window.width * 0.65, None), halign="center")
        label.bind(texture_size=label.setter('size'))
        scroll.add_widget(label)
        box.add_widget(scroll)
        
        # 加一个返回主页的按钮
        close_btn = Button(text="返回主页", font_name=FONT_PATH, size_hint_y=0.2)
        box.add_widget(close_btn)
        popup = Popup(title=title, title_font=FONT_PATH, content=box, size_hint=(0.8, 0.6), auto_dismiss=False)
        
        def return_home(instance):
            popup.dismiss()
            app = App.get_running_app()
            app.root.clear_widgets()
            app.root.add_widget(app.build()) # 重新调用build渲染主页
            
        close_btn.bind(on_release=return_home)
        popup.open()

class JiYiApp(App):
    def on_start(self):
        Window.bind(on_request_close=self.quit_app)
        
    def quit_app(self, *args):
        import os
        os._exit(0)

    def build(self):
        Window.clearcolor = (0.08, 0.08, 0.15, 1)

        layout = FloatLayout()

        action_btn = ActionCircle(size_hint=(None, None), size=(250, 250), 
                                  pos_hint={'center_x': 0.5, 'center_y': 0.4})
        
        action_btn.bind(on_release=lambda *args: ask_question("状态探查", "你接下来有事做吗？", check_answer_1))

        think_btn = Button(text="思考", font_size="16sp", font_name=FONT_PATH,
                           size_hint=(None, None), size=(60, 60),
                           pos_hint={'right': 0.9, 'top': 0.95},
                           background_color=(0.12, 0.12, 0.25, 1))
                # 左上角退出按钮
        exit_btn = Button(text="退出", font_size="16sp", font_name=FONT_PATH,
                          size_hint=(None, None), size=(60, 60),
                          pos_hint={'x': 0.09, 'top': 0.95},
                          background_color=(0.3, 0.1, 0.1, 1))
        
        # 绑定二次确认事件
        def confirm_exit(instance):
            box = BoxLayout(orientation='vertical')
            box.add_widget(Label(text="确定要退出集易吗？", font_name=FONT_PATH, font_size="18sp"))
            
            btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
            btn_yes = Button(text="狠心退出", font_name=FONT_PATH)
            btn_no = Button(text="点错了，取消", font_name=FONT_PATH)
            btn_layout.add_widget(btn_yes)
            btn_layout.add_widget(btn_no)
            box.add_widget(btn_layout)
            
            popup = Popup(title="退出确认(>_<)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
            btn_yes.bind(on_release=lambda *args: (popup.dismiss(), self.quit_app()))
            btn_no.bind(on_release=popup.dismiss)
            popup.open()

        exit_btn.bind(on_release=confirm_exit)
        layout.add_widget(exit_btn)

        layout.add_widget(action_btn)
        layout.add_widget(think_btn)

        return layout

class TrueFalseScreen(FloatLayout):
    def __init__(self, gua_name, game_data, **kwargs):
        super().__init__(**kwargs)
        self.gua_name = gua_name
        self.game_data = game_data # 这是一个包含6个字典的列表
        self.user_selections = [] # 记录玩家最终选定的文本
        self.yong6_left = 1
        self.used_hint = False
        self.daily_hints = 1

        # 初始化玩家选择，默认选第一个选项
        for item in game_data:
            self.user_selections.append(item["options"][0])

        # 标题
        self.add_widget(Label(text=f"真假爻辞：{gua_name}卦", font_name=FONT_PATH, font_size="24sp", pos_hint={'center_x': 0.5, 'top': 0.7}))
        self.bottom_bar = BoxLayout(orientation='horizontal', size_hint=(0.6, 0.08), pos_hint={'center_x': 0.5, 'top': 0.35}, spacing=10)
        self.hint_btn = Button(text="提示", font_name=FONT_PATH, background_color=(0.32, 0.32, 0.72, 1))
        self.hint_btn.bind(on_release=self.use_hint)
        self.bottom_bar.add_widget(self.hint_btn)
        self.yong6_btn = Button(text="用六", font_name=FONT_PATH, background_color=(0.6, 0.4, 0.2, 1))
        self.yong6_btn.bind(on_release=self.use_yong6)
        self.bottom_bar.add_widget(self.yong6_btn)

        # 滚动区域
        self.scroll = ScrollView(size_hint=(1, 0.8), pos_hint={'x': 0, 'y': 0.1})
        self.grid = GridLayout(cols=1, spacing=10, size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter('height'))
        self.scroll.add_widget(self.grid)
        self.add_widget(self.scroll)
        self.render_buttons()
        self.add_widget(self.bottom_bar)
        # 顶部左右按钮布局
        self.top_layout = BoxLayout(orientation='horizontal', size_hint=(1, 0.1), pos_hint={'x': 0, 'top': 1}, spacing=0)
        self.exit_btn = Button(text="退出", font_name=FONT_PATH, background_color=(0.3, 0.1, 0.1, 1))
        self.submit_btn = Button(text="提交答案", font_name=FONT_PATH, background_color=(0.2, 0.6, 0.2, 1))
        
        self.top_layout.add_widget(self.exit_btn)
        self.top_layout.add_widget(self.submit_btn)
        self.add_widget(self.top_layout)
        self.exit_btn.bind(on_release=self.confirm_exit)
        self.submit_btn.bind(on_release=self.confirm_submit)

    def render_buttons(self):
        self.grid.clear_widgets()
        
        # 倒序渲染，让初爻在最下面
        for i in range(5, -1, -1):
            item = self.game_data[i]
            zhiqi = item["zhiqi"]
            current_text = self.user_selections[i]
            
            # 按钮文字包含制器和当前选中的文本
            btn_text = f"{zhiqi}：{current_text}"
            
            btn = Button(text=btn_text, font_name=FONT_PATH, size_hint_y=None, height=100, text_size=(Window.width * 0.8, None), halign="center", valign="middle", background_normal='', background_color=(0.25, 0.25, 0.35, 1))
            
            # 绑定点击切换事件
            btn.bind(on_release=lambda b, idx=i: self.switch_option(idx))
            self.grid.add_widget(btn)

    def switch_option(self, index):
        # 获取当前索引和选项列表
        item = self.game_data[index]
        options = item["options"]
        current_text = self.user_selections[index]
        
        # 找到当前选中的索引
        current_idx = options.index(current_text)
        # 切换到下一个（循环）
        next_idx = (current_idx + 1) % len(options)
        
        # 更新玩家选择
        self.user_selections[index] = options[next_idx]
        self.render_buttons()

    def use_hint(self, instance):
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="你确定要使用提示吗？\n（本局仅限一次，将显示完整爻辞55秒）", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
        btn_yes = Button(text="确定使用", font_name=FONT_PATH)
        btn_no = Button(text="取消", font_name=FONT_PATH)
        btn_layout.add_widget(btn_yes)
        btn_layout.add_widget(btn_no)
        box.add_widget(btn_layout)
        popup = Popup(title="提示确认(￣▽￣)ノ", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
        btn_yes.bind(on_release=lambda *args: (popup.dismiss(), self.show_hint_overlay()))
        btn_no.bind(on_release=popup.dismiss)
        popup.open()

    def use_yong6(self, instance):
        if self.yong6_left <= 0:
            return

        # 统计当前选对的数量
        real_texts = [t.split("：")[-1].replace("用九", "").replace("用六", "").strip() for t in YI_JING_DATA[self.gua_name]["爻辞"][:6]]
        correct_count = sum(1 for i in range(6) if self.user_selections[i] == real_texts[i])
        wrong_count = 6 - correct_count

        if wrong_count == 6:
            box = BoxLayout(orientation='vertical')
            box.add_widget(Label(text="全选错了，但用六保留！", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
            close_btn = Button(text="确定", font_name=FONT_PATH, size_hint_y=0.4)
            box.add_widget(close_btn)
            popup = Popup(title="用六：全错(＠_＠)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4))
            close_btn.bind(on_release=popup.dismiss)
            popup.open()
            return

        if correct_count == 6:
            self.show_truefalse_success()
            return

        # 半对半错：进入用六扫雷
        self.show_yong6_minesweeper()

    def show_yong6_minesweeper(self):
        real_texts = [t.split("：")[-1].replace("用九", "").replace("用六", "").strip() for t in YI_JING_DATA[self.gua_name]["爻辞"][:6]]

        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text=f"请点击一个你认为是正确的{self.gua_name}卦爻辞：", font_name=FONT_PATH, font_size="15sp", size_hint_y=0.1, text_size=(Window.width * 0.7, None), halign="center"))

        scroll = ScrollView(size_hint_y=0.7)
        grid = GridLayout(cols=1, spacing=10, size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))

        for i in range(5, -1, -1):
            btn = Button(text=f"第{i+1}爻（当前：{self.user_selections[i]}）", font_name=FONT_PATH, size_hint_y=None, height=80, text_size=(Window.width * 0.7, None), halign="center", valign="middle")
            btn.bind(on_release=lambda b, idx=i: self.minesweeper_select(idx))
            grid.add_widget(btn)

        scroll.add_widget(grid)
        box.add_widget(scroll)

        close_btn = Button(text="关闭用六", font_name=FONT_PATH, size_hint_y=0.1, background_color=(0.4, 0.4, 0.6, 1))
        box.add_widget(close_btn)

        popup = Popup(title="用六：扫雷(・o・?)", title_font=FONT_PATH, content=box, size_hint=(0.9, 0.7), auto_dismiss=False)
        close_btn.bind(on_release=popup.dismiss)
        self.yong6_clicked = False
        self.yong6_popup = popup
        popup.open()

    def minesweeper_select(self, index):
        if not getattr(self, "yong6_clicked", False):
            self.yong6_left -= 1
            self.yong6_clicked = True
        real_texts = [t.split("：")[-1].replace("用九", "").replace("用六", "").strip() for t in YI_JING_DATA[self.gua_name]["爻辞"][:6]]
        
        # 再统计一次当前哪些位置已经是对的（因为可能玩家点用六之前已经改过）
        for i in range(6):
            if self.user_selections[i] == real_texts[i]:
                continue
        
        # 判定玩家点选的这个位置目前是不是正确
        if self.user_selections[index] == real_texts[index]:
            # 选到了正确位置，提示“对了，可以继续选”
            box = BoxLayout(orientation='vertical')
            box.add_widget(Label(text=f"第{index+1}爻 排雷成功！\n你可以继续使用用六继续排。", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.7, None), halign="center"))
            close_btn = Button(text="继续", font_name=FONT_PATH, size_hint_y=0.4)
            box.add_widget(close_btn)
            popup = Popup(title="用六：命中\(^o^)/", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4))
            close_btn.bind(on_release=popup.dismiss)
            popup.open()
        else:
            # 选到了错误位置，用六结束
            box = BoxLayout(orientation='vertical')
            box.add_widget(Label(text=f"第{index+1}爻 排雷失败。\n用六结束。", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.7, None), halign="center"))
            close_btn = Button(text="知道了", font_name=FONT_PATH, size_hint_y=0.4)
            box.add_widget(close_btn)
            popup = Popup(title="用六：踩雷(￣ε￣;)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4))
            close_btn.bind(on_release=popup.dismiss)
            popup.open()
            self.yong6_btn.disabled = True
            if getattr(self, "yong6_popup", None):
                self.yong6_popup.dismiss()            

    def show_hint_overlay(self):
        self.used_hint = True
        self.hint_btn.disabled = True
        overlay = BoxLayout(orientation='vertical', padding=20, spacing=10)
        overlay.size_hint = (1, 1)
        self.timer_label = Label(text="剩余时间：55 秒", font_name=FONT_PATH, font_size="24sp", size_hint_y=0.1, color=(1, 0.4, 0.4, 1))
        overlay.add_widget(self.timer_label)
        scroll = ScrollView(size_hint_y=0.8)
        grid = GridLayout(cols=1, spacing=10, size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))
        for raw in reversed(YI_JING_DATA[self.gua_name]["爻辞"][:6]):
            grid.add_widget(Label(text=raw, font_name=FONT_PATH, font_size="16sp", size_hint_y=None, height=80, text_size=(Window.width * 0.7, None)))
        scroll.add_widget(grid)
        overlay.add_widget(scroll)
        close_btn = Button(text="我记住了，关闭提示", font_name=FONT_PATH, size_hint_y=0.1, background_color=(0.2, 0.4, 0.2, 1))
        overlay.add_widget(close_btn)
        self.hint_popup = Popup(title="官方透题(ノ>_<)ノ", title_font=FONT_PATH, content=overlay, size_hint=(0.9, 0.8), auto_dismiss=False)
        close_btn.bind(on_release=self.close_hint)
        self.hint_popup.open()
        self.hint_time = 55
        self.hint_timer_event = Clock.schedule_interval(self.update_timer, 1)

    def update_timer(self, dt):
        self.hint_time -= 1
        self.timer_label.text = f"剩余时间：{self.hint_time} 秒"
        if self.hint_time <= 0:
            self.close_hint(None)

    def close_hint(self, instance):
        if self.hint_timer_event:
            self.hint_timer_event.cancel()
            self.hint_timer_event = None
        if hasattr(self, 'hint_popup') and self.hint_popup:
            self.hint_popup.dismiss()
            self.hint_popup = None

    def confirm_exit(self, instance):
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="确定要退出本局吗？\n进度不保存哦！", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
        
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
        btn_yes = Button(text="退出", font_name=FONT_PATH)
        btn_no = Button(text="取消", font_name=FONT_PATH)
        btn_layout.add_widget(btn_yes)
        btn_layout.add_widget(btn_no)
        box.add_widget(btn_layout)
        
        popup = Popup(title="退出确认(。_。)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
        def return_home(instance):
            popup.dismiss()
            app = App.get_running_app()
            app.root.clear_widgets()
            app.root.add_widget(app.build())
        btn_yes.bind(on_release=return_home)
        btn_no.bind(on_release=popup.dismiss)
        popup.open()
            
    def confirm_submit(self, instance):
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="确定要提交当前答案吗？", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
        
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
        btn_yes = Button(text="确认提交", font_name=FONT_PATH)
        btn_no = Button(text="再改改", font_name=FONT_PATH)
        btn_layout.add_widget(btn_yes)
        btn_layout.add_widget(btn_no)
        box.add_widget(btn_layout)
        
        popup = Popup(title="提交确认(｀・ω・´)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
        
        def do_submit(instance):
            popup.dismiss()
            self.check_answer()
            
        btn_yes.bind(on_release=do_submit)
        btn_no.bind(on_release=popup.dismiss)
        popup.open()

    def check_answer(self):
        # 从易经数据里提取真正的原版爻辞来比对
        from yijing import YI_JING_DATA
        real_texts = [t.split("：")[-1].replace("用九", "").replace("用六", "").strip() for t in YI_JING_DATA[self.gua_name]["爻辞"][:6]]
        self.submit_btn.disabled = True
        # 检查是否全部选对
        if self.user_selections == real_texts:
            # 全对，直接弹窗通关
            box = BoxLayout(orientation='vertical')
            gua_ci = YI_JING_DATA[self.gua_name]["卦辞"]
            box.add_widget(Label(text=f"通关成功！\n识破虚妄，洞见真实！\n\n【卦辞奖励】\n{gua_ci}", font_name=FONT_PATH, font_size="18sp", text_size=(Window.width * 0.65, None), halign="center"))
            close_btn = Button(text="返回主页", font_name=FONT_PATH, size_hint_y=0.4)
            box.add_widget(close_btn)
            popup = Popup(title="闯关成功(ﾟ▽ﾟ*)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
            
            def return_home(instance):
                popup.dismiss()
                app = App.get_running_app()
                app.root.clear_widgets()
                app.root.add_widget(app.build())
                
            close_btn.bind(on_release=return_home)
            popup.open()
        else:
            if (not self.used_hint) and self.daily_hints > 0:
                self.ask_truefalse_resurrect()
            else:
                self.show_truefalse_fail()

    def show_truefalse_fail(self):
        real_texts = [t.split("：")[-1].replace("用九", "").replace("用六", "").strip() for t in YI_JING_DATA[self.gua_name]["爻辞"][:6]]

        correct_str = ""
        for i in range(5, -1, -1):
            correct_str += f"第{i+1}爻：{real_texts[i]}\n"

        box = BoxLayout(orientation='vertical')
        scroll = ScrollView()
        label = Label(text=f"排错啦！正确答案是：\n\n{correct_str}", font_name=FONT_PATH, font_size="14sp", size_hint_y=None, text_size=(Window.width * 0.65, None), halign="center")
        label.bind(texture_size=label.setter('size'))
        scroll.add_widget(label)
        box.add_widget(scroll)
        close_btn = Button(text="返回主页", font_name=FONT_PATH, size_hint_y=0.2)
        box.add_widget(close_btn)
        popup = Popup(title="闯关失败(・へ・)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.6), auto_dismiss=False)

        def return_home(instance):
            popup.dismiss()
            app = App.get_running_app()
            app.root.clear_widgets()
            app.root.add_widget(app.build())

        close_btn.bind(on_release=return_home)
        popup.open()

    def show_truefalse_success(self):
        box = BoxLayout(orientation='vertical')
        gua_ci = YI_JING_DATA[self.gua_name]["卦辞"]
        box.add_widget(Label(text=f"通关成功！\n识破虚妄，洞见真实！\n\n【卦辞奖励】\n{gua_ci}", font_name=FONT_PATH, font_size="18sp", text_size=(Window.width * 0.65, None), halign="center"))
        close_btn = Button(text="返回主页", font_name=FONT_PATH, size_hint_y=0.4)
        box.add_widget(close_btn)
        popup = Popup(title="闯关成功(≧▽≦)", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)

        def return_home(instance):
            popup.dismiss()
            app = App.get_running_app()
            app.root.clear_widgets()
            app.root.add_widget(app.build())

        close_btn.bind(on_release=return_home)
        popup.open()

    def ask_truefalse_resurrect(self):
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="发现排错了哦！\n你要消耗1次提示次数，复活并排除每爻的一个错误选项吗？", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
        
        btn_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
        btn_yes = Button(text="消耗次数复活", font_name=FONT_PATH)
        btn_no = Button(text="放弃，看答案", font_name=FONT_PATH)
        btn_layout.add_widget(btn_yes)
        btn_layout.add_widget(btn_no)
        box.add_widget(btn_layout)
        
        popup = Popup(title="复活确认(￣ρ￣)..zzZZ", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4), auto_dismiss=False)
        def on_yes(instance):
            popup.dismiss()
            self.daily_hints -= 1
            self.apply_three_doors_revive()
            self.hint_btn.disabled = True
            
        def on_no(instance):
            popup.dismiss()
            self.show_truefalse_fail()
            
        btn_yes.bind(on_release=on_yes)
        btn_no.bind(on_release=on_no)
        popup.open()

    def apply_three_doors_revive(self):
        real_texts = [t.split("：")[-1].replace("用九", "").replace("用六", "").strip() for t in YI_JING_DATA[self.gua_name]["爻辞"][:6]]
        for i in range(6):
            options = self.game_data[i]["options"]
            correct = real_texts[i]
            wrongs = [t for t in options if t != correct]
            self.game_data[i]["options"] = [correct, random.choice(wrongs)]
            random.shuffle(self.game_data[i]["options"])
            self.user_selections[i] = self.game_data[i]["options"][0]
        self.render_buttons()
        self.submit_btn.disabled = False
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="复活成功！已为你排除每爻的一个错误选项。\n请重新选择并提交。", font_name=FONT_PATH, font_size="16sp", text_size=(Window.width * 0.6, None), halign="center"))
        close_btn = Button(text="知道了", font_name=FONT_PATH, size_hint_y=0.4)
        box.add_widget(close_btn)
        popup = Popup(title="三门复活(〜￣▽￣)〜", title_font=FONT_PATH, content=box, size_hint=(0.8, 0.4))
        close_btn.bind(on_release=popup.dismiss)
        popup.open()
                
if __name__ == '__main__':
    app = JiYiApp()
    app.run()
    sys.exit(0)
