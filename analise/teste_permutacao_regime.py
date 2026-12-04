# Ajustes da banca (Prof. Emmanuel, itens 5 e 6), Seção 4.4 do artigo.
#  1. Taxa base e testes de permutação para as "8 de 10 quedas fortes em horário de aula".
#  2. Mediana de Rs com aula x sala vazia só com o ar-condicionado ligado (mesmo regime).
# Rodar da raiz do repositório:  python analise/teste_permutacao_regime.py
import os, sys, itertools, math, bisect, statistics as st, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analise_degraus import carregar, livre
import contar_degraus as CD

D = dt.datetime
M = dt.timedelta(minutes=1)
ARQ = 'dados/planilha_completa_1710.csv'
RI, _, _ = carregar(ARQ, 'I09', {50, 51}, {51: D(2026, 10, 8, 7, 8, 24)})
RK, _, _ = carregar(ARQ, 'K13', {59})
DADOS = {'I09': RI, 'K13': RK}
VALIDO = {'I09': [(D(2026,10,5,14,26), D(2026,10,7,22,33)), (D(2026,10,8,13,8), D(2026,10,8,14,24))],
          'K13': [(D(2026,10,13,14,21), D(2026,10,16,13,36))]}
def valido(s, t): return any(a <= t < b for a, b in VALIDO[s])

# ---------- 1. quedas fortes: mediana de 10 min < 80% da mediana de 30 a 60 min antes ----------
def quedas(s):
    R = DADOS[s]; ts = [x['t'] for x in R]; rs = [x['rs'] for x in R]
    def med(a, b):
        i, j = bisect.bisect_left(ts, a), bisect.bisect_left(ts, b)
        return st.median(rs[i:j]) if j - i >= 5 else None
    ev = []
    for t in ts:
        if not (valido(s, t - 60 * M) and valido(s, t + 10 * M)): continue
        m10, base = med(t, t + 10 * M), med(t - 60 * M, t - 30 * M)
        if m10 and base and m10 < 0.8 * base:
            if ev and t - ev[-1]['fim'] <= 30 * M:
                ev[-1]['fim'] = t; ev[-1]['m'] = min(ev[-1]['m'], m10)
            else:
                ev.append(dict(ini=t, fim=t, b0=base, m=m10))
    return [(e['ini'], e['m'] / e['b0'] - 1) for e in ev]

def aula1(s, t, mapa=None):
    wd = t.weekday()
    if wd >= 5: return False
    row = CD.G[s][mapa[wd] if mapa else wd]
    mm = t.hour * 60 + t.minute
    for k, sl in enumerate(CD.slots):
        a = CD.mins(sl)
        if a <= mm < a + 50: return row[k] != '.'
    return False
def aula(s, t, mapa=None):
    """coincide com aula se a janela de 10 min [t, t+10) alcança um horário de aula da grade"""
    return any(aula1(s, t + k * M, mapa) for k in range(10))

EV = {s: [t for t, _ in quedas(s)] for s in DADOS}
for s in DADOS:
    for t, d in quedas(s): print(f'{s} {t:%a %d/%m %H:%M} {100*d:+.0f}% {"aula" if aula(s, t) else "FORA"}')
obs = sum(aula(s, t) for s in DADOS for t in EV[s])
print('coincidências observadas:', obs, 'de', sum(len(v) for v in EV.values()))

MIN = {s: [a + k * M for a, b in VALIDO[s] for k in range(int((b - a) / M))] for s in DADOS}
A = {s: [aula(s, t) for t in MIN[s]] for s in DADOS}
na = sum(sum(v) for v in A.values()); nt = sum(len(v) for v in A.values())
for s in DADOS: print(f'{s}: {100*sum(A[s])/len(A[s]):.1f}% do tempo válido conta como horário de aula')
p = na / nt
print(f'taxa base combinada {100*p:.1f}%; esperado por acaso {10*p:.1f} de 10; '
      f'binomial P(X>=8) = {sum(math.comb(10,i)*p**i*(1-p)**(10-i) for i in range(8,11)):.4f}')

def convolui(d1, d2):
    out = {}
    for a, pa in d1.items():
        for b, pb in d2.items(): out[a + b] = out.get(a + b, 0) + pa * pb
    return out
# permutação 1: deslocamento circular das quedas ao longo do tempo válido, minuto a minuto, independente por sala
dist = {}
for s in DADOS:
    L = len(MIN[s]); idx = {t.replace(second=0, microsecond=0): i for i, t in enumerate(MIN[s])}
    pos = [idx[t.replace(second=0, microsecond=0)] for t in EV[s]]
    c = {}
    for d in range(L):
        k = sum(A[s][(i + d) % L] for i in pos); c[k] = c.get(k, 0) + 1
    dist[s] = {k: v / L for k, v in c.items()}
tot = convolui(dist['I09'], dist['K13'])
print(f'permutação por deslocamento: P(>= {obs}) = {sum(v for k, v in tot.items() if k >= obs):.4f}')
# permutação 2: grades dos cinco dias úteis permutadas entre si, mantida a hora (120 ordens por sala)
dist = {}
for s in DADOS:
    c = {}
    for perm in itertools.permutations(range(5)):
        k = sum(aula(s, t, dict(enumerate(perm))) for t in EV[s]); c[k] = c.get(k, 0) + 1
    dist[s] = {k: v / 120 for k, v in c.items()}
tot = convolui(dist['I09'], dist['K13'])
print(f'permutação dos dias da grade: P(>= {obs}) = {sum(v for k, v in tot.items() if k >= obs):.4f}')

# ---------- 2. aula x sala vazia, 07h-22h, só com o ar-condicionado ligado ----------
for s, R in DADOS.items():
    ts = [x['t'] for x in R]; tc = [x['tc'] for x in R]
    def tmed(t):
        i, j = bisect.bisect_left(ts, t - 5 * M), bisect.bisect_left(ts, t + 5 * M)
        v = [y for y in tc[i:j] if y is not None]; return st.median(v) if v else None
    lig = [(tmed(x['t']) or 99) <= 24.0 for x in R]       # ar ligado: mediana de 10 min de T até 24 °C
    def m(cond): return st.median([x['rs'] for x, l in zip(R, lig) if valido(s, x['t']) and 7 <= x['t'].hour < 22 and cond(x, l)])
    em_aula = lambda x: x['t'].weekday() < 5 and not livre(s, x['t'])
    a0, v0 = m(lambda x, l: em_aula(x)), m(lambda x, l: not em_aula(x))
    a1, v1 = m(lambda x, l: l and em_aula(x)), m(lambda x, l: l and not em_aula(x))
    print(f'{s}: todos os regimes {100*(a0/v0-1):+.1f}% | só ar ligado {100*(a1/v1-1):+.1f}% '
          f'(aula {a1:.0f} kΩ, vazia {v1:.0f} kΩ)')
