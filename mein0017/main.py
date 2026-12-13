import pyxel

# 変数は一番上に書く！
name = "GUNYA KAZUKI"
age = 13
hobby = "game"
birthday ="December 5th"

# ▶️ ゲーム開始
pyxel.init(160, 160)

# 🔄 更新処理（ゲームのルール・動きを管理）
def update():
    pass # 何もしない

# 🎨 描画処理（画面に絵を描く）
def draw():
    pyxel.cls(1) 
    pyxel.text(5,15,"My Profile Card",7)
    pyxel.text(8,35,  f"name:  {name}",7)
    pyxel.text(8,45,  f"Age:   {age}",7)
    pyxel.text(8,55,  f"Hobby:  {hobby}",7) 
    
    #輪郭
    pyxel.circ(80,85,15,15) 
    pyxel.circ(80,90,15,15)
    pyxel.circ(75,85,2,1)
    pyxel.circ(85,85,2,1)
    pyxel.circ(80,95,7,8)
    pyxel.rect(73,92,15,7,7)
    
    #歯　
    pyxel.line(75,92,75,98,1)#
    pyxel.line(78,92,78,98,1)
    pyxel.line(81,92,81,98,1)
    pyxel.line(84,92,84,98,1)
    pyxel.line(73,95,87,95,1)

pyxel.run(update, draw)