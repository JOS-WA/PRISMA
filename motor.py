from pathlib import Path
import hashlib, os, time, urllib.request, tempfile, shutil
import numpy as np
import soundfile as sf
import torch
from torchaudio.functional import resample
from demucs.states import load_model
from demucs.apply import apply_model

BASE = Path(__file__).resolve().parent
MODELS = BASE / 'modelos'
WEIGHTS = {
  6: ('5c90dfd2','34c22ccb381c6f9fdbf324f04e1e2fe21aaaf293f5ded163a162697ff9a02ddd'),
  4: ('955717e8','8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4')}
LABELS = dict(vocals='Voz', drums='Bateria', bass='Bajo', guitar='Guitarra', piano='Piano', other='Otros')

def weights(n, report):
    key, digest = WEIGHTS[n]
    MODELS.mkdir(exist_ok=True)
    file = MODELS / (key+'-'+digest[:8]+'.th')
    def valid(path):
        return hashlib.sha256(path.read_bytes()).hexdigest() == digest
    if not file.exists() or not valid(file):
        report('Descargando modelo…', 0)
        url = 'https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/'+file.name
        with tempfile.NamedTemporaryFile(dir=MODELS, delete=False) as dest:
            tmp = Path(dest.name)
        try:
            with urllib.request.urlopen(url,timeout=90) as response, tmp.open('wb') as dest:
                while block := response.read(1024**2):
                    dest.write(block)
                    report(f'Descargando modelo · {dest.tell()/1e6:.1f} MB',0)
            if not valid(tmp):
                raise ValueError('Descarga incompleta o dañada. Vuelve a intentarlo.')
            tmp.replace(file)
        finally:
            tmp.unlink(missing_ok=True)
    return file

@torch.inference_mode()
def separate(source, output, n=6, preview=True, report=print):
    start = time.monotonic()
    torch.set_num_threads(min(6,os.cpu_count() or 2))
    report('Leyendo audio…',0)
    with sf.SoundFile(source) as stream:
        if stream.channels > 2:
            raise ValueError('Utiliza un archivo mono o estéreo.')
        rate = stream.samplerate
        audio = stream.read(30*rate if preview else -1, dtype='float32',always_2d=True)
    if len(audio)<2 or not np.isfinite(audio).all():
        raise ValueError('El audio está vacío o contiene muestras no válidas.')
    mix = torch.from_numpy(audio.T.copy())
    if rate!=44100:
        mix = resample(mix,rate,44100)
    if mix.shape[0]==1:
        mix = mix.repeat(2,1)
    ref = mix.mean(0)
    std = ref.std()
    if std < 1e-8:
        raise ValueError('Fragmento en silencio o canales en oposición de fase.')
    output = Path(output)
    output.mkdir(exist_ok=True,parents=True)
    if shutil.disk_usage(output).free < n*mix.shape[-1]*6+100_000_000:
        raise OSError('Falta espacio en el destino.')
    path = weights(n,report)
    report('Cargando Demucs…',1)
    model = load_model(path).eval()
    steps = len(range(0,mix.shape[-1],int(.75*int(model.segment*44100))))
    count = 0
    def progress(*args):
        nonlocal count
        count += 1
        report(f'Separando en CPU · bloque {count} de {steps}', 2+92*(count-1)/steps)
    model.register_forward_pre_hook(progress)
    mean = ref.mean()
    before = time.monotonic()
    tracks = apply_model(model, ((mix-mean)/std)[None], shifts=0, overlap=.25, split=True)[0]
    tracks.mul_(std).add_(mean)
    elapsed = time.monotonic()-before
    peak = max(float(tracks.max()),-float(tracks.min()))
    if not np.isfinite(peak):
        raise ValueError('Resultado de audio inválido.')
    gain = min(1.,.999/max(peak,1e-10))
    report('Guardando archivos WAV…',96)
    folder = Path(tempfile.mkdtemp(prefix=Path(source).stem[:48]+f'_{n}p_'+('prueba_' if preview else 'completa_'),dir=output))
    try:
        for i,(name,track) in enumerate(zip(model.sources,tracks),1):
            sf.write(folder/f'{i:02}_{LABELS[name]}.wav',(track*gain).T.numpy(),44100,subtype='PCM_24')
        duration = mix.shape[-1]/44100
        info = (f'Pistas 0.1 | Demucs {path.stem} | CPU | {torch.get_num_threads()} hilos\n'
                f'Audio: {duration:.2f} s | Separación: {elapsed:.1f} s | Total: {time.monotonic()-start:.1f} s\n'
                f'WAV estéreo 44100 Hz 24 bits | Ganancia común: {gain:.5f}\n')
        (folder/'Informe.txt').write_text(info,encoding='utf-8-sig')
    except Exception:
        shutil.rmtree(folder,ignore_errors=True)
        raise
    report(f'{n} pistas listas · separación en {elapsed:.1f} s',100)
    return folder
