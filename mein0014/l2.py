import pyxel#「＃」の右側はコメントとして自由に記載できる
pyxel.init(100,100)#画面のサイズを決める
def update():
    pass#何もしない
def draw():
    pyxel.cls(0)#画面を黒くする
    pyxel.rect(10,10,5,5,7)#四角の塗りつぶし
    pyxel.rectb(20,10,5,5,7)#四角の枠だけ
    pyxel.circ(30,10,5,7)

pyxel.run(update,draw)
