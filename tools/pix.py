import sys;sys.path.insert(0,'../tools')
import font
d=open('../goc/GUPDATE-goc-5.60.RGN','rb').read()[0x3c:];font.set_table(d)
F=[font.Font(d,a) for a in font.FONTS]
def show(fi,s):
    G=[font.unpack(F[fi],F[fi].idx(ord(c)))[0] for c in s]
    for y in range(F[fi].h):print('%2d '%y+'|'.join(''.join(' .o#'[p] for p in g[y]) for g in G))
if __name__=='__main__':
    for fi in (0,1,2,3,4):print(fi);show(fi,'aáàãâăêiíìuy')
    for fi in (0,1,2,3,4):print(fi);show(fi,'AÁÃÂĂOÔ')
