"""Draw the Scopus figures from published annual counts or local Year exports.
Run python -B plot_scopus_2026.py --help for options. No API or TeX is required.
"""
import argparse
import csv
import re
from datetime import datetime
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator, LogFormatterMathtext
from matplotlib.transforms import Bbox
import numpy as np

YEARS = np.arange(2000, 2027)
RECENT = np.arange(2020, 2027)
ML = (0.38092887, 0.12061482, 0.32506528)
DL = (0.79650140, 0.10506637, 0.31063031)
TOTAL = (0.95922872, 0.53307513, 0.37488950)
AE = (0.24525608, 0.10497384, 0.26395596)
DIFFUSION = (0.51728314, 0.11795580, 0.35453252)
VAE = (0.94291042, 0.37549479, 0.26369821)
OTHER = (0.96443322, 0.67025402, 0.51509334)
STYLE = {'font.family':'DejaVu Sans', 'font.size':20, 'pdf.fonttype':42,
         'pdf.use14corefonts':False, 'text.usetex':False,
         'axes.linewidth':0.8, 'axes.edgecolor':'black', 'grid.color':'#b0b0b0',
         'axes.axisbelow':True, 'axes.facecolor':'white','figure.facecolor':'white',
         'xtick.major.size':3.5, 'ytick.major.size':3.5,'savefig.bbox':None}
PDF_META = {'CreationDate':None, 'Subject':'Scopus keyword counts. Publication year 2026 is provisional.'}


def read_data(root, exports=None):
    lines=(root/'Scopus_2026_queries.txt').read_text(encoding='utf-8-sig').splitlines()
    queries={lines[i-1]:q for i,q in enumerate(lines) if q.startswith('TITLE-ABS-KEY(')}
    def standard(s):
        return re.sub(r'\s*([()])\s*', r'\1', s.strip())
    groups={}
    if exports is None:
        with (root/'annual_counts.csv').open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=['year',*queries]:
                raise ValueError('Unexpected count columns')
            annual=list(reader)
        if [int(r['year']) for r in annual]!=YEARS.tolist():
            raise ValueError('Expected one row per year, 2000 to 2026')
    for name,query in queries.items():
        num=int(name[1:3])
        if exports is None:
            counts={int(r['year']):int(r[name]) for r in annual if r[name]!=''}
            if any(n<0 for n in counts.values()):
                raise ValueError('Negative count in '+name)
        else:
            with (exports/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
                rows=list(csv.reader(f))
            header,=[r[0] for r in rows if r and 'TITLE-ABS-KEY(' in r[0]]
            text=header[header.index('TITLE-ABS-KEY('):].rstrip()
            if standard(text) not in {standard(query), standard(query+')')}:
                raise ValueError('Query differs from the protocol: '+name)
            counts={}
            for r in rows:
                if not r or not re.fullmatch(r'[0-9]{4}', r[0]):
                    continue
                year,n=map(int,r)
                if year in counts or year not in YEARS or n<0:
                    raise ValueError(f'Check {name}, year {year}')
                counts[year]=n
        # Missing early family rows are never imputed or plotted.
        years=RECENT if 5<=num<=9 else YEARS
        groups[num]=np.array([counts[y] for y in years],dtype=int)
    if set(groups)!=set(range(1,11)):
        raise ValueError('Expected ten queries')
    t,m,d,u=(groups[i] for i in range(1,5))
    partition=np.array([u-d,u-m,m+d-u,t-u])
    if (np.any(partition<0) or np.any(partition.sum(axis=0)!=t)
        or np.any(partition[0]+partition[2]!=m) or np.any(partition[1]+partition[2]!=d)):
        raise ValueError('Inconsistent ML/DL union')
    if any(np.any(groups[i]<=0) for i in (1,2,3,10)) or np.any(groups[10]>t):
        raise ValueError('Check counts before plotting on a log scale')
    if any(np.any(groups[i]>t[-len(RECENT):]) for i in range(5,10)):
        raise ValueError('Keyword count exceeds total')
    return groups,partition


def figure_one(groups,partition):
    # Axis dimensions in points, following the three original 482 x 281 pt panels.
    w,h,gap,pad=482,281,14,34
    width=3*w+2*gap
    fig=plt.figure(figsize=(width/72,(h+pad)/72))
    axes=[]
    boxes=[]
    for i in range(3):
        x=i*(w+gap)
        ax=fig.add_axes(((x+76)/width,(pad+65)/(h+pad),379/width,202/(h+pad)))
        ax.grid(True,linewidth=0.85 if i<2 else 0.8)
        ax.tick_params(axis='x',labelrotation=45)
        if i<2:
            ax.set_xticks([2000,2005,2010,2015,2020,2026])
            ax.set_xlim(1999.75 if i else 2000,2026.35 if i else 2026)
        axes.append(ax)
        boxes.append(Bbox.from_bounds(x/72,pad/72,w/72,h/72))
        fig.text((x+w/2)/width,15/(h+pad),'('+chr(97+i)+')',ha='center',va='center',
                 family='DejaVu Serif',fontsize=22)
    a,b,c=axes
    a.stackplot(YEARS,*(100*partition/groups[1]),colors=[ML,DL,VAE,TOTAL],
                labels=['ML only','DL only','Both','Neither'],linewidth=0)
    a.set_ylim(0,100)
    a.set_yticks([0,20,40,60,80,100])
    a.set_ylabel('% of Publications')
    a.legend(loc='upper left',ncol=2,fontsize=17,framealpha=0.87,handlelength=1.45,
             columnspacing=1.1,handletextpad=0.5,labelspacing=0.38)
    b.set_yscale('log')
    b.set_ylim(3,18500)
    b.set_yticks([10,100,1000,10000])
    b.yaxis.set_major_formatter(LogFormatterMathtext())
    b.yaxis.set_minor_locator(NullLocator())
    b.set_ylabel('# Publications (log)',fontsize=19)
    for i,label,color in [(2,'ML',ML),(3,'DL',DL),(1,'Total',TOTAL)]:
        b.plot(YEARS,groups[i],marker='X',markersize=5.7,markeredgewidth=.7,lw=3.3,
               color=color,label=label)
    b.legend(loc='upper left',fontsize=17,frameon=True,framealpha=.92,edgecolor='none',
             handlelength=1.55,handletextpad=.48,borderaxespad=.23,labelspacing=.22,borderpad=.25)
    for j,(i,label,color) in enumerate([(5,'AE',AE),(8,'Diffusion',DIFFUSION),
                                        (6,'GAN',DL),(7,'VAE',VAE),(9,'Others',OTHER)]):
        c.bar(RECENT+(j-2)*.156,groups[i],width=.151,color=color,label=label)
    c.set_ylabel('# Publications')
    c.set_xticks(RECENT)
    c.set_xlim(2019.5,2026.5)
    c.set_ylim(0,470)
    c.set_yticks([0,100,200,300,400])
    c.legend(loc='upper left',ncol=2,frameon=True,edgecolor='none',framealpha=.9,fontsize=15,handlelength=1.85,
             columnspacing=1.7,labelspacing=.4)
    return fig,boxes


def figure_three(groups):
    fig=plt.figure(figsize=(483/72,252/72))
    ax=fig.add_axes((44/483,51/252,419/483,175/252))
    ax.set_yscale('log')
    ax.set_ylim(8,15500)
    ax.set_xlim(1999.7,2026.3)
    ax.set_xticks([2000,2005,2010,2015,2020,2026])
    ax.set_yticks([10,100,1000,10000])
    ax.yaxis.set_major_formatter(LogFormatterMathtext())
    ax.tick_params(axis='both',labelsize=9)
    ax.tick_params(axis='x',labelrotation=45)
    ax.tick_params(axis='y',which='minor',width=.6)
    ax.grid(True,ls='--',lw=.6,alpha=.7)
    ax.plot(YEARS,groups[1],'o-',color=VAE,lw=1.8,ms=4.6,label='All publications matching the base query')
    ax.plot(YEARS,groups[10],'x-',color=DIFFUSION,lw=1.8,ms=5,
            label='Subset with explicit MAR/MNAR phrases')
    ax.set_xlabel('Publication Year',fontsize=11)
    ax.set_ylabel('Number of Publications (log scale)',fontsize=10)
    ax.set_title('Research Attention to Incomplete Data and Missingness Mechanisms (2000\u20132026)',
                 fontsize=10.25,pad=8)
    ax.legend(loc='upper left',frameon=True,edgecolor='none',framealpha=.94,fontsize=9)
    return fig


def save(fig,path,box=None):
    opts={'bbox_inches':box,'pad_inches':0}
    if path.suffix=='.pdf':
        opts['metadata']=PDF_META
    else:
        opts['dpi']=200
    with path.open('xb') as stream:
        fig.savefig(stream,format=path.suffix[1:],**opts)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exports',type=Path,help='Folder with ten private Scopus Year CSVs')
    parser.add_argument('--out',type=Path,help='New destination (must not exist)')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    out=args.out or root/('figures_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    groups,partition=read_data(root,args.exports)
    with mpl.rc_context(STYLE):
        fig,boxes=figure_one(groups,partition)
        f3=figure_three(groups)
        out.mkdir(exist_ok=False)
        for box,name in zip(boxes,['Figure_1a_2026','Figure_1b_log_2026','Figure_1c_2026']):
            save(fig,out/(name+'.pdf'),box)
        for ext in ['.pdf','.png']:
            save(fig,out/('Figure_1_2026'+ext))
            save(f3,out/('Figure_3_2026'+ext))
        plt.close(fig)
        plt.close(f3)
    print(out)


if __name__=='__main__':
    main()
