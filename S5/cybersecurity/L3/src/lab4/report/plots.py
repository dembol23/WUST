"""Histogramy, autokorelacje, czasy i skutki zmian RSA."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size': 9, 'axes.titlesize': 10, 'figure.dpi': 120})


def _save(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=155, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def draw_entropy_and_acf(results: dict, folder: Path) -> list[str]:
    files = []
    axes_x = np.arange(256)
    for i, (name, record) in enumerate(results.items(), start=1):
        fig, axarr = plt.subplots(2, 2, figsize=(11.8, 5.5), layout='constrained')
        groups = [('TJ', record['plaintext_hist'], record['plaintext_entropy'])] + [
            (f'RSA-{bits}', record['keys'][str(bits)]['ciphertext_hist'],
             record['keys'][str(bits)]['ciphertext_entropy'])
            for bits in (512, 1024, 2048)]
        for ax, (label, freq, ent) in zip(axarr.flat, groups):
            ax.bar(axes_x, freq, width=1)
            ax.set_xlim(-1, 256)
            ax.set_title(f'{label} • H={ent:.3f} bit/B')
            ax.set_xlabel('Wartość bajtu (0–255)')
            ax.set_ylabel('Liczność')
            ax.grid(axis='y', alpha=.18)
        fig.suptitle(f'1.3 • Histogramy dla TJ: {name}', fontsize=13)
        slug = name.translate(str.maketrans('ąćęłńóśźż', 'acelnoszz')).replace(' ', '_')
        file = f'histogramy_{i}_{slug}.png'
        _save(fig, folder / file)
        files.append(file)
        fig, ax = plt.subplots(figsize=(12.0, 3.9), layout='constrained')
        acf_sets = [('TJ', record['plaintext_acf'])] + [(f'RSA-{bits}',record['keys'][str(bits)]['ciphertext_acf']) for bits in (512,1024,2048)]
        no_variance = []
        for label, values in acf_sets:
            if not values or all(v is None for v in values):
                no_variance.append(label)
                continue
            ax.plot(range(1, len(values)+1), [np.nan if v is None else v for v in values], label=label, linewidth=1.4)
        ax.axhline(0, color='grey', linewidth=.8)
        ax.set_ylim(-1.08,1.08)
        ax.set_ylabel('Korelacja Pearsona')
        ax.set_xlabel('Opóźnienie (liczba bajtów)')
        ax.set_title(f'1.3 • Autokorelacja: {name}')
        ax.grid(alpha=.23)
        ax.legend(loc='upper right', ncol=4)
        if no_variance:
            ax.text(.01,.04, f'Nieoznaczona dla: {", ".join(no_variance)} (wariancja = 0)',
                    transform=ax.transAxes, fontsize=8, bbox={'facecolor':'white','alpha':.8,'edgecolor':'none'})
        file = f'autokorelacja_{i}_{slug}.png'
        _save(fig, folder / file)
        files.append(file)
    return files


def draw_benchmarks(results: dict, folder: Path) -> str:
    """Porównanie czasu operacji dla 1, 2 i 5 MiB, bez ukrywania estymacji."""
    rows = results['table']
    sizes = sorted(set(r['size_mib'] for r in rows))
    algs = list(dict.fromkeys(r['algorithm'] for r in rows))
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.4), layout='constrained')
    for ax, (key, title) in zip(axes, [('encrypt_s', 'Szyfrowanie'), ('decrypt_s', 'Deszyfrowanie')]):
        for alg in algs:
            y = [next(r[key] for r in rows if r['size_mib'] == size and r['algorithm'] == alg) for size in sizes]
            ax.plot(sizes, [max(v, 1e-9) for v in y], marker='o', label=alg)
        ax.set_xticks(sizes)
        ax.set_xlabel('Rozmiar pliku [MiB]')
        ax.set_ylabel('Czas [s] — skala logarytmiczna')
        ax.set_yscale('log')
        ax.set_title(title)
        ax.grid(alpha=.24)
    axes[-1].legend(fontsize=8, loc='upper left')
    mode = 'rzeczywiste pomiary' if results['mode'] == 'full' else 'SZACUNKI z krótkiej próbki'
    fig.suptitle(f'1.4–1.5 • Czasy RSA i AES dla 1 / 2 / 5 MiB — {mode}', fontsize=13)
    out = 'porownanie_czasow.png'
    _save(fig, folder / out)
    return out


def draw_damage(result: dict, folder: Path) -> str:
    """Zielony: blok zgodny z TJ, pomarańczowy: inny, szary: niepełny."""
    from matplotlib.colors import ListedColormap, BoundaryNorm
    fig, axes=plt.subplots(3,1,figsize=(11.5,5.5),layout='constrained')
    for ax,(key,data) in zip(axes,result.items()):
        cases=data['cases']
        n=max(len(r['statuses']) for r in cases)
        colors=np.full((len(cases),n),np.nan)
        encoding={'zniekształcony':0,'niepełny':1,'zgodny':2}
        for i,case in enumerate(cases):
            for j,status in enumerate(case['statuses']):
                colors[i,j]=encoding[status]
        ax.imshow(colors,aspect='auto',vmin=-0.5,vmax=2.5,interpolation='nearest',
                  cmap=ListedColormap(['#e5a55d','#a9afb9','#86b89e']))
        ax.set_yticks(range(len(cases)),[c['modification'] for c in cases])
        ax.set_xticks(range(n),range(1,n+1))
        ax.set_xlabel('Numer bloku w zmodyfikowanym TT')
        ax.set_title(f'RSA-{key}: zielony = zgodny z TJ, pomarańczowy = zniekształcony, szary = niepełny')
    file='uszkodzenia_rsa.png'
    _save(fig,folder/file)
    return file


def render_all(entropy_result: dict, benchmark_result: dict, damage_result: dict, folder: Path) -> list[str]:
    figures=draw_entropy_and_acf(entropy_result, folder)
    figures.append(draw_benchmarks(benchmark_result,folder))
    figures.append(draw_damage(damage_result,folder))
    return figures


