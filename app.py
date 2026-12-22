import os, queue, threading, traceback
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

base=Path(__file__).resolve().parent
root=tk.Tk()
root.title('Pistas   /   IA musical')
root.configure(bg='#101820')
root.minsize(630,430)
style=ttk.Style()
style.theme_use('clam')
bg='#101820'
mint='#74ecc3'
style.configure('.',background=bg,foreground='#f2f6fa',font=('Segoe UI',11))
style.configure('TButton',background='#283847',padding=9,borderwidth=0)
style.map('TButton',background=[('active','#395265')],foreground=[('disabled','#8093a3')])
style.configure('Start.TButton',background=mint,foreground=bg,font=('Segoe UI',11,'bold'))
style.map('Start.TButton',background=[('disabled','#283847'),('active','#99f7d8')])
style.configure('Horizontal.TProgressbar',background=mint,troughcolor='#283847',borderwidth=0)
for widget in ['TCheckbutton','TRadiobutton']:
    style.map(widget,background=[('active',bg)],indicatorbackground=[('selected',mint),('!selected','#637788')])
panel=ttk.Frame(root,padding=28)
panel.pack(expand=True,fill='both')
panel.columnconfigure(0,weight=1)
src=tk.StringVar()
dest=tk.StringVar(value=str(base/'Resultados'))
mode=tk.IntVar(value=6)
short=tk.BooleanVar(value=True)
status=tk.StringVar(value='El modelo se descarga al usarlo por primera vez.')
events=queue.Queue()
busy=False
last=None
controls=[]
def choose(var):
    path=(filedialog.askopenfilename(filetypes=[('Audio','*.wav *.mp3 *.flac'),('Todos','*.*')]) if var is src else filedialog.askdirectory())
    if path:
        var.set(path)
def run():
    global busy
    if not Path(src.get()).is_file():
        return messagebox.showinfo('Pistas','Elige primero un archivo de audio.')
    busy=True
    for w in controls:
        w.state(['disabled'])
    status.set('Iniciando el motor de audio…')
    bar['value']=0
    args=(src.get(),dest.get(),mode.get(),short.get())
    def work():
        try:
            from motor import separate
            folder=separate(*args,report=lambda msg,p:events.put(('progress',msg,p)))
            events.put(('ok',folder,None))
        except Exception as exc:
            events.put(('error',str(exc),traceback.format_exc()))
    threading.Thread(target=work,daemon=True).start()
def poll():
    global busy,last
    while not events.empty():
        kind,msg,value=events.get()
        if kind=='progress':
            status.set(msg)
            bar['value']=value
            continue
        busy=False
        for w in controls:
            w.state(['!disabled'])
        if kind=='ok':
            last=msg
            openbtn.state(['!disabled'])
            show()
        else:
            status.set('Ha fallado la separación. Puedes volver a intentarlo.')
            try:
                (base/'error.log').write_text(value,encoding='utf-8')
            except OSError:
                pass
            messagebox.showerror('Pistas',msg+'\n\nConsulta error.log para más detalles.')
    root.after(100,poll)
def show():
    try:
        os.startfile(str(last))
    except OSError:
        messagebox.showinfo('Resultados',str(last))
ttk.Label(panel,text='PISTAS     /     0.1                                    LOCAL    ·    CPU',foreground=mint,font=('Segoe UI',10,'bold')).grid(row=0,column=0,sticky='w')
ttk.Label(panel,text='Separar instrumentos',font=('Segoe UI',22,'bold')).grid(row=1,column=0,sticky='w',pady=(4,16))
for i,(var,title) in enumerate([(src,'Elegir canción'),(dest,'Carpeta de salida')],2):
    line=ttk.Frame(panel)
    line.grid(row=i,column=0,sticky='ew',pady=4)
    btn=ttk.Button(line,text=title,width=18,command=lambda v=var:choose(v))
    btn.pack(side='left')
    controls.append(btn)
    ttk.Entry(line,textvariable=var,state='readonly',foreground='#142331',width=43).pack(side='left',expand=True,fill='x',padx=(10,0))
for i,(n,title) in enumerate([(6,'6 pistas   ·   Voz, batería, bajo, guitarra, piano y otros   /   55 MB'),(4,'4 pistas   ·   Voz, batería, bajo y otros   /   84 MB')],4):
    opt=ttk.Radiobutton(panel,text=title,variable=mode,value=n)
    opt.grid(row=i,column=0,sticky='w',pady=(14,2))
    controls.append(opt)
check=ttk.Checkbutton(panel,variable=short,text='Prueba rápida con los primeros 30 segundos')
check.grid(row=6,column=0,sticky='w',pady=16)
controls.append(check)
bar=ttk.Progressbar(panel,maximum=100)
bar.grid(row=7,column=0,sticky='ew')
ttk.Label(panel,textvariable=status,foreground='#b3c9d9').grid(row=8,column=0,sticky='w',pady=8)
actions=ttk.Frame(panel)
actions.grid(row=9,column=0,sticky='ew',pady=(6,0))
start=ttk.Button(actions,text='Separar pistas',style='Start.TButton',command=run)
start.pack(side='left',expand=True,fill='x')
controls.append(start)
openbtn=ttk.Button(actions,text='Abrir resultados',command=show,state='disabled')
openbtn.pack(side='right',padx=(10,0))
root.protocol('WM_DELETE_WINDOW',lambda: messagebox.showinfo('Pistas','Espera a que termine el proceso.') if busy else root.destroy())
poll()
root.mainloop()
