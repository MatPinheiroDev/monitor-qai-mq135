# Tabela 3 do artigo: incertezas padrão de Rs e da razão Rs(500)/Rs(300), combinadas e expandidas (GUM).
# Propagação numérica pela Equação (1): Rs = RL (VCC - V)/V, com V = kD (a N + b).
import math

a0, b0, kD, VCC0, RL = 4.3332e-4, 0.0199, 1.991, 5.0, 135.4     # V/contagem, V, -, V, kΩ
FS = [1.781, 1.787, 1.774]                                       # três determinações do fundo de escala (V)
mfs = sum(FS) / 3
ua = math.sqrt(sum((x - mfs) ** 2 for x in FS) / 2) / mfs        # tipo A: dp relativo do ganho (0,37%)
CONTRIB = {                                                      # (descrição, tipo, incerteza padrão)
    'b':     ('deslocamento b, retangular ±14 mV', 'B', 0.014 / math.sqrt(3)),
    'a':     ('ganho a, dp das três determinações', 'A', ua),
    'vcc':   ('flutuação de VCC, dp 11 mV', 'A', 0.011),
    'off':   ('VCC lido x módulo, retangular ±50 mV', 'B', 0.050 / math.sqrt(3)),
    'ruido': ('ruído da média de uma janela (K13)', 'A', 2.7),   # contagens
}
def Rs(N, a=a0, b=b0, VCC=VCC0, dN=0.0):
    V = kD * (a * (N + dN) + b)
    return RL * (VCC - V) / V
def efeito(k, N):
    u = CONTRIB[k][2]
    kw = {'b': dict(b=b0 + u), 'a': dict(a=a0 * (1 + u)), 'vcc': dict(VCC=VCC0 + u),
          'off': dict(VCC=VCC0 + u), 'ruido': dict(dN=u)}[k]
    return Rs(N, **kw) / Rs(N) - 1
def razao(**kw): return Rs(500, **kw) / Rs(300, **kw)

print(f'{"contribuição":40s} tipo   N=200   N=300   N=500   razão')
uc = {200: 0, 300: 0, 500: 0, 'r': 0}
for k, (desc, tipo, u) in CONTRIB.items():
    e = {N: abs(efeito(k, N)) for N in (200, 300, 500)}
    if k == 'ruido':                                             # janelas independentes
        er = math.hypot(e[300], e[500])
    else:                                                        # erro comum às duas leituras
        kw = {'b': dict(b=b0 + u), 'a': dict(a=a0 * (1 + u)), 'vcc': dict(VCC=VCC0 + u), 'off': dict(VCC=VCC0 + u)}[k]
        er = abs(razao(**kw) / razao() - 1)
    for N in (200, 300, 500): uc[N] += e[N] ** 2
    uc['r'] += er ** 2
    print(f'{desc:40s} {tipo:4s} ' + ' '.join(f'{100*e[N]:6.2f}%' for N in (200, 300, 500)) + f' {100*er:6.2f}%')
print(f'{"incerteza padrão combinada uc":45s}' + ' '.join(f'{100*math.sqrt(uc[N]):6.2f}%' for N in (200, 300, 500, 'r')))
print(f'{"incerteza expandida U (k = 2)":45s}' + ' '.join(f'{200*math.sqrt(uc[N]):6.2f}%' for N in (200, 300, 500, 'r')))
print(f'razão calibrada {razao():.3f}')
