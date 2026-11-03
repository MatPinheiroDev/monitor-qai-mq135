# Dose-resposta: queda do Rs em cada bloco de aula contra o numero de matriculados (protocolo 4.160/4.161).
import os, sys, datetime as dt, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analise_degraus import carregar
from scipy.stats import spearmanr
D = dt.datetime
ARQ = 'dados/planilha_completa_1710.csv'
RI, _, _ = carregar(ARQ, 'I09', {50, 51}, {51: D(2026, 10, 8, 7, 8, 24)})
RK, _, _ = carregar(ARQ, 'K13', {59})
VALIDO = {'I09': [(D(2026,10,5,14,26), D(2026,10,7,22,33)), (D(2026,10,8,13,8), D(2026,10,8,14,24))],
          'K13': [(D(2026,10,13,14,21), D(2026,10,16,13,36))]}

# (sala, inicio, fim, [(disciplina, matriculados)], na_grade_DATP)
BLOCOS = [
 ('I09', D(2026,10,5,17,10), D(2026,10,5,20,30), [('Metodologia Cientifica EE', 8), ('Instalacoes Prediais', 34)], True),
 ('I09', D(2026,10,6,8,50),  D(2026,10,6,10,30), [('Resistencia dos Materiais 2', 14)], True),
 ('I09', D(2026,10,6,13,0),  D(2026,10,6,14,40), [('Monitoria', None)], True),
 ('I09', D(2026,10,6,20,30), D(2026,10,6,22,10), [('Processamento Digital de Sinais', 20)], True),
 ('I09', D(2026,10,7,7,10),  D(2026,10,7,12,10), [('Modelagem Analitica', 27), ('Projeto em Eng. Computacao', 11), ('Materiais e Disp. Semicondutores', 39)], True),
 ('I09', D(2026,10,7,13,50), D(2026,10,7,15,30), [('Mecanica dos Fluidos', 16)], True),
 ('I09', D(2026,10,7,17,10), D(2026,10,7,22,10), [('Processos de Fabricacao 2', 16), ('Eletromagnetismo 2', 19), ('Eletronica 1', 21)], True),
 ('I09', D(2026,10,8,13,50), D(2026,10,8,14,24), [('Fund. Telecomunicacoes (nao ocorreu, ficha)', 27)], True),
 ('K13', D(2026,10,13,17,10), D(2026,10,13,20,30), [('Gestao Organizacional', 46), ('Inteligencia Artificial', 13)], True),
 ('K13', D(2026,10,14,7,10),  D(2026,10,14,12,10), [('Equacoes Diferenciais', 50), ('Redes de Computadores 1', 21)], True),
 ('K13', D(2026,10,14,13,50), D(2026,10,14,20,30), [('Estagio Supervisionado', 38), ('Redes de Telecom. 2', 12), ('Concreto 1', 18)], True),
 ('K13', D(2026,10,15,10,30), D(2026,10,15,12,10), [('Engenharia de Requisitos', 5)], True),
 ('K13', D(2026,10,15,18,50), D(2026,10,15,22,10), [('Mercado de Energia', 18), ('Sistemas de Controle 1', 5)], True),
 ('K13', D(2026,10,16,10,30), D(2026,10,16,12,10), [('Quimica C1', 29), ('Quimica Geral CG', 3)], False),
]

def queda(R, t0, t1):
    base = [x['rs'] for x in R if t0 - dt.timedelta(minutes=30) <= x['t'] < t0]
    v = [x for x in R if t0 <= x['t'] < t1]
    mm = [(st.median([y['rs'] for y in v[i:i+20]]), v[i+10]['t']) for i in range(len(v) - 19)]
    if len(base) < 40 or not mm: return None
    b = st.median(base); m = min(mm)
    return b, m[0], m[0] / b - 1, m[1]

linhas = []
for sala, t0, t1, disc, grade in BLOCOS:
    R = RI if sala == 'I09' else RK
    q = queda(R, t0, t1)
    mats = [m for _, m in disc if m is not None]
    linhas.append((sala, t0, t1, disc, grade, q, max(mats) if mats else None, sum(mats) if mats else None))
    print(f"{sala} {t0:%a %d/%m %H:%M}-{t1:%H:%M} grade={'s' if grade else 'N'} "
          f"mat_max={linhas[-1][6]} mat_soma={linhas[-1][7]} ",
          (f"base={q[0]:.0f} min10={q[1]:.0f} queda={100*q[2]:+.1f}% em {q[3]:%H:%M}" if q else 'sem dado'),
          '|', '; '.join(f'{d} {m}' for d, m in disc))

def corr(sel, k, nome):
    xs = [l[k] for l in sel]; ys = [l[5][2] for l in sel]
    r, p = spearmanr(xs, ys)
    print(f'  {nome}: n={len(sel)} rho={r:+.3f} p={p:.3f}')

print('\nPRE-REGISTRADO (grade DATP, janela valida, sem monitoria, sem aula nao ocorrida):')
pre = [l for l in linhas if l[4] and l[6] is not None and l[5] and 'nao ocorreu' not in l[3][0][0]]
corr(pre, 6, 'juntas, matriculados (maior turma do bloco)')
corr([l for l in pre if l[0]=='I09'], 6, 'I09')
corr([l for l in pre if l[0]=='K13'], 6, 'K13')
print('SENSIBILIDADE (decidida agora, exploratoria):')
corr(pre, 7, 'juntas, soma dos matriculados do bloco')
corr([l for l in pre if 'Estagio' not in l[3][0][0]], 6, 'sem o bloco do Estagio')
corr(pre + [l for l in linhas if not l[4]], 6, 'com a Quimica de sexta (fora da grade DATP)')
