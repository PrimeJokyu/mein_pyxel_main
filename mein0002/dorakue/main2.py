# -*- coding: utf-8 -*-
# python mein0002/main.py_md
"""
ドラクエ風ミニRPG（コード超簡略化版）
機能はそのまま、重複を共通化してすっきり読みやすく整理！
"""
import atexit
import ctypes
import os
import pyxel

# 敵データ（1:スライム, 2:ドラキー, 3:メタル, 4:ゴースト, 5:騎士, 6:ドラゴン）
enemy_types = {
    1: {"name": "スライム", "hp": 10, "atk": 3, "def": 3, "skill": None, "exp": 3, "gold": 2, "x": 0, "sz": 16},
    2: {"name": "ドラキー", "hp": 15, "atk": 5, "def": 0, "skill": "FIRE", "exp": 5, "gold": 3, "x": 16, "sz": 16},
    3: {"name": "メタルスライム", "hp": 3, "atk": 3, "def": 999, "skill": "RUN", "exp": 50, "gold": 10, "x": 32, "sz": 16},
    4: {"name": "ゴースト", "hp": 30, "atk": 12, "def": 5, "skill": "BLAZE", "exp": 8, "gold": 8, "x": 48, "sz": 16},
    5: {"name": "しりょうのきし", "hp": 40, "atk": 10, "def": 8, "skill": "HEAL", "exp": 10, "gold": 7, "x": 64, "sz": 16},
    6: {"name": "ドラゴン", "hp": 100, "atk": 20, "def": 10, "skill": "BREATH", "exp": 50, "gold": 50, "x": 80, "sz": 32},
}

weapons_list = [
    {"name": "こんぼう", "atk": 5, "price": 10},
    {"name": "てつのつるぎ", "atk": 10, "price": 30},
    {"name": "はがねのつるぎ", "atk": 15, "price": 50},
]

# ==========================================
# グローバル変数
# ==========================================
screen = 1  # 1:フィールド, 2:演出, 3:バトル, 4:町, 5:ダンジョン, 6:クリア, 0:ポーズ, -1:ゲームオーバー
screen_paused = 1
frame_counter = 0

player_x, player_y = 80, 60
player_dir, walk_anim = 0, 0
work_counter, work_count = 0, 60

lv, hp, max_hp, mp, max_mp = 1, 20, 20, 10, 10
base_atk, weapon_atk, atk, defense = 5, 0, 5, 3
magic_atk, heal_power = 10, 15  # 魔法攻撃力(FIRE)と魔法回復力(HEAL)
gold, exp = 10, 0
equipped_weapon = "なし"

town_menu, shop_cursor = "NONE", 0
dialog_lines = []
town_guide, dungeon_guide = "", ""
dragon_alive = True

e, enemy_hp = 1, 10
choose_x, choose_y, topik = 0, 0, 0
msg_phase, messages, msg_timer = "p_act", [], 0
defending, is_boss_battle, from_dungeon = False, False, False

BGM_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_CANDIDATES = [
    os.path.join(BGM_DIR, "umplus_j10r.bdf"),
    os.path.join(os.path.dirname(os.path.dirname(BGM_DIR)), "pyxel_examples", "assets", "umplus_j10r.bdf"),
]
jp_font = None
BGM_FILES = {
    "map": os.path.join(BGM_DIR, "nomal.mp3"),
    "battle": os.path.join(BGM_DIR, "fight.mp3"),
}
bgm_backend = None
bgm_tracks = set()
bgm_current_track = None
bgm_state = "stopped"

# ==========================================
# 本物ドット絵の登録（setメソッドで短縮）
# ==========================================
def setup_graphics():
    img = pyxel.images[1]
    # スライム
    img.set(0, 0, [
        "0000000100000000","0000000c00000000","0000001c10000000","0000001cc1000000",
        "000001cccc100000","00001cc7ccc10000","0001cc77cccc1000","001cc7ccccc0c100",
        "01ccc70c1c70cc10","01cccc01110ccc10","01cccc18881ccc10","01cccc88888ccc10",
        "011ccc18881cc110","0011cccccccc1100","0000111111110000","0000000000000000"
    ])
    # ドラキー
    img.set(16, 0, [
        "0200000000000020","2e200000000002e2","2220022222200222","2222222222222222",
        "02222a0220a22220","00222a0220a22200","0002222222222000","0222227227222220",
        "2222228888222222","2222222882222222","2220222222220222","2200022002200022",
        "2000002002000002","0000000220000000","0000000000000000","0000000000000000"
    ])
    # メタルスライム
    img.set(32, 0, [
        "0000000500000000","0000000600000000","0000005650000000","0000005665000000",
        "0000056666500000","0000566766650000","0005667766665000","0056676666606500",
        "0566670656706650","0566660555066650","0566665000566650","0566660000066650",
        "0556665000566550","0055666666665500","0000555555550000","0000000000000000"
    ])
    # お化けゴースト
    img.set(48, 0, [
        "0000000880000000","0000008888000000","0000088888800000","0000777777770000",
        "0007777777777000","0077700770077700","0077708770877700","0077777777777700",
        "0777770000777770","0077777887777700","0007777777777000","0077077777707700",
        "0077007777007700","0000007777000000","0000077760000000","0000006600000000"
    ])
    # しりょうの騎士
    img.set(64, 0, [
        "0000055555000000","0000566666500000","0005665566650700","0005555555550700",
        "0000777777000700","0007077077000700","0007777777007770","0000707070000a00",
        "0011555555110400","0111166661111000","0111155551111000","0000550055000000",
        "0000770077000000","0000770077000000","0005550055500000","0000000000000000"
    ])
    # ドラゴン (32x32)
    img.set(80, 0, [
        "00000000000070000007000000000000","00000000000770000007700000000000",
        "00000000003333333333330000000000","00000000033333333333333000000000",
        "00000000333833333338333000000000","00000000338833333388333000000000",
        "00000003333333333333333300000000","00000003333377777733333300000000",
        "00000003333300000033333300000000","00099000333377777733330009900000",
        "00999900033333333333300099990000","0999999000333aaa3330000999999000",
        "999999990033aaaa3300099999999000","99099999903aaaaaa300999999099000",
        "90009999993aaaaaa309999990009000","00000999993aaaaaa399999000000000",
        "00000099993aaaaaa399990000000000","00000009993aaaaaa399900000000000",
        "00000000993aaaaaa399000000000000","00000000033aaaaaa330000000000000",
        "00000000333aaaaaa333000000000000","00000003333aaaaaa333300000000000",
        "00000033033aaaaaa330330000000000","00000070033333333330070000000000",
        "00000770033300003330077000000000","00000000333000000333000000000000",
        "00000003330000000033300000000000","00000077700000000007770000000000",
        "00000000000000000000000000000000","00000000000000000000000000000000",
        "00000000000000000000000000000000","00000000000000000000000000000000"
    ])

# ==========================================
# 共通ヘルパー関数
# ==========================================
def setup_font():
    global jp_font
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            jp_font = pyxel.Font(path)
            return

def draw_text(x, y, text, col):
    if jp_font is not None:
        pyxel.text(x, y, text, col, jp_font)
    else:
        pyxel.text(x, y, text, col)

def text_width(text):
    return jp_font.text_width(text) if jp_font is not None else len(text) * 4

def draw_centered_text(cx, y, text, col):
    draw_text(cx - text_width(text) // 2, y, text, col)

def draw_dq_window(x, y, w, h):
    """ドラクエ風二重白枠ウィンドウ"""
    pyxel.rect(x, y, w, h, 0)
    pyxel.rectb(x, y, w, h, 7)
    pyxel.rectb(x + 2, y + 2, w - 4, h - 4, 7)

def draw_header(extra=""):
    """画面上部のステータスバー"""
    draw_dq_window(0, 0, 160, 17)
    info = f"LV:{lv} HP:{hp}/{max_hp} MP:{mp}/{max_mp} {gold}G"
    if extra:
        info += f" {extra}"
    draw_text(4, 3, info, 7)

def draw_simple_hero(x, y, d, step):
    """シンプルな主人公"""
    pyxel.rect(x + 5, y + 2, 6, 6, 15)  # 頭
    pyxel.rect(x + 5, y + 1, 6, 2, 10)  # 髪
    pyxel.rect(x + 4, y + 8, 8, 5, 1)   # 服
    if d == 0:
        pyxel.pset(x + 6, y + 4, 0); pyxel.pset(x + 9, y + 4, 0)
    elif d == 2:
        pyxel.pset(x + 5, y + 4, 0)
    elif d == 3:
        pyxel.pset(x + 10, y + 4, 0)
    # 足
    f1, f2 = (3, 2) if step == 0 else (2, 3)
    pyxel.rect(x + 5, y + 13, 2, f1, 0)
    pyxel.rect(x + 9, y + 13, 2, f2, 0)

def move_player(min_x, max_x, min_y, max_y):
    """十字キー移動の共通処理"""
    global player_x, player_y, player_dir, walk_anim
    if frame_counter % 12 == 0:
        walk_anim = 1 - walk_anim
    moved = False
    if pyxel.btn(pyxel.KEY_UP):
        player_y -= 2; player_dir = 1; moved = True
    elif pyxel.btn(pyxel.KEY_DOWN):
        player_y += 2; player_dir = 0; moved = True
    elif pyxel.btn(pyxel.KEY_LEFT):
        player_x -= 2; player_dir = 2; moved = True
    elif pyxel.btn(pyxel.KEY_RIGHT):
        player_x += 2; player_dir = 3; moved = True
    player_x = max(min_x, min(max_x, player_x))
    player_y = max(min_y, min(max_y, player_y))
    return moved

# ==========================================
# ワールドマップ
# ==========================================
def update_waiting():
    global screen, player_x, player_y, player_dir, from_dungeon, work_counter, work_count, frame_counter
    moved = move_player(2, 142, 17, 102)

    # 町へ入る
    if abs(player_x - 32) < 12 and abs(player_y - 40) < 12:
        screen, player_x, player_y, player_dir = 4, 80, 75, 1
        return
    # ダンジョンへ入る
    if abs(player_x - 128) < 12 and abs(player_y - 40) < 12:
        screen, player_x, player_y, player_dir, from_dungeon = 5, 76, 96, 1, True
        return

    if moved:
        work_counter += 1
        if work_counter >= work_count:
            from_dungeon, screen, frame_counter, work_counter = False, 2, 0, 0
            work_count = pyxel.rndi(50, 100)

def draw_waiting():
    pyxel.cls(11)
    for x in range(0, 160, 16):
        for y in range(12, 120, 16):
            if (x * 3 + y) % 32 == 0: pyxel.rect(x + 2, y + 2, 6, 6, 3)
            elif (x + y * 2) % 48 == 0: pyxel.rect(x + 5, y + 8, 4, 6, 4); pyxel.circ(x + 7, y + 6, 5, 3)

    # 町アイコン
    pyxel.tri(40, 38, 31, 47, 49, 47, 8); pyxel.rect(34, 47, 13, 10, 7); pyxel.rect(38, 51, 5, 6, 4)
    draw_dq_window(27, 58, 28, 16); draw_centered_text(41, 61, "まち", 10)
    # ダンジョンアイコン
    pyxel.tri(136, 37, 126, 56, 146, 56, 5); pyxel.circ(136, 52, 4, 0)
    draw_dq_window(112, 58, 48, 16); draw_centered_text(136, 61, "どうくつ", 8)

    draw_simple_hero(player_x, player_y, player_dir, walk_anim)
    draw_header()

# ==========================================
# 町の中
# ==========================================
def update_town():
    global screen, player_x, player_y, player_dir, town_menu, shop_cursor, dialog_lines, town_guide
    global gold, hp, max_hp, mp, max_mp, base_atk, weapon_atk, atk, equipped_weapon

    if town_menu != "NONE":
        if town_menu == "INN":
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
                if gold >= 5:
                    gold -= 5; hp, mp = max_hp, max_mp
                    dialog_lines = ["ぐっすり ねむった！", "HPと MPが ぜんかいふく！"]; town_menu = "MSG"
                else:
                    dialog_lines = ["おかねが たりない！"]; town_menu = "MSG"
            elif pyxel.btnp(pyxel.KEY_BACKSPACE): town_menu = "NONE"

        elif town_menu == "SHOP":
            if pyxel.btnp(pyxel.KEY_UP): shop_cursor = (shop_cursor - 1) % 4
            elif pyxel.btnp(pyxel.KEY_DOWN): shop_cursor = (shop_cursor + 1) % 4
            elif pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
                if shop_cursor == 3: town_menu = "NONE"
                else:
                    item = weapons_list[shop_cursor]
                    if gold >= item["price"]:
                        gold -= item["price"]; weapon_atk = item["atk"]
                        atk = base_atk + weapon_atk; equipped_weapon = item["name"]
                        dialog_lines = [f"{item['name']}を かった！", f"こうげきりょくが {atk}になった！"]; town_menu = "MSG"
                    else:
                        dialog_lines = ["おかねが たりない！"]; town_menu = "MSG"
            elif pyxel.btnp(pyxel.KEY_BACKSPACE): town_menu = "NONE"

        elif town_menu == "MSG":
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.KEY_BACKSPACE):
                town_menu = "NONE"
        return

    move_player(6, 144, 46, 112)
    # 外へ出る
    if player_y >= 110:
        screen, player_x, player_y, player_dir = 1, 32, 56, 0
        return

    is_inn = (10 <= player_x <= 56 and 46 <= player_y <= 64)
    is_shop = (90 <= player_x <= 144 and 46 <= player_y <= 64)
    town_guide = "[ENTER] やどや (5G)" if is_inn else ("[ENTER] ぶきや" if is_shop else "したキー: そとにでる")

    if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
        if is_inn:
            town_menu, dialog_lines = "INN", ["やどやへ ようこそ！", "5Gで やすみますか？", "[ENTER]はい  [BS]いいえ"]
        elif is_shop:
            town_menu, shop_cursor = "SHOP", 0

def draw_town():
    pyxel.cls(13)
    # 宿屋
    draw_dq_window(12, 16, 48, 16); draw_centered_text(36, 19, "やどや5G", 10)
    pyxel.rect(14, 32, 44, 12, 4); pyxel.rectb(14, 32, 44, 12, 7); draw_simple_hero(32, 18, 0, 0)
    # 武器屋
    draw_dq_window(98, 16, 48, 16); draw_centered_text(122, 19, "ぶきや", 9)
    pyxel.rect(98, 32, 48, 12, 4); pyxel.rectb(98, 32, 48, 12, 7); draw_simple_hero(118, 18, 0, 0)

    draw_simple_hero(player_x, player_y, player_dir, walk_anim)
    draw_header()

    if town_menu == "NONE":
        draw_dq_window(4, 88, 152, 28)
        draw_text(10, 91, town_guide, 10)
        draw_text(10, 103, f"そうび: {equipped_weapon}", 7)
    elif town_menu in ("INN", "MSG"):
        draw_dq_window(6, 46, 148, 44)
        for i, l in enumerate(dialog_lines): draw_text(12, 50 + i * 12, l, 7)
    elif town_menu == "SHOP":
        draw_dq_window(4, 38, 152, 72)
        draw_text(10, 42, f"- ぶきや - (もちきん:{gold}G)", 10)
        for i, it in enumerate(weapons_list):
            c, p0 = (7, ">") if shop_cursor == i else (5, " ")
            draw_text(10, 54 + i * 12, f"{p0} {it['name']} (+{it['atk']}) {it['price']}G", c)
        c3, p3 = (7, ">") if shop_cursor == 3 else (5, " ")
        draw_text(10, 90, f"{p3} やめる", c3)

# ==========================================
# ダンジョン
# ==========================================
def update_dungeon():
    global screen, player_x, player_y, player_dir, from_dungeon, work_counter, work_count, frame_counter
    global is_boss_battle, e, enemy_hp, topik, messages, defending, dungeon_guide
    moved = move_player(48, 100, 24, 108)

    if player_y >= 106:
        screen, player_x, player_y, player_dir = 1, 128, 56, 0
        return

    # ドラゴンボス接触
    if dragon_alive:
        if abs(player_x - 72) < 16 and abs(player_y - 36) < 14:
            is_boss_battle, from_dungeon, e = True, True, 6
            enemy_hp = enemy_types[6]["hp"]
            choose_x, choose_y, topik, defending = 0, 0, 0, False
            messages = ["ドラゴンが あらわれた！", "さいごの たたかいだ！"]
            screen, frame_counter = 3, 0
            return
        dungeon_guide = "[うえ] ボス  [した] そとへ"
    else:
        dungeon_guide = "へいわな どうくつ  [した] そとへ"

    if moved:
        work_counter += 1
        if work_counter >= work_count:
            from_dungeon, is_boss_battle = True, False
            screen, frame_counter, work_counter = 2, 0, 0
            work_count = pyxel.rndi(50, 100)

def draw_dungeon():
    pyxel.cls(0)
    # 通路
    pyxel.rect(46, 14, 68, 106, 5)
    for y in range(14, 120, 8): pyxel.line(46, y, 114, y, 1)
    # 壁
    for y in range(14, 120, 16):
        pyxel.rect(0, y, 46, 16, 2); pyxel.rect(114, y, 46, 16, 2)
    # ドラゴン
    if dragon_alive:
        pyxel.blt(64, 18, 1, 80, 0, 32, 32, 0)
        draw_dq_window(51, 16, 58, 15); draw_centered_text(80, 18, "ドラゴン！", 8)

    draw_simple_hero(player_x, player_y, player_dir, walk_anim)
    draw_header()
    draw_dq_window(4, 98, 152, 18); draw_text(10, 102, dungeon_guide, 10)

# ==========================================
# バトル処理
# ==========================================
def update_battle_go():
    global screen, frame_counter, e, enemy_hp, choose_x, choose_y, topik, messages, defending
    if frame_counter >= 20:
        r = pyxel.rndi(1, 100)
        if from_dungeon:
            e = 3 if r <= 10 else (4 if r <= 55 else 5)
        else:
            e = 3 if r <= 10 else (1 if r <= 65 else 2)
        enemy_hp = enemy_types[e]["hp"]
        choose_x, choose_y, topik, defending = 0, 0, 0, False
        messages = [f"{enemy_types[e]['name']}が あらわれた！"]
        screen, frame_counter = 3, 0

def update_battle():
    global choose_x, choose_y, topik, enemy_hp, messages, msg_phase, msg_timer
    global hp, max_hp, mp, max_mp, base_atk, weapon_atk, atk, defense, gold, exp, lv, screen, defending, dragon_alive
    global magic_atk, heal_power
    cur = enemy_types[e]

    if topik == 0:
        if pyxel.btnp(pyxel.KEY_UP): choose_y = 0
        elif pyxel.btnp(pyxel.KEY_DOWN): choose_y = 16
        elif pyxel.btnp(pyxel.KEY_LEFT): choose_x = 0
        elif pyxel.btnp(pyxel.KEY_RIGHT): choose_x = 32

        if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            defending = False
            if choose_x == 0 and choose_y == 0:  # 攻撃
                dmg = 1 if e == 3 else max(1, atk - (cur["def"] // 2) + pyxel.rndi(-1, 1))
                enemy_hp = max(0, enemy_hp - dmg)
                messages = ["ゆうしゃの こうげき！", f"{cur['name']}に {dmg}の ダメージ！"]
                topik, msg_phase, msg_timer = 2, "p_act", 20
            elif choose_x == 32 and choose_y == 0:  # 呪文
                topik, choose_y = 1, 0
            elif choose_x == 0 and choose_y == 16:  # 防御
                defending, messages = True, ["ゆうしゃは みをまもっている！"]
                topik, msg_phase, msg_timer = 2, "p_act", 20
            elif choose_x == 32 and choose_y == 16:  # 逃げる
                if is_boss_battle or pyxel.rndi(1, 100) > 60:
                    messages = ["ボスからは にげられない！"] if is_boss_battle else ["しかし まわりこまれた！"]
                    topik, msg_phase, msg_timer = 2, "p_act", 20
                else:
                    messages = ["ゆうしゃは にげだした！"]
                    topik, msg_phase, msg_timer = 2, "escape", 20

    elif topik == 1:
        if pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_DOWN): choose_y = 16 if choose_y == 0 else 0
        elif pyxel.btnp(pyxel.KEY_BACKSPACE): topik, choose_y = 0, 0
        elif pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            need_mp = 3 if choose_y == 0 else 2
            if mp >= need_mp:
                mp -= need_mp
                if choose_y == 0:
                    hp = min(max_hp, hp + heal_power)
                    messages = ["ゆうしゃは ホイミを となえた！", f"HPが {heal_power} かいふくした！"]
                else:
                    dmg = 1 if e == 3 else magic_atk
                    enemy_hp = max(0, enemy_hp - dmg)
                    messages = ["ゆうしゃは メラを となえた！", f"{cur['name']}に {dmg}の ダメージ！"]
                topik, msg_phase, msg_timer = 2, "p_act", 20
            else:
                messages = ["MPが たりない！"]
                topik, msg_phase, msg_timer = 2, "no_mp", 20

    elif topik == 2:
        msg_timer -= 1
        if msg_timer <= 0 or pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
            if msg_phase == "no_mp": topik = 1
            elif msg_phase == "p_act":
                if enemy_hp <= 0:
                    exp += cur["exp"]; gold += cur["gold"]
                    messages = [f"{cur['name']}を たおした！", f"けいけんち {cur['exp']} / {cur['gold']}G かくとく！"]
                    topik, msg_phase, msg_timer = 2, "victory", 30
                else: enemy_act()
            elif msg_phase == "e_act":
                if hp <= 0: messages, msg_phase, msg_timer = ["ゆうしゃは ちからつきた..."], "defeat", 30
                else: topik, messages = 0, ["コマンドを えらんでください"]
            elif msg_phase == "victory":
                if is_boss_battle: dragon_alive, screen = False, 6; return
                if exp >= lv * 10:
                    lv += 1; max_hp += 6; max_mp += 4; hp, mp = max_hp, max_mp
                    base_atk += 3; atk = base_atk + weapon_atk; defense += 2
                    magic_atk += 4; heal_power += 5  # ★魔法攻撃力と魔法回復力アップ！
                    messages = [f"レベル {lv}に あがった！", "ちから・まもりが アップ！", "HPと MPが ぜんかいふく！"]
                    msg_phase, msg_timer = "lvup", 30
                else: screen = 5 if from_dungeon else 1
            elif msg_phase in ("lvup", "escape"): screen = 5 if from_dungeon else 1
            elif msg_phase == "defeat": screen = -1

def enemy_act():
    global msg_phase, msg_timer, hp, enemy_hp, messages
    cur = enemy_types[e]
    msg_phase, msg_timer = "e_act", 25

    if e == 3 and pyxel.rndi(1, 100) <= 50:
        messages, msg_phase, msg_timer = ["メタルスライムは にげだした！"], "escape", 20
        return

    # ★騎士(e==5)のHEAL回復確率は20%にダウン！他は50%
    skill_rate = 20 if e == 5 else 50
    if cur["skill"] and pyxel.rndi(1, 100) <= skill_rate:
        sk = cur["skill"]
        if sk == "HEAL":
            enemy_hp = min(cur["hp"], enemy_hp + 15)
            messages = [f"{cur['name']}は ホイミを となえた！", f"{cur['name']}の HPが 15 かいふく！"]
            return
        dmg = 5 if sk == "FIRE" else (11 if sk == "BLAZE" else pyxel.rndi(12, 16))
        if sk == "BREATH":
            txt = "ドラゴンは ほのおを はいた！"
        elif sk == "FIRE":
            txt = f"{cur['name']}は メラを となえた！"
        else:
            txt = f"{cur['name']}は ギラを となえた！"
    else:
        dmg = max(1, cur["atk"] - (defense // 2))
        txt = f"{cur['name']}の こうげき！"

    if defending: dmg = max(1, dmg // 2)
    hp = max(0, hp - dmg)
    messages = [txt, f"ゆうしゃに {dmg}の ダメージ！"]

def draw_battle():
    cur = enemy_types[e]
    pyxel.cls(1)
    pyxel.rect(0, 52, 160, 18, 5)
    for i in range(0, 160, 16): pyxel.line(i, 52, i + 8, 70, 1)

    sz, ex = cur["sz"], 80 - (cur["sz"] // 2)
    ey = 18 if sz == 32 else 26
    pyxel.blt(ex, ey, 1, cur["x"], 0, sz, sz, 0)

    # 敵名・HPバー（重なり解消）
    name_y = ey + sz + 2
    draw_centered_text(80, name_y, cur["name"], 7)
    rate = max(0.0, min(1.0, enemy_hp / max(1, cur["hp"])))
    pyxel.rect(60, name_y + 11, 40, 2, 8)
    pyxel.rect(60, name_y + 11, int(40 * rate), 2, 11)

    # プレイヤー情報
    draw_dq_window(2, 2, 60, 38)
    draw_text(6, 5, f"HP:{hp}/{max_hp}", 7); draw_text(6, 16, f"MP:{mp}/{max_mp}", 7); draw_text(6, 27, f"LV:{lv} {gold}G", 10)

    # コマンド・呪文・メッセージ
    if topik == 0:
        draw_dq_window(4, 70, 112, 46)
        cmds = [("たたかう", 14, 78), ("じゅもん", 66, 78), ("ぼうぎょ", 14, 96), ("にげる", 66, 96)]
        c_idx = (0 if choose_y == 0 else 2) + (0 if choose_x == 0 else 1)
        for i, (txt, cx, cy) in enumerate(cmds):
            draw_text(cx, cy, txt, 7 if c_idx == i else 5)
            if c_idx == i: draw_text(cx - 6, cy, ">", 10)
    elif topik == 1:
        draw_dq_window(4, 70, 96, 46); draw_text(10, 74, "- じゅもん (MP) -", 10)
        p0 = ">" if choose_y == 0 else " "; p1 = ">" if choose_y == 16 else " "
        draw_text(12, 86, f"{p0}ホイミ (3)", 7 if choose_y == 0 else 5)
        draw_text(12, 98, f"{p1}メラ   (2)", 7 if choose_y == 16 else 5)
    elif topik == 2:
        draw_dq_window(2, 70, 156, 46)
        for i, m in enumerate(messages[:3]): draw_text(6, 75 + i * 12, m, 7)

# ==========================================
# BGM制御（マップ・バトル共通）
# ==========================================
def mci_cmd(command):
    return ctypes.windll.winmm.mciSendStringW(command, None, 0, None)

def setup_bgm():
    global bgm_backend
    available = {k: p for k, p in BGM_FILES.items() if os.path.exists(p)}
    if not available:
        return

    try:
        import pygame
        pygame.mixer.init()
        bgm_tracks.update(available.keys())
        bgm_backend = "pygame"
        return
    except Exception:
        pass

    if os.name == "nt":
        for track, path in available.items():
            try:
                if mci_cmd(f'open "{path}" type mpegvideo alias bgm_{track}') == 0:
                    bgm_tracks.add(track)
            except Exception:
                pass
        if bgm_tracks:
            bgm_backend = "mci"

def play_bgm_track(track):
    if bgm_backend == "pygame":
        import pygame
        pygame.mixer.music.load(BGM_FILES[track])
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
    elif bgm_backend == "mci":
        mci_cmd(f"seek bgm_{track} to start")
        if mci_cmd(f"play bgm_{track} repeat") != 0:
            mci_cmd(f"play bgm_{track}")

def pause_bgm_track(track):
    if bgm_backend == "pygame":
        import pygame
        pygame.mixer.music.pause()
    elif bgm_backend == "mci":
        mci_cmd(f"pause bgm_{track}")

def resume_bgm_track(track):
    if bgm_backend == "pygame":
        import pygame
        pygame.mixer.music.unpause()
    elif bgm_backend == "mci":
        mci_cmd(f"resume bgm_{track}")

def stop_bgm_track(track):
    if track is None:
        return
    if bgm_backend == "pygame":
        import pygame
        pygame.mixer.music.stop()
    elif bgm_backend == "mci":
        mci_cmd(f"stop bgm_{track}")
        mci_cmd(f"seek bgm_{track} to start")

def get_target_bgm():
    active_screen = screen_paused if screen == 0 else screen
    if active_screen == 3:
        track = "battle"
    elif active_screen == 1:
        track = "map"
    else:
        return None, "stopped"

    if track not in bgm_tracks:
        return None, "stopped"
    return track, ("paused" if screen == 0 else "playing")

def update_bgm():
    global bgm_current_track, bgm_state
    if bgm_backend is None:
        return

    target_track, target_state = get_target_bgm()
    if target_track == bgm_current_track and target_state == bgm_state:
        return

    try:
        if target_state == "stopped":
            if bgm_state != "stopped":
                stop_bgm_track(bgm_current_track)
            bgm_current_track, bgm_state = None, "stopped"
        elif target_state == "paused":
            if bgm_current_track == target_track and bgm_state == "playing":
                pause_bgm_track(bgm_current_track)
                bgm_state = "paused"
        elif target_state == "playing":
            if bgm_current_track == target_track and bgm_state == "paused":
                resume_bgm_track(target_track)
            else:
                if bgm_state != "stopped":
                    stop_bgm_track(bgm_current_track)
                play_bgm_track(target_track)
                bgm_current_track = target_track
            bgm_state = "playing"
    except Exception:
        pass

def cleanup_bgm():
    global bgm_current_track, bgm_state
    if bgm_backend == "pygame":
        try:
            import pygame
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
                pygame.mixer.quit()
        except Exception:
            pass
    elif bgm_backend == "mci":
        for track in bgm_tracks:
            try:
                mci_cmd(f"stop bgm_{track}")
                mci_cmd(f"close bgm_{track}")
            except Exception:
                pass
    bgm_current_track = None
    bgm_state = "stopped"

atexit.register(cleanup_bgm)

# ==========================================
# メインループ
# ==========================================
def update():
    global frame_counter, screen, screen_paused, player_x, player_y, hp, mp, work_counter, dragon_alive
    frame_counter += 1

    if pyxel.btnp(pyxel.KEY_P):
        screen, screen_paused = (screen_paused, screen) if screen == 0 else (0, screen)
    if screen == 0 and pyxel.btnp(pyxel.KEY_Q):
        cleanup_bgm()
        pyxel.quit()

    if screen in (-1, 6) and (pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.KEY_RETURN)):
        player_x, player_y, hp, mp, work_counter, dragon_alive, screen = 80, 60, max_hp, max_mp, 0, True, 1
        update_bgm()
        return

    if screen == 1: update_waiting()
    elif screen == 2: update_battle_go()
    elif screen == 3: update_battle()
    elif screen == 4: update_town()
    elif screen == 5: update_dungeon()
    update_bgm()

def draw():
    pyxel.cls(0)
    if screen == 1: draw_waiting()
    elif screen == 2: pyxel.cls(0)
    elif screen == 3: draw_battle()
    elif screen == 4: draw_town()
    elif screen == 5: draw_dungeon()
    elif screen == 6:
        draw_dq_window(8, 16, 144, 88)
        draw_centered_text(80, 22, "ゲームクリア！！", 10)
        draw_centered_text(80, 38, "ドラゴンを たおした！", 7)
        draw_centered_text(80, 52, "せかいに へいわが きた！", 11)
        draw_centered_text(80, 66, "おめでとう！！", 9)
        draw_centered_text(80, 84, "[SPACE] もういちど", 7)
    elif screen == 0:
        draw_dq_window(12, 40, 136, 40)
        draw_centered_text(80, 46, "ポーズちゅう", 14)
        draw_centered_text(80, 62, "P:さいかい  Q:しゅうりょう", 7)
    elif screen == -1:
        pyxel.cls(8); draw_dq_window(12, 32, 136, 56)
        draw_centered_text(80, 38, "ゲームオーバー", 7)
        draw_centered_text(80, 54, "ゆうしゃは ちからつきた...", 7)
        draw_centered_text(80, 70, "[SPACE] もういちど", 10)

pyxel.init(160, 120, title="ドラクエ風ミニRPG", fps=30, quit_key=pyxel.KEY_NONE)
setup_graphics()
setup_font()
setup_bgm()
update_bgm()
pyxel.run(update, draw)
