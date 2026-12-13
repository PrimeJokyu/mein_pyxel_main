#python -m pyxel edit ./mein0002/main/my_game1.pyxres
#python -m pyxel edit ./mein0002/main/my_game2.pyxres
#python -m pyxel edit ./mein0002/main/my_game3.pyxres
import pyxel

circles = []
spawn_timer = 0
MAX_CIRCLES = 10

pyxel.init(160, 120)
pyxel.load("my_game3.pyxres")

def update():
    global spawn_timer
    spawn_timer += 1

    if spawn_timer >= 60:
        spawn_timer = 0
        spawn_circle()
    
    while len(circles) > MAX_CIRCLES:
        circles.pop(0)  # 最初の要素（最古）を削除

def spawn_circle():
    circle = {
        "x": pyxel.rndi(10, 150),
        "y": pyxel.rndi(10, 110),
        "type_x": pyxel.rndi(0,2)*16,
        "type_y": pyxel.rndi(0,1)*16
    }
    circles.append(circle)

def draw():
    pyxel.cls(1)

    # 全ての円を描画
    for circle in circles:
        pyxel.blt(circle["x"], circle["y"], 1, circle["type_x"], circle["type_y"], 16, 16 ,1)
    pyxel.text(5, 5, f"Circles: {len(circles)}", 7)
    pyxel.text(5, 15, f"Timer: {spawn_timer}", 7)
    
pyxel.run(update, draw)