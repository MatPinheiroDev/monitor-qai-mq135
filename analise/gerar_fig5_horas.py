# Figura 5 do artigo (índice RS/R0 nas salas I09 e K13), no formato de coluna, com horas, degraus e quedas.
# Rodar da raiz do repositório:  python analise/gerar_fig5_horas.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analise_degraus import carregar, livre
import statistics as st, datetime as dt
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib.patches import Patch; from matplotlib.lines import Line2D
D = dt.datetime
ARQ = sys.argv[1] if len(sys.argv) > 1 else 'dados/planilha_completa_1710.csv'
SAIDA = sys.argv[2] if len(sys.argv) > 2 else 'figuras/fig5_indice_horas.png'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 6, 'axes.linewidth': 0.6})
AZUL = '#0B2E7A'; FAIXA = '#D3DCEC'; VERM = '#C8102E'
RI, _, _ = carregar(ARQ, 'I09', {50, 51}, {51: D(2026, 10, 8, 7, 8, 24)})
RK, _, _ = carregar(ARQ, 'K13', {59})
R0N = {'I09': [(D(2026,10,7,6), 1434), (D(2000,1,1), 2145)],
       'K13': [(D(2026,10,16,6), 2066), (D(2026,10,15,6), 2091), (D(2000,1,1), 2422)]}
def r0(s, t):
    for t0, v in R0N[s]:
        if t >= t0: return v
deg = {'I09': [(D(2026,10,5,17,10),False),(D(2026,10,6,8,50),True),(D(2026,10,6,13,0),False),(D(2026,10,6,20,30),True),(D(2026,10,7,13,50),True),(D(2026,10,7,17,10),False)],
       'K13': [(D(2026,10,13,17,10),False),(D(2026,10,14,13,50),False),(D(2026,10,15,10,30),False),(D(2026,10,15,18,50),False)]}
fig, axs = plt.subplots(2, 1, figsize=(8.4/2.54, 8.2/2.54))
for ax, (sala, R, ini) in zip(axs, [('I09', RI, D(2026,10,5,14,26)), ('K13', RK, D(2026,10,13,14,21))]):
    R = [x for x in R if x['t'] >= ini]
    t = [x['t'] for x in R]; y = [x['rs'] / r0(sala, x['t']) for x in R]
    ys = [st.median(y[max(0, i-5):i+5]) for i in range(len(y))]
    seg = [0] + [i+1 for i in range(len(t)-1) if (t[i+1]-t[i]).total_seconds() > 3600] + [len(t)]
    tt = ini.replace(minute=0)
    while tt < t[-1]:
        if not livre(sala, tt): ax.axvspan(tt, tt + dt.timedelta(minutes=10), color=FAIXA, lw=0)
        tt += dt.timedelta(minutes=10)
    for a, b in zip(seg[:-1], seg[1:]): ax.plot(t[a:b], ys[a:b], color=AZUL, lw=0.7)
    ax.axhline(1, color='0.4', ls=':', lw=0.7)
    for d0, det in deg[sala]:
        ax.plot([d0], [1.62], marker='v', ms=4, color='black' if det else 'white', mec='black', mew=0.7)
    if sala == 'I09':
        ax.axvspan(D(2026,10,7,22,33), D(2026,10,8,13,8), hatch='////', fill=False, color='0.6', lw=0)
        ax.text(D(2026,10,8,5,50), 0.33, 'sem energia\ne descarte', ha='center', fontsize=5.2, bbox=dict(fc='white', ec='none', pad=0.8))
        ax.text(D(2026,10,5,15,40), 0.47, '−53%', color=VERM, fontsize=6.3, fontweight='bold', ha='left')
        ax.text(D(2026,10,6,22,50), 0.40, '−64%', color=VERM, fontsize=6.3, fontweight='bold', ha='left')
        ax.annotate('ar ligado,\nsala vazia', xy=(D(2026,10,6,7,20), 1.19), xytext=(D(2026,10,5,23,0), 1.42),
                    fontsize=5.2, color='0.25', ha='center', arrowprops=dict(arrowstyle='->', color='0.25', lw=0.6))
    else:
        ax.text(D(2026,10,15,21,40), 0.36, '−53%', color=VERM, fontsize=6.3, fontweight='bold', ha='left')
    ax.set_ylim(0.2, 1.75); ax.set_xlim(ini, t[-1])
    ax.set_ylabel('Índice R$_S$/R$_0$')
    ax.text(0.006, 0.05, f'({"a" if sala == "I09" else "b"}) Sala {sala}', transform=ax.transAxes, fontsize=6.3,
            fontweight='bold', bbox=dict(fc='white', ec='none', pad=0.8))
    ax.xaxis.set_major_locator(mdates.HourLocator(byhour=[0, 6, 12, 18]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Hh'))
    ax.tick_params(axis='x', labelsize=5.2, pad=1.5, length=2)
    ax.tick_params(axis='y', labelsize=5.8, length=2)
    ax.grid(alpha=.25, which='major', lw=0.4)
    # datas em negrito sob as 00h
    d = ini.replace(hour=0, minute=0) + dt.timedelta(days=1)
    while d < t[-1]:
        ax.text(d, -0.115, d.strftime('%d/%m'), transform=ax.get_xaxis_transform(), ha='center', va='top',
                fontsize=6, fontweight='bold')
        d += dt.timedelta(days=1)
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.5))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: ('%.1f' % v).replace('.', ',')))
axs[1].set_xlabel('Data e hora', labelpad=11)
fig.legend(handles=[Patch(color=FAIXA, label='aula prevista na grade'),
                    Line2D([], [], marker='v', ls='', color='black', label='degrau detectado'),
                    Line2D([], [], marker='v', ls='', mfc='white', mec='black', label='degrau não detectado')],
           loc='upper center', ncol=3, fontsize=5.4, frameon=False, handletextpad=0.3, columnspacing=0.8)
plt.tight_layout(rect=(0, 0, 1, 0.955), h_pad=1.2)
plt.savefig(SAIDA, dpi=400)
print('ok')
