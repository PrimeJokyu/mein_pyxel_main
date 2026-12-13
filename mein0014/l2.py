import pyxel

# 1. 画面の初期化（一番最初に1度だけ書く）
pyxel.init(160, 120)

# 2. 画面の更新処理
def update():
    pass

# 3. 画面の描画処理
def draw():
    pyxel.cls(0)
    pyxel.rect(10, 10, 5, 5, 1)
    pyxel.rectb(20, 10, 5, 5, 2)  # 枠だけ bはborder
    pyxel.circ(30,12,2,3)
    pyxel.circb(40,12,2,4)
    pyxel.tri(50,10,48,8,52,12,5)

# 4. ゲーム開始
pyxel.run(update, draw)
