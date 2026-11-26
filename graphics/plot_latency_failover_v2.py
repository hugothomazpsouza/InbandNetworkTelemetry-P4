import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

# Estilo global idêntico aos gráficos Cisco IP SLA e Comparativo (coluna dupla IEEE/SCITEPRESS)
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 11,
    'axes.labelsize': 12.5,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10.5,
    'legend.fontsize': 8.2,
})

# 1. Carregar os dados
df = pd.read_csv('./experiment01/experimento_p4_int_20261112_204003.csv')

# 2. Converter a escala de tempo para milissegundos
tempo_inicial = df['timestamp'].min()
df['tempo_ms'] = (df['timestamp'] - tempo_inicial) * 1000.0

abaixo_limite = df[df['latencia_ms'] <= 5.0]
acima_limite = df[df['latencia_ms'] > 5.0]

# 3. Criação do Gráfico Principal (escala completa: 0 a 60000 ms)
fig, ax = plt.subplots(figsize=(6.2, 4.0))

# Dispersão e curva EWMA no gráfico principal
ax.scatter(
    abaixo_limite['tempo_ms'], abaixo_limite['latencia_ms'],
    color='#3b5bdb', s=10, alpha=0.80, label=r'Normal ($\leq 5$ ms)', zorder=2
)
ax.scatter(
    acima_limite['tempo_ms'], acima_limite['latencia_ms'],
    color='#f08c00', s=18, alpha=1.0, label=r'Degraded ($> 5$ ms)', zorder=3
)
ax.plot(
    df['tempo_ms'], df['ewma_ms'],
    color='#6741d9', linestyle='-', linewidth=1.4, label='Smoothed EWMA', zorder=4
)

# Linha horizontal de Threshold (5 ms)
ax.axhline(y=5.0, color='#e03131', linestyle='--', linewidth=1.5, label='Threshold (5 ms)', zorder=4)

# Limite superior do eixo Y com folga para o inset ficar acima dos 5 ms
y_max = max(df['latencia_ms'].max() * 1.22, 10.0)
ax.set_ylim(-0.8, y_max)

# Eixo X completo do experimento (0 a 60000 ms)
ax.set_xlim(0, 60000)
ax.set_xticks([0, 10000, 20000, 30000, 40000, 50000, 60000])

# 4. Eventos e janela de zoom (inset) em milissegundos
try:
    t_deteccao = df[df['ewma_ms'] > 5.0]['tempo_ms'].min()
    t_onset = t_deteccao - 50.0   # Início do congestionamento (50 ms antes da detecção)
    t_fail = t_deteccao + 290.6   # Conclusão do failover (290.6 ms pós-detecção)
    downtime_ms = t_fail - t_deteccao

    # Marcações no gráfico principal (0 a 60000 ms)
    ax.axvspan(
        t_deteccao, t_fail,
        color='#e03131', alpha=0.16,
        label=f'Failover ({downtime_ms:.1f} ms)', zorder=0
    )
    ax.axvline(
        x=t_onset, color='#495057', linestyle=':', linewidth=1.2,
        label='Congestion Start', zorder=4
    )
    ax.axvline(
        x=t_deteccao, color='#e67700', linestyle='--', linewidth=1.2,
        label='Threshold Detection', zorder=4
    )
    ax.axvline(x=t_fail, color='#2b8a3e', linestyle='-', linewidth=1.3, zorder=4)

    # ==========================================================
    # JANELA DE ZOOM (INSET) NO ESPAÇO LIVRE À DIREITA
    # ==========================================================
    # x0=0.47 afasta do pico em ~22500 ms; y0=0.38 mantém os ticks acima dos 5 ms
    axins = ax.inset_axes([0.47, 0.38, 0.51, 0.58], facecolor='white', zorder=6)

    # Dados dentro do zoom
    axins.scatter(
        abaixo_limite['tempo_ms'], abaixo_limite['latencia_ms'],
        color='#3b5bdb', s=14, alpha=0.85, zorder=2
    )
    axins.scatter(
        acima_limite['tempo_ms'], acima_limite['latencia_ms'],
        color='#f08c00', s=22, alpha=1.0, zorder=3
    )
    axins.plot(
        df['tempo_ms'], df['ewma_ms'],
        color='#6741d9', linestyle='-', linewidth=1.6, zorder=4
    )
    axins.axhline(y=5.0, color='#e03131', linestyle='--', linewidth=1.3, zorder=4)

    # Faixa e linhas verticais no zoom
    axins.axvspan(t_deteccao, t_fail, color='#e03131', alpha=0.14, zorder=0)
    axins.axvline(x=t_onset, color='#495057', linestyle=':', linewidth=1.3, zorder=4)
    axins.axvline(x=t_deteccao, color='#e67700', linestyle='--', linewidth=1.3, zorder=4)
    axins.axvline(x=t_fail, color='#2b8a3e', linestyle='-', linewidth=1.4, zorder=4)

    # Janela do zoom focada no evento (~15500 ms a ~20600 ms)
    zoom_start = max(0, t_deteccao - 1600)
    zoom_end = t_deteccao + 3500
    axins.set_xlim(zoom_start, zoom_end)
    axins.set_ylim(-0.8, y_max)

    # Anotações limpas e escalonadas (17408.4 ms em 0.72 para dar folga ao selo no topo)
    axins.text(
        t_onset - 110, y_max * 0.68, f'{t_onset:.1f} ms',
        color='#495057', ha='right', va='center', fontweight='bold', fontsize=7.5
    )
    axins.text(
        t_onset - 110, y_max * 0.88, f'{t_deteccao:.1f} ms',
        color='#d9480f', ha='right', va='center', fontweight='bold', fontsize=7.5
    )
    axins.text(
        t_fail + 110, y_max * 0.72, f'{t_fail:.1f} ms',
        color='#2b8a3e', ha='left', va='center', fontweight='bold', fontsize=7.5
    )

    # Rótulo do zoom posicionado dentro do canto superior direito (sem colidir com nada)
    axins.text(
        0.98, 0.95, 'Zoom: Event Window (ms)',
        transform=axins.transAxes, ha='right', va='top',
        fontsize=6.5, fontweight='bold', color='#212529',
        bbox=dict(boxstyle='round,pad=0.18', facecolor='#f8f9fa', edgecolor='#dee2e6', lw=0.8),
        zorder=7
    )

    # Formatação dos eixos do zoom (sem xlabel embaixo)
    axins.xaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
    axins.yaxis.set_major_locator(MaxNLocator(nbins=4))
    axins.tick_params(axis='both', labelsize=8.0)
    axins.grid(True, linestyle='--', linewidth=0.5, alpha=0.35)

    # Linhas conectando a região do evento ao inset
    ax.indicate_inset_zoom(axins, edgecolor='#868e96', alpha=0.75)

except Exception as e:
    print("Aviso: Falha ao detetar o evento. Erro:", e)

# 5. Formatação clean dos eixos principais
ax.set_xlabel('Experiment Time (ms)', fontweight='bold')
ax.set_ylabel('Latency / EWMA (ms)', fontweight='bold')

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, linestyle='--', linewidth=0.6, alpha=0.35)

# Legenda centralizada acima do gráfico (evita qualquer colisão com o inset)
ax.legend(
    loc='lower center', bbox_to_anchor=(0.5, 1.02),
    ncol=3, frameon=True, framealpha=0.95,
    edgecolor='#dee2e6', columnspacing=0.9, handletextpad=0.4
)

plt.tight_layout()
plt.savefig('graphic_plot_latency_failover.png', dpi=300, bbox_inches='tight')
plt.savefig('graphic_plot_latency_failover.pdf', bbox_inches='tight')
plt.show()
